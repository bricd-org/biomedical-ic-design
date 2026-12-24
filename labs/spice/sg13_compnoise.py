"""sg13_compnoise.py -- measure the input-referred noise of a StrongARM comparator with a transient-noise
simulation (Chapter 16), for the low-noise mode of Lab 7 (171 fF on the integration nodes) and two tail transistors:

  lab7     the 2/0.13 um switch of Lab 7, which pushes the 4/1 um input pair into strong inversion
  starved  a 0.3/18 um tail that limits the current to about 1 uA per side, moderate-to-weak inversion

    python labs/spice/sg13_compnoise.py               # 2 circuits x 5 inputs x 200 decisions, about 5 minutes
    python labs/spice/sg13_compnoise.py --parse-only

ngspice's compact models add no noise to a transient, so each input device gets a noise current of its own: a trnoise
source of unit variance, updated every NT, scaled to the channel noise 4 k T gamma n gm of the EKV model at the current
that flows at that moment (2 q I in weak inversion, about a quarter of that at 20 times the specific current;
--check compares it with the PDK's .noise). Only the input pair is noisy. ngspice does not apply setseed to trnoise, so
every run would repeat the same noise; a different number of idle noise sources in each run (Vz0, Vz1, ...) shifts the
random sequence, and the report prints the correlation between runs as a check. Two readings from the same run:
  1. the share of "1" decisions against the input, fitted with a Gaussian error function;
  2. the spread of v(p) - v(q) once the nodes have fallen by 0.4 V, divided by the gain up to there.
Results: figsrc/data/sg13_compnoise.csv.
"""
import argparse
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from scipy import optimize, special

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lab7_comparator as L7  # noqa: E402
import sg13_char as ch  # noqa: E402

ch.SPICEINIT += "set num_threads=1\n"      # several circuits run side by side; one thread each is fastest

I_SPEC = 0.78e-6 * 4            # specific current of the 4/1 um pair (Chapter 5), A
# clock period, noise update step (not a divisor of the period: a noise sample on a clock edge stalls ngspice),
# tail transistor, inputs
CASES = {"lab7": (10e-9, 19.7e-12, "w=2u l=0.13u", (-200e-6, -100e-6, 0.0, 100e-6, 200e-6)),
         "starved": (500e-9, 0.97e-9, "w=0.3u l=18u", (-100e-6, -50e-6, 0.0, 50e-6, 100e-6))}
RUNS = 4
V_FALL = 0.4


def excess(ic):
    """Channel noise relative to 2 q I: 2 gamma G, with gamma from 1/2 (weak) to 2/3 (strong inversion)."""
    return 2 * (0.5 + 2 / 3 * ic) / (1 + ic) / (0.5 + np.sqrt(0.25 + ic))


def netlist(case, dv, ndec, idle, tag):
    tclk, nt, tail, _ = CASES[case]
    core = L7.core(False).split("* NOR SR latch")[0]         # the SR latch behind the output buffers is left out
    c = core.replace("XM1 p inp", "XM1 p1 inp").replace("XM2 q inn", "XM2 q1 inn").replace("w=2u l=0.13u", tail, 1)
    x = [f"(sqrt(i(Vs{k})*i(Vs{k})+1e-16)/{I_SPEC:.4g})" for k in (1, 2)]
    amp = [f"sqrt({L7.Q_E*I_SPEC/nt:.6g}*{y}*2*(0.5+0.6667*{y})/(1+{y})/(0.5+sqrt(0.25+{y})))" for y in x]
    return f"""* StrongARM with input-pair noise, {case}, dv = {dv}
{L7.header('mos_tt', tclk)}Vip inp 0 {L7.VCM + dv/2}
Vin inn 0 {L7.VCM - dv/2}
Cpx p 0 {L7.C_LN}
Cqx q 0 {L7.C_LN}
{c}Vs1 p p1 0
Vs2 q q1 0
{"".join(f"Vz{j} z{j} 0 dc 0 trnoise(1 {nt} 0 0){chr(10)}" for j in range(idle))}Vn1 nz1 0 dc 0 trnoise(1 {nt} 0 0)
Vn2 nz2 0 dc 0 trnoise(1 {nt} 0 0)
Bn1 p tail i = v(nz1)*{amp[0]}
Bn2 q tail i = v(nz2)*{amp[1]}
.control
save v(outp) v(outn) v(p) v(q) i(Vdd) i(Vs1)
tran {nt} {(ndec + 1)*tclk} 0 {nt}
let vo = v(outp) - v(outn)
let vpq = v(p) - v(q)
wrdata /work/out/{tag}.txt vo vpq v(p) i(Vdd) i(Vs1)
.endc
.end
"""


def check():
    """The noise expression against the PDK's .noise at 100 MHz, 4/1 um NMOS."""
    vg = (0.2, 0.3, 0.4, 0.6)
    ch.run({f"cnchk{k}": f"""* channel noise check
.lib cornerMOSlv.lib mos_tt
Vd d 0 0.9
Vs1 d dd 0
Vg g 0 dc {v} ac 1
XM1 dd g 0 0 sg13_lv_nmos w=4u l=1u ng=1 m=1
H1 out 0 Vs1 1
Rl out 0 1meg
.control
op
print i(Vs1)
noise v(out) Vg lin 1 100meg 100meg
setplot noise1
print onoise_spectrum
.endc
.end
""" for k, v in enumerate(vg)})
    for k in range(len(vg)):
        log = open(os.path.join(ch.OUT, f"cnchk{k}.log")).read()
        i, s = (float(re.findall(rf"{n}\s*=\s*([-+0-9.eE]+)", log)[-1]) for n in (r"i\(vs1\)", "onoise_spectrum"))
        print(f"  I = {i*1e6:7.3f} uA, IC = {i/I_SPEC:6.2f}: S/(2qI) = {s**2/(2*L7.Q_E*i):.3f} in the PDK, {excess(i/I_SPEC):.3f} here")


def report(case):
    tclk, nt, tail, levels = CASES[case]
    vo, d = [], []
    t0 = None
    for k in range(len(levels)):
        for r in range(RUNS):
            t, o, dd, p, idd, is1 = ch.load(f"cn_{case}_{k}_{r}", 5)
            n = int(round(t[-1] / tclk))
            edge = (np.arange(1, n) + 0.5) * tclk               # the clock rises half a period into each cycle
            if t0 is None:                                      # integration time: until P has fallen by V_FALL
                tau = np.linspace(0, 0.45 * tclk, 2000)
                pm = np.mean([np.interp(e + tau, t, p) for e in edge], axis=0)
                t0 = tau[np.argmax(pm < L7.VDD - V_FALL)]
                im = np.mean([np.interp(e + t0 * np.linspace(0.2, 1, 50), t, is1) for e in edge])
                sel = (t > tclk) & (t < n * tclk)
                en = L7.VDD * np.sum(-0.5 * (idd[1:] + idd[:-1]) * np.diff(t) * sel[1:]) / (n - 1)
            vo.append(np.column_stack([np.full(n - 1, levels[k]), np.interp(edge + 0.48 * tclk, t, o)]))
            d.append(np.interp(edge + t0, t, dd))
    dev = np.array([(a - a.mean()) for a in d]); cc = np.corrcoef(dev) - np.eye(len(dev))
    rho = np.sqrt(np.sum(cc ** 2) / (len(dev) * (len(dev) - 1)))
    vo, d = np.vstack(vo), np.concatenate(d)
    x = np.array(levels)
    ones = np.array([(vo[vo[:, 0] == v, 1] > 0).sum() for v in x]); tot = np.array([(vo[:, 0] == v).sum() for v in x])

    def nll(p):
        q = np.clip(0.5 * (1 + special.erf((x - p[0]) / (np.sqrt(2) * abs(p[1])))), 1e-9, 1 - 1e-9)
        return -np.sum(ones * np.log(q) + (tot - ones) * np.log(1 - q))
    u = optimize.minimize(lambda p: nll(np.array(p) * 1e-6), [0.0, 100.0], method="Nelder-Mead").x
    h = 0.03 * u[1]                                              # 1-sigma error of sigma from the likelihood's curvature
    d2 = (nll((u + [0, h]) * 1e-6) - 2 * nll(u * 1e-6) + nll((u - [0, h]) * 1e-6)) / h ** 2
    g, c0 = np.polyfit(vo[:, 0], d, 1)
    s2 = np.std(d - g * vo[:, 0] - c0) / abs(g)
    ic = im / I_SPEC
    weak = np.sqrt(2) * L7.N_SLOPE * L7.UT * np.sqrt(L7.Q_E / (L7.C_LN * V_FALL))
    gk = 1 / (0.5 + np.sqrt(0.25 + ic))
    print(f"{case} (tail {tail}): {im*1e6:.1f} uA per side, IC = {ic:.2f}, {t0*1e9:.2f} ns to fall by {V_FALL} V, {en*1e12:.2f} pJ per decision")
    print("   ones: " + ", ".join(f"{v*1e6:+.0f} uV {a}/{b}" for v, a, b in zip(x, ones, tot)) + f"; undecided {(np.abs(vo[:, 1]) < 0.6).sum()}")
    print(f"   correlation between runs: rms {rho:.2f}, {1/np.sqrt(dev.shape[1]):.2f} expected for independent noise")
    print(f"   1. error-function fit: sigma {u[1]:.0f} +- {1/np.sqrt(d2):.0f} uV")
    print(f"   2. v(p)-v(q): gain {abs(g):.1f}, sigma {s2*1e6:.0f} +- {s2*1e6/np.sqrt(2*len(d)):.0f} uV")
    print(f"   key equation at {V_FALL} V: {weak*1e6:.0f} uV in weak inversion, {weak*np.sqrt(excess(ic))/gk*1e6:.0f} uV with the inversion factor")
    return np.column_stack([np.full(len(x), list(CASES).index(case)), x * 1e6, ones, tot, np.full(len(x), u[0]), np.full(len(x), u[1])])


def main():
    ap = argparse.ArgumentParser(description="Transient-noise simulation of the StrongARM comparator")
    ap.add_argument("--n", type=int, default=50, help="decisions per run (four runs per input level)")
    ap.add_argument("--jobs", type=int, default=4, help="circuits simulated at the same time")
    ap.add_argument("--parse-only", action="store_true")
    ap.add_argument("--check", action="store_true", help="only compare the noise model with the PDK")
    a = ap.parse_args()
    if a.check:
        return check()
    if not a.parse_only:
        nl = {f"cn_{c}_{k}_{r}": netlist(c, v, a.n, RUNS * k + r, f"cn_{c}_{k}_{r}")
              for c in CASES for k, v in enumerate(CASES[c][3]) for r in range(RUNS)}
        with ThreadPoolExecutor(a.jobs) as ex:
            list(ex.map(lambda kv: ch.run({kv[0]: kv[1]}), nl.items()))
    out = np.vstack([report(c) for c in CASES])
    np.savetxt(os.path.join(ch.DATA, "sg13_compnoise.csv"), out, delimiter=",",
               header="case,input_uV,ones,decisions,fit_offset_uV,fit_sigma_uV", comments="", fmt="%.6g")


if __name__ == "__main__":
    main()
