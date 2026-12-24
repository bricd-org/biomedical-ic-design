"""ch16_noise_figs.py -- Chapter 16: decision probability of the SG13G2 StrongARM with transient noise, and its
input-referred noise against the inversion coefficient of the input pair. Data: labs/spice/sg13_compnoise.py."""
from bricdstyle import *
from scipy import special

Q, UT, N = 1.602176634e-19, 0.02585, 1.22
C_LN, DV = 171e-15, 0.5
CASES = {0: ("large tail: 66 µA per side", C4, 21.2, 8), 1: ("limited tail: 0.8 µA per side", C1, 0.26, 4)}


def sigma(ic, qint=C_LN * DV):
    g = 1 / (0.5 + np.sqrt(0.25 + ic)); gam = (0.5 + 2 / 3 * ic) / (1 + ic)
    return np.sqrt(2) * N * UT * np.sqrt(Q / qint) * np.sqrt(2 * gam / g)


def main():
    d = np.genfromtxt(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "sg13_compnoise.csv"), delimiter=",", names=True)
    fig, (a, b) = plt.subplots(1, 2, figsize=FULL2)
    x = np.linspace(-260, 260, 400); ic = np.logspace(-2, 2, 200)
    b.loglog(ic, sigma(ic) * 1e6, color=INK if "INK" in globals() else "k", lw=1.2, label="key equation")
    b.axhline(sigma(1e-6) * 1e6, color=MUTED, ls="--", lw=0.8, label="weak inversion")
    for c, (lab, col, icp, err) in CASES.items():
        r = d[d["case"] == c]; p = r["ones"] / r["decisions"]
        off, sg = r["fit_offset_uV"][0], r["fit_sigma_uV"][0]
        a.errorbar(r["input_uV"], p * 100, yerr=100 * np.sqrt(p * (1 - p) / r["decisions"]), fmt="o", ms=3.5, color=col, capsize=2, lw=0.9)
        a.plot(x, 50 * (1 + special.erf((x - off) / (np.sqrt(2) * sg))), color=col, lw=1.1, label=f"{lab}\nσ = {sg:.0f} µV")
        b.errorbar([icp], [sg], yerr=[err], fmt="o", ms=5, color=col, capsize=3)
        print(f"{lab}: sigma {sg:.0f} +- {err} uV simulated, {sigma(icp)*1e6:.0f} uV from the key equation, {sigma(1e-6)*1e6:.0f} uV in weak inversion")
    finish(a, "input difference (µV)", "decisions for '1' (%)", legend=True, loc="upper left"); a.set_ylim(-4, 128); a.set_yticks([0, 25, 50, 75, 100]); panel(a, "a")
    b.set_ylim(30, 500); b.set_yticks([50, 100, 200, 500]); b.set_yticklabels(["50", "100", "200", "500"]); b.minorticks_off()
    finish(b, "inversion coefficient of the input pair", "input-referred noise (µV rms)", legend=True, loc="upper left"); panel(b, "b")
    savefig(fig, "ch16_noise")


if __name__ == "__main__":
    main()
