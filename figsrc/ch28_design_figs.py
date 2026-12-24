"""ch28_design_figs.py -- sizing the bioimpedance channel of Chapter 28: what stray capacitance and compliance do to
the current source, phase errors and calibration, square-wave harmonics, baseline cancellation, and duty cycling."""
import sys
from bricdstyle import *
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "labs", "python"))
import biosig as bs
import lab9_deltasigma as l9
from scipy import signal as sps

I_RMS, F_EX, VN, BW = 50e-6, 50e3, 50e-9, 10.0


def cole(f, r0=60.0, rinf=30.0, fc=30e3, al=0.7):
    return rinf + (r0 - rinf) / (1 + (1j * np.asarray(f, float) / fc) ** al)


def share(cp, kind, f=F_EX):
    """Fraction of the source current that flows through electrodes and tissue, stray capacitance cp across the source."""
    zl = 2 * bs.z_electrode(f, kind) + cole(f)
    return 1 / (1 + 2j * np.pi * f * cp * zl)


def switched(width, ztis=cole, n_max=4001):
    """Reading with a current that is on for a fraction `width` of each half period and square-wave I and Q
    demodulators, scaled by the reading of a resistor (the same gain for I and Q)."""
    n = np.arange(1, n_max, 2)
    a = np.sin(n * np.pi * width / 2) / n                       # current harmonics (even symmetry: cosines)
    d = np.sin(n * np.pi / 2) / n                               # square cosine reference
    q = 1.0 / n                                                 # square sine reference
    z = ztis(n * F_EX)
    norm = np.sum(a * d)
    return np.sum(a * d * z.real) / norm + 1j * np.sum(a * q * z.imag) / norm


def main():
    z = complex(cole(F_EX))
    print(f"tissue {abs(z):.1f} ohm, {np.degrees(np.angle(z)):.1f} deg: R = {z.real:.1f}, X = {z.imag:.1f} ohm")
    for kind in ("wet Ag/AgCl", "dry"):
        k = kind if kind in bs.ELECTRODES else [e for e in bs.ELECTRODES if "dry" in e][0]
        zl = complex(2 * bs.z_electrode(F_EX, k) + z)
        print(f"{k}: load {abs(zl):.0f} ohm, {np.degrees(np.angle(zl)):.1f} deg; peak voltage at 50 uArms {np.sqrt(2)*I_RMS*abs(zl):.3f} V; "
              + "; ".join(f"{c*1e12:.0f} pF: {(abs(share(c, k))-1)*100:+.2f} %, {np.degrees(np.angle(share(c, k))):+.2f} deg" for c in (10e-12, 50e-12, 100e-12, 200e-12)))
    print("phase error -> change of R, X:")
    for td in (20e-9, 100e-9, 200e-9):
        r = z * np.exp(-2j * np.pi * F_EX * td)
        print(f"   {td*1e9:.0f} ns = {360*F_EX*td:.2f} deg: R {r.real - z.real:+.2f}, X {r.imag - z.imag:+.2f} ohm ({(r.imag/z.imag-1)*100:+.1f} %)")
    for eps in (0.01,):
        r = z.real + 1j * z.imag * (1 + eps)
        print(f"   {eps*100:.0f} % I/Q gain mismatch: phase {np.degrees(np.angle(r)-np.angle(z)):+.3f} deg")
    for w, lab in ((1.0, "square"), (2 / 3, "three-level, 1/3 of the time off")):
        r = switched(w)
        print(f"{lab} excitation, square demodulator: {abs(r):.2f} ohm, {np.degrees(np.angle(r)):.2f} deg ({(abs(r)/abs(z)-1)*100:+.2f} %)")
    print("baseline: signal %.2f mVrms, 0.1 ohm = %.1f uVrms; resolution %.2f mohm = %.0f ppm of the baseline" %
          (I_RMS * abs(z) * 1e3, I_RMS * 0.1 * 1e6, VN * np.sqrt(BW) / I_RMS * 1e3, VN * np.sqrt(BW) / I_RMS / abs(z) * 1e6))
    for rng in (100.0, 8.0):
        print(f"   {rng:.0f} ohm on 12 bits: LSB {rng/4096*1e3:.1f} mohm, quantisation {rng/4096/np.sqrt(12)*1e3:.2f} mohm rms")
    print(f"   6-bit DAC over 100 ohm: step {100/64:.2f} ohm; bandgap drift 16 ppm/K = {16e-6*abs(z)*1e3:.2f} mohm/K")
    print(f"64 kHz in the incremental converter (512 kHz, 1024 cycles): {l9.coi_response_db(64e3 + 0.5, 512e3, 1024):.0f} dB")
    print("duty cycling (1.2 V x 50 uA while on):")
    for ton, fs in ((None, None), (1e-3, 25.0), (4e-3, 25.0), (1e-3, 1.0)):
        if ton is None:
            print(f"   continuous: {1.2*I_RMS*1e6:.0f} uW, {VN*np.sqrt(BW)/I_RMS*1e3:.1f} mohm in {BW:.0f} Hz")
        else:
            print(f"   {ton*1e3:.0f} ms at {fs:.0f} Hz: {1.2*I_RMS*ton*fs*1e6:.2f} uW, {VN*np.sqrt(1/(2*ton))/I_RMS*1e3:.0f} mohm per reading")
    # figure
    fig, (a, b) = plt.subplots(1, 2, figsize=FULL2)
    cp = np.logspace(-12, -9, 200)
    for k, col in (("wet Ag/AgCl", C1), ([e for e in bs.ELECTRODES if "dry" in e][0], C4)):
        s = share(cp, k)
        a.semilogx(cp * 1e12, 100 * (1 - np.abs(s)), color=col, label=("wet" if "wet" in k else "dry") + ": magnitude (%)")
        a.semilogx(cp * 1e12, -np.degrees(np.angle(s)), color=col, ls="--", label=("wet" if "wet" in k else "dry") + ": phase (degrees)")
    a.set_ylim(0, 30); finish(a, "stray capacitance across the source (pF)", "error of the reading", legend=True, loc="upper left"); panel(a, "a")
    ppm = np.logspace(0, 3, 200); vr = VN * np.sqrt(BW) / I_RMS
    res = lambda left, x: 1e3 * np.sqrt(vr ** 2 + (x * 1e-6 * left) ** 2)
    b.loglog(ppm, res(abs(z), ppm), color=C4, label="42 Ω baseline"); b.loglog(ppm, res(1.0, ppm), color=C1, label="1 Ω left after cancelling")
    b.axhline(vr * 1e3, color=MUTED, ls=":", lw=0.8)
    for x, lab in ((5.1, "bandgap, filtered"), (167, "bandgap, bare")):
        b.axvline(x, color=MUTED, ls="--", lw=0.8); b.text(x * 1.1, 60, lab, fontsize=7.5, color=MUTED)
        print(f"amplitude noise {x:.0f} ppm ({lab}): {res(abs(z), x):.1f} mohm with the full baseline, {res(1.0, x):.1f} mohm with 1 ohm left")
    print(f"current mirror with gm/ID = 10 /V: {VN*np.sqrt(BW)/I_RMS/abs(z)/10*1e6:.1f} uVrms of gate noise equals the readout noise")
    b.set_ylim(1, 100); finish(b, "amplitude noise of the current (ppm rms)", "resolution in 10 Hz (mΩ rms)", legend=True, loc="center left"); panel(b, "b")
    fs = 100.0; t = np.arange(0, 60, 1 / fs); rng_ = np.random.default_rng(4)
    dz = 0.5 * np.sin(2 * np.pi * 0.25 * t) + 0.1 * bs_pulse(t, 1.1)
    n = rng_.standard_normal(len(t)) * VN * np.sqrt(fs / 2) / I_RMS
    hp = sps.butter(2, [0.7, 10], "band", fs=fs, output="sos")
    for full, off, lab in ((100.0, 0.0, "100 ohm range"), (8.0, 42.0, "8 ohm range after cancelling")):
        lsb = full / 4096
        y = np.round((42.3 + dz + n - off) / lsb) * lsb + off
        print(f"simulated readout, 12 bits at 100 S/s, {lab}: error {np.std(sps.sosfiltfilt(hp, y - 42.3 - dz)[200:-200])*1e3:.1f} mohm rms in 0.7-10 Hz")
    savefig(fig, "ch28_design")


def bs_pulse(t, rate):
    p = (t * rate) % 1.0
    return np.exp(-((p - 0.3) / 0.09) ** 2) - 0.25 * np.exp(-((p - 0.55) / 0.12) ** 2)


if __name__ == "__main__":
    main()
