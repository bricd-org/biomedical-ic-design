"""ch27_stim_figs.py -- charge-balanced stimulation (Chapter 27, Section 27.7): electrode voltage during a biphasic
pulse, and the voltage left on the electrode after many pulses for a source mismatch of 1 %, with and without shorting.

Electrode: access resistance R_S in series with a double-layer capacitance C_DL (a 6 mm^2 platinum contact); the
Faradaic resistance is left out, so all charge that is not recovered stays: the safe assumption for a designer."""
from bricdstyle import *

R_S, C_DL, AREA = 1e3, 1e-6, 0.06        # ohm, F, cm^2
I_ST, T_PH, T_GAP, F_ST = 1e-3, 100e-6, 50e-6, 130.0
MISM, R_SW = 0.01, 1e3


def pulse_train(n, short):
    """Residual double-layer voltage just before each pulse."""
    dv = MISM * I_ST * T_PH / C_DL
    t_free = 1 / F_ST - 2 * T_PH - T_GAP
    k = np.exp(-t_free / ((R_S + R_SW) * C_DL)) if short else 1.0
    v = np.zeros(n)
    for m in range(1, n):
        v[m] = (v[m - 1] + dv) * k
    return v


def main():
    q = I_ST * T_PH
    d = q / AREA * 1e6
    print(f"charge per phase {q*1e6:.2f} uC, density {d:.2f} uC/cm2, Shannon k = log10(D) + log10(Q) = {np.log10(d) + np.log10(q*1e6):.2f}")
    print(f"access voltage {I_ST*R_S:.2f} V, capacitor voltage {q/C_DL:.2f} V, peak {I_ST*R_S + q/C_DL:.2f} V")
    print(f"1 % mismatch: {MISM*q*1e9:.1f} nC per pulse, {MISM*q*F_ST*1e9:.0f} nA average, {MISM*q/C_DL*1e3:.1f} mV per pulse")
    a, b = pulse_train(1300, False), pulse_train(1300, True)
    print(f"after 10 s: {a[-1]*1e3:.0f} mV without shorting; with shorting {b[-1]*1e3:.3f} mV before a pulse, "
          f"{(b[-1] + MISM*q/C_DL)*1e3:.2f} mV after it; discharge tau {(R_S+R_SW)*C_DL*1e3:.0f} ms")
    q2, a2 = 4e-9, 2000e-8
    print(f"microelectrode: 4 nC on 2000 um2 = {q2/a2*1e6:.0f} uC/cm2, k = {np.log10(q2/a2*1e6) + np.log10(q2*1e6):.2f}")
    fig, (p1, p2) = plt.subplots(1, 2, figsize=FULL2)
    t = np.linspace(-50e-6, 450e-6, 5001)
    i = np.where((t >= 0) & (t < T_PH), -I_ST, 0) + np.where((t >= T_PH + T_GAP) & (t < 2 * T_PH + T_GAP), I_ST, 0)
    vc = np.cumsum(i) * (t[1] - t[0]) / C_DL
    p1.plot(t * 1e6, i * R_S + vc, color=C1, label="electrode voltage"); p1.plot(t * 1e6, vc, color=C2, label="double layer only")
    finish(p1, "time (µs)", "voltage (V)", legend=True, loc="lower right"); panel(p1, "a")
    p1.text(50, -0.86, "cathodic", ha="center", fontsize=7.5, color=MUTED); p1.text(200, 0.7, "anodic", ha="center", fontsize=7.5, color=MUTED)
    n = np.arange(1300) / F_ST
    p2.semilogy(n[1:], a[1:] * 1e3, color=C4, label="no shorting"); p2.semilogy(n[1:], (b[1:] + MISM * q / C_DL) * 1e3, color=C3, label="shorted between pulses")
    p2.axhline(50, color=MUTED, ls="--", lw=0.8); p2.text(9.9, 60, "50 mV", ha="right", fontsize=7.5, color=MUTED)
    finish(p2, "time (s)", "voltage left after a pulse (mV)", legend=False); p2.legend(loc="lower right", bbox_to_anchor=(1.0, 0.14)); p2.set_ylim(0.5, 3000); panel(p2, "b")
    savefig(fig, "ch27_stim")


if __name__ == "__main__":
    main()
