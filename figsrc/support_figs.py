"""support_figs.py -- plots of the support circuits simulated by labs/spice/sg13_support.py: bias generator
(Chapter 5), right-leg drive (Chapter 12), bandgap (Chapter 17), regulator (Chapter 27) and clock oscillator
(Chapter 29)."""
from bricdstyle import *

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")


def rd(name):
    return np.genfromtxt(os.path.join(DATA, f"sg13_support_{name}.csv"), delimiter=",", names=True)


def bias():
    t, v = rd("bias_t"), rd("bias_v")
    fig, (a, b) = plt.subplots(1, 2, figsize=FULL2)
    for c, col, lab in (("fast", C2, "fast"), ("typ", C1, "typical"), ("slow", C3, "slow")):
        a.plot(t["temp_C"], t[c + "_A"] * 1e9, color=col, label=lab)
        b.plot(v["vdd_V"], v[c + "_A"] * 1e9, color=col, label=lab)
    i27 = np.interp(27, t["temp_C"], t["typ_A"]) * 1e9
    a.plot(t["temp_C"], i27 * (t["temp_C"] + 273.15) / 300.15, "--", color=MUTED, lw=1, label="proportional to absolute T")
    finish(a, "temperature (°C)", "output current (nA)", legend=True, loc="upper left"); panel(a, "a"); a.set_ylim(50, 175)
    finish(b, "supply voltage (V)", "output current (nA)"); panel(b, "b"); b.set_ylim(0, 175)
    b.axvspan(1.1, 1.3, color=BTINT, lw=0); b.text(1.2, 12, "supply\nrange", ha="center", fontsize=7.5, color=MUTED)
    savefig(fig, "ch05_bias")


def bandgap():
    t, mc = rd("bg_t"), rd("bg_mc")
    T = t["temp_C"]
    r32 = np.interp(27, T, t["typ_V"]) / (np.interp(27, T, t["vbe1_V"]) + 1175 / 158 * np.interp(27, T, t["vbe1_V"] - t["vbe2_V"]))
    fig, (a, b) = plt.subplots(1, 2, figsize=FULL2)
    a.plot(T, r32 * t["vbe1_V"], color=C1); a.plot(T, r32 * 1175 / 158 * (t["vbe1_V"] - t["vbe2_V"]), color=C2)
    a.plot(T, t["typ_V"], color=GRAPHITE)
    a.text(60, 1.02, "sum: $V_{ref}$", color=GRAPHITE, fontsize=7.5); a.text(62, 0.60, "$V_{BE}$ part", color=C1, fontsize=7.5)
    a.text(-18, 0.27, "$\\Delta V_{BE}$ part", color=C2, fontsize=7.5)
    finish(a, "temperature (°C)", "voltage (V)"); a.set_ylim(0.2, 1.15); panel(a, "a")
    x = mc["vref_V"] * 1e3
    b.hist(x, bins=np.arange(975, 1026, 5), color=C1, alpha=0.85)
    finish(b, "reference voltage at 27 °C (mV)", "samples of 100"); panel(b, "b")
    b.text(0.03, 0.92, f"σ = {x.std(ddof=1):.1f} mV", transform=b.transAxes, fontsize=8)
    savefig(fig, "ch17_bandgap")


def ldo():
    f, s = rd("ldo_ac"), rd("ldo_step")
    fig, (a, b) = plt.subplots(1, 2, figsize=FULL2)
    for c, col, lab in (("vin30", C3, "input 3.0 V"), ("vin18", C1, "1.8 V"), ("vin135", C4, "1.35 V")):
        a.semilogx(f["f_Hz"], -20 * np.log10(f[c]), color=col, label=lab)
    finish(a, "frequency (Hz)", "supply rejection (dB)", legend=True, loc="upper left"); a.set_ylim(0, 175); a.set_xlim(1, 1e6); panel(a, "a")
    for x in (50, 4e3, 512e3):
        a.axvline(x, color=PALE, lw=0.8, ls="--")
    a.text(56, 4, "50 Hz", fontsize=6.5, color=MUTED); a.text(4.6e3, 4, "4 kHz", fontsize=6.5, color=MUTED)
    a.text(4.6e5, 4, "512 kHz", fontsize=6.5, color=MUTED, ha="right")
    b.plot((s["t_s"] - 2e-3) * 1e3, (s["vout_V"] - np.interp(1.9e-3, s["t_s"], s["vout_V"])) * 1e3, color=C1)
    finish(b, "time after the load step (ms)", "output change (mV)"); panel(b, "b"); b.set_ylim(-0.8, 0.4)
    b.axvspan(0, 4, color=ATINT, lw=0); b.text(2, 0.3, "load 150 µA (else 20 µA)", ha="center", fontsize=7.5, color=AMBERDK)
    savefig(fig, "ch27_ldo")


def osc():
    w, o = rd("osc_wave"), rd("osc")
    fig, (a, b) = plt.subplots(1, 2, figsize=FULL2)
    k = (w["t_s"] > 1e-6) & (w["t_s"] < 3.4e-6); t = (w["t_s"][k] - 1e-6) * 1e6
    a.plot(t, w["c1_V"][k], color=C1, label="capacitor 1"); a.plot(t, w["c2_V"][k], color=C2, label="capacitor 2")
    a.plot(t, w["vr_V"][k], "--", color=MUTED, lw=1); a.text(0.02, w["vr_V"][k][0] + 0.02, "$V_R = I R$", fontsize=7.5, color=MUTED)
    finish(a, "time (µs)", "voltage (V)", legend=True, loc="upper right"); a.set_ylim(0, 0.8); panel(a, "a")
    T, V, F = o["temp_C"], o["vdd_V"], o["f_Hz"]
    m = np.array([0, 1, 2, 3]); f27 = F[1]
    b.plot(T[m], (F[m] / f27 - 1) * 100, "o-", color=C1, ms=3.5)
    b.axvspan(0, 45, color=BTINT, lw=0); b.text(22, 0.75, "worn on the body\nor stored nearby", ha="center", fontsize=7, color=MUTED)
    finish(b, "temperature (°C)", "frequency change after trimming (%)"); b.set_ylim(-1, 1); panel(b, "b")
    savefig(fig, "ch29_osc")


def rld():
    from ch12_figs import loop_pm
    p, o = rd("rld_pm"), rd("rld_ov")
    fig, (a, b) = plt.subplots(1, 2, figsize=FULL2)
    cb = np.linspace(50, 500, 40)
    a.plot(cb, [loop_pm(5e3, 150e3, c * 1e-12) for c in cb], "--", color=MUTED, lw=1, label="ideal integrator")
    for k, col in ((20, C3), (10, C1), (5, C2), (2, C4)):
        a.plot(p["cb_pF"], p[f"pm_{k}"], "o-", color=col, ms=3, lw=1.2, label=f"output stage {k/10:g} µA")
        if k > 2:
            b.semilogy(o["mains"], o[f"vcm_{k}"] * 1e3, "o-", color=col, ms=3, lw=1.2, label=f"{k/10:g} µA")
    a.axhline(45, color=MUTED, ls=":", lw=0.8)
    finish(a, "body capacitance (pF)", "phase margin (°)", legend=True, loc="upper right"); a.set_ylim(0, 95); panel(a, "a")
    finish(b, "mains current into the body (× 0.22 µArms)", "50 Hz left on the body (mVrms)", legend=True, loc="lower right")
    b.set_ylim(0.1, 1000); panel(b, "b")
    savefig(fig, "ch12_rld_amp")


if __name__ == "__main__":
    bias(); bandgap(); ldo(); rld()
    if os.path.exists(os.path.join(DATA, "sg13_support_osc.csv")):
        osc()
