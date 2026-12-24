"""ch21_designs_figs.py -- worked converter designs of Chapter 21: a direct-digitising loop against a conventional chain
on an EEG with a motion artefact, a VCO-based ADC with a curved tuning characteristic, a noise-shaping SAR, and a zoom
converter's cycle count. Prints every number the chapter quotes; needs about a minute."""
import sys
from bricdstyle import *
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "labs", "python"))
import biosig as bs
from scipy import signal as sps

KT = 1.380649e-23 * 310.0


def band_rms(x, fs, lo, hi):
    f, p = sps.welch(x, fs, nperseg=len(x) // 4)
    k = (f >= lo) & (f <= hi)
    return np.sqrt(np.sum(p[k]) * (f[1] - f[0]))


# ------------------------------------------------------------------ direct digitisation
FS_D, VR, NLEV = 512e3, 0.35, 32               # loop clock, range +-VR, quantiser levels
VN_IN = 60e-9                                  # input noise of the first stage, V/rtHz


def dsm(u, a1=0.5, a2=0.5, nlev=NLEV):
    """Second-order loop with a multi-bit quantiser; u in units of VR. Returns the output and the peak of u - v."""
    x1 = x2 = 0.0
    v = np.empty(len(u)); step = 2.0 / (nlev - 1); emax = 0.0
    for n, un in enumerate(u.tolist()):
        y = round((x2 / (a1 * a2) + 1.0) / step) * step - 1.0
        y = 1.0 if y > 1.0 else (-1.0 if y < -1.0 else y)
        v[n] = y
        e = un - y
        x2 += a2 * (x1 + 2 * a1 * e)               # noise transfer function (1 - 1/z)^2
        x1 += a1 * e
        if n > 2000 and abs(e) > emax:
            emax = abs(e)
    return v, emax


def direct():
    dur, fs0 = 3.0, 2000.0
    t0 = np.arange(int(dur * fs0)) / fs0
    eeg = np.asarray(bs.eeg(fs=fs0, duration=dur, rms=20e-6, alpha_rms=10e-6))
    eeg = eeg[-1] if eeg.ndim == 2 else eeg
    art = 30e-3 * np.exp(-((t0 - 1.5) / 0.2) ** 2) * np.cos(2 * np.pi * 2.0 * (t0 - 1.5))
    off = 0.30
    t = np.arange(int(dur * FS_D)) / FS_D
    rng = np.random.default_rng(1)
    vin = np.interp(t, t0, off + art + eeg)
    v, emax = dsm((vin + rng.standard_normal(len(t)) * VN_IN * np.sqrt(FS_D / 2)) / VR)
    dec = lambda x: sps.decimate(sps.decimate(sps.decimate(x, 8, ftype="fir"), 8, ftype="fir"), 16, ftype="fir")
    out, ref = dec(v * VR), dec(vin)
    td = np.arange(len(out)) / 500.0
    k = slice(100, -100)
    err = (out - ref)[k]
    print(f"direct: range +-{VR*1e3:.0f} mV, {NLEV} levels of {2*VR/(NLEV-1)*1e3:.1f} mV; largest u - v {emax*VR*1e3:.0f} mV; error against the input "
          f"{band_rms(err, 500, 0.5, 100)*1e6:.2f} uVrms over 0.5-100 Hz with {VN_IN*1e9:.0f} nV/rtHz of input noise "
          f"({VN_IN*np.sqrt(99.5)*1e6:.2f} uVrms)")
    v0, _ = dsm(vin / VR)
    print(f"        quantisation alone: {band_rms((dec(v0*VR) - ref)[k], 500, 0.5, 100)*1e6:.2f} uVrms")
    print(f"        dynamic range: {20*np.log10(VR/np.sqrt(2)/1.5e-6):.0f} dB for 1.5 uVrms")
    # conventional: offset removed by the servo loop, gain 100, output limited to +-0.5 V
    g, lim = 100.0, 0.5
    y = np.clip(g * (art + eeg), -lim, lim) / g
    lost = np.mean(np.abs(g * (art + eeg)) > lim) * dur
    print(f"conventional: gain {g:.0f} clips at +-{lim/g*1e3:.0f} mV; {lost*1e3:.0f} ms of the {dur:.0f} s record is lost, recovery not included")
    # switched-capacitor input: capacitor for 1 uVrms in 500 Hz and its input resistance
    c = 4 * KT / (FS_D / 1e3) / (1e-6) ** 2
    print(f"switched-capacitor input: {c*1e12:.0f} pF per side for 1 uVrms over 500 Hz, input resistance {1/(FS_D*c)/1e3:.0f} kOhm")
    # reference noise times a static 300 mV offset: the bandgap of Chapter 17 (72.5 uV/rtHz at 1 Hz, flicker), bare and behind 0.05 Hz
    f = np.logspace(np.log10(0.5), 2, 4000); sv = (72.5e-6 ** 2) / f
    for lab, h in (("bare", 1.0), ("behind a 0.05 Hz filter", 1 / (1 + (f / 0.05) ** 2))):
        print(f"reference noise, {lab}: {np.sqrt(np.trapz(sv * h, f))*1e6:.1f} uVrms over 0.5-100 Hz, times 0.3 V/1.0 V = "
              f"{0.3*np.sqrt(np.trapz(sv * h, f))*1e6:.1f} uVrms at the input")
    keep = slice(60, -60)                        # drop the decimator's end effects before filtering
    td, ref, out = td[keep], ref[keep], out[keep]
    alpha = lambda x: sps.sosfiltfilt(sps.butter(3, [8, 13], "band", fs=500, output="sos"), x)
    yc = dec(np.interp(t, t0, y))[keep]
    w = (td > 0.3) & (td < 2.7)
    print(f"8-13 Hz rms: input {np.std(alpha(ref - off)[w])*1e6:.1f}, direct {np.std(alpha(out - off)[w])*1e6:.1f}, clipped chain {np.std(alpha(yc)[w])*1e6:.1f} uV; "
          f"peak of the clipped chain {np.max(np.abs(alpha(yc)[w]))*1e6:.0f} uV")
    fig, (a, b) = plt.subplots(1, 2, figsize=FULL2)
    a.plot(td[w], (ref - off)[w] * 1e3, color=MUTED, lw=2.4, label="input, offset removed")
    a.plot(td[w], (out - off)[w] * 1e3, color=C1, lw=0.9, label="direct digitisation")
    a.plot(td[w], yc[w] * 1e3, color=C4, lw=1, label="gain of 100, then ±0.5 V")
    finish(a, "time (s)", "millivolts at the electrode", legend=True, loc="upper left"); a.set_ylim(-20, 58); panel(a, "a")
    b.plot(td[w], alpha(yc)[w] * 1e6, color=C4, lw=0.9); b.plot(td[w], alpha(ref - off)[w] * 1e6, color=MUTED, lw=2.4)
    b.plot(td[w], alpha(out - off)[w] * 1e6, color=C1, lw=0.9)
    finish(b, "time (s)", "8–13 Hz band (µV)"); panel(b, "b")
    savefig(fig, "ch21_direct")


# ------------------------------------------------------------------ VCO-based ADC
def vco(amp, fs=64e3, f0=2e6, dev=1e6, taps=30, c3=0.03, n=2 ** 15, bw=500.0):
    """Pseudo-differential ring-oscillator ADC: count tap edges, difference; amp relative to full scale (+-dev)."""
    m = 37
    f_in = m * fs / n
    k = np.arange(n + 1) / fs
    # phase of the signal part: integral of A sin + c3 (A sin)^3
    w = 2 * np.pi * f_in
    s1 = -(np.cos(w * k) - 1) / w
    s3 = (3 * s1 - (-(np.cos(3 * w * k) - 1) / (3 * w))) / 4
    ph = dev * (amp * s1 + c3 * amp ** 3 * s3)
    cnt = np.diff(np.floor(taps * (f0 * k + ph)) - np.floor(taps * (f0 * k - ph) + 0.37)) / 2
    y = np.abs(np.fft.rfft(cnt * np.hanning(n))) ** 2
    f = np.arange(len(y)) * fs / n
    sig = slice(m - 2, m + 3)
    inb = (f > 3 * fs / n) & (f <= bw)
    ps = y[sig].sum(); pn = y[inb].sum() - ps
    return 10 * np.log10(ps / pn)


# ------------------------------------------------------------------ noise-shaping SAR
def ns_sar(shape, nb=10, fs=16e3, n=2 ** 14, comp=200e-6, cs=1e-12, k=1.0, seed=2, bw=500.0):
    m = 61
    rng = np.random.default_rng(seed)
    lsb = 1.0 / 2 ** nb
    vin = 0.45 * np.sin(2 * np.pi * m * np.arange(n) / n) + rng.standard_normal(n) * np.sqrt(2 * KT / cs)
    e = 0.0; d = np.empty(n)
    nc = rng.standard_normal(n) * comp
    for i in range(n):
        x = vin[i] + (e if shape else 0.0)
        q = np.floor((x + nc[i]) / lsb) * lsb + lsb / 2
        d[i] = q
        e = k * (x - q)                         # the residue left on the array, kept for the next sample
    y = np.abs(np.fft.rfft(d * np.hanning(n))) ** 2
    f = np.arange(len(y)) * fs / n
    ps = y[m - 2:m + 3].sum()
    inb = (f > 3 * fs / n) & (f <= bw)
    full = (f > 3 * fs / n)
    return 10 * np.log10(ps / (y[inb].sum() - ps)), 10 * np.log10(ps / (y[full].sum() - ps)), f, 10 * np.log10(y / ps + 1e-30)


def zoom():
    rng = np.random.default_rng(3)
    u = rng.uniform(-0.6, 0.6, 400)
    print("zoom: rms error of a second-order incremental converter (units of its reference), cycles -> error")
    for m in (64, 128, 181, 256, 512, 1024):
        e = []
        for x in u[:120]:
            r = bs.incremental2(x, m)
            e.append((r[0] if isinstance(r, tuple) else r) - x)
        print(f"      {m:5d}: {np.std(e):.2e} = {np.log2(2/np.sqrt(12)/np.std(e)):.1f} bits")


def main():
    direct()
    amps = np.arange(-90, 0.1, 5.0)
    a1 = np.array([vco(10 ** (x / 20), c3=0.0) for x in amps]); a2 = np.array([vco(10 ** (x / 20)) for x in amps])
    ip = np.argmax(a2)
    print(f"VCO: linear {a1[-1]:.0f} dB at full scale; 3 % cubic: {a2[-1]:.0f} dB at full scale, best {a2[ip]:.0f} dB at {amps[ip]:.0f} dBFS; "
          f"HD3 at full scale {20*np.log10(0.03/4/(1+0.75*0.03)):.0f} dB")
    r = {n: ns_sar(s, k=k) for n, s, k in (("plain", 0, 1.0), ("shaped", 1, 1.0), ("leaky", 1, 0.9))}
    for n in r:
        print(f"SAR {n}: SNDR {r[n][0]:.1f} dB in 500 Hz, {r[n][1]:.1f} dB over Nyquist")
    print(f"     kT/C of 1 pF per side alone: {20*np.log10(0.45/np.sqrt(2)/np.sqrt(2*KT/1e-12/16)):.1f} dB at OSR 16")
    zoom()
    fig, (p1, p2) = plt.subplots(1, 2, figsize=FULL2)
    p1.plot(amps, a1, color=MUTED, ls="--", label="linear VCO"); p1.plot(amps, a2, color=C1, label="3 % cubic error")
    finish(p1, "input (dB of full scale)", "SNDR in 500 Hz (dB)", legend=True, loc="upper left"); p1.set_ylim(0, 125); panel(p1, "a")
    for n, col, lab in (("plain", C4, "plain 10-bit SAR"), ("shaped", C1, "noise-shaping SAR")):
        f, y = r[n][2], r[n][3]
        ys = np.convolve(10 ** (y / 10), np.ones(9) / 9, "same")
        ys[52:71] = 10 ** (y[52:71] / 10)           # leave the signal line unsmoothed
        p2.semilogx(f[8:], 10 * np.log10(ys[8:]), color=col, lw=0.8, label=lab)
    p2.axvspan(10, 500, color=BTINT, lw=0); p2.set_xlim(10, 8e3); p2.set_ylim(-145, 5)
    finish(p2, "frequency (Hz)", "spectrum (dB of the signal)", legend=True, loc="upper right"); panel(p2, "b")
    p2.text(12, -140, "signal band", fontsize=7.5, color=MUTED)
    savefig(fig, "ch21_shaping")


if __name__ == "__main__":
    main()
