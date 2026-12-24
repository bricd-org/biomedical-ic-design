"""sg13_support.py -- the support circuits of a biosignal chip in SG13G2, simulated with ngspice:
the bias generator (Chapter 5), the right-leg drive (Chapter 12), the bandgap (Chapter 17), the regulator
(Chapter 27) and the clock oscillator (Chapter 29).

    python labs/spice/sg13_support.py                # all five, 5-15 minutes
    python labs/spice/sg13_support.py --only bias    # one of bias, bandgap, ldo, osc, rld
    python labs/spice/sg13_support.py --parse-only   # analyse the outputs of the last run

  bias     a 100 nA constant-gm (beta-multiplier) current source with a start-up circuit
  bandgap  a current-mode bandgap that makes 1.0 V from a 1.2 V supply with npn13G2 HBTs
  ldo      1.2 V from a battery, thick-oxide pass device, 4.7 uF external capacitor
  osc      a 1.024 MHz RC relaxation oscillator with two comparators
  rld      the right-leg drive amplifier, its loop closed through a model of the body

The bias currents of the other circuits, the regulator's reference and the right-leg drive's mid-supply are ideal sources, so that each
circuit can be judged on its own. Needs Docker and hpretl/iic-osic-tools:2026.10. Results go to
figsrc/data/sg13_support_*.csv; working files to labs/spice/char/.
"""
import argparse
import os
import re
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sg13_char as ch  # noqa: E402

VDD = 1.2
CORNERS = {"typ": ("mos_tt", "res_typ"), "slow": ("mos_ss", "res_wcs"), "fast": ("mos_ff", "res_bcs")}
N_MC = 100


def libs(mos="mos_tt", res="res_typ", hbt=None, cap=False, hv=False):
    s = f".lib cornerMOSlv.lib {mos}\n.lib cornerRES.lib {res}\n"
    if hv:
        s += f".lib cornerMOShv.lib {mos}\n"
    if hbt:
        s += f".lib cornerHBT.lib {hbt}\n"
    if cap:
        s += ".lib cornerCAP.lib cap_typ\n"
    return s


def mos(name, d, g, s, b, kind, w, l, m=1, mm=0, v="lv"):
    return f"X{name} {d} {g} {s} {b} sg13_{v}_{kind} w={w}u l={l}u ng=1 m={m} mm_ok={mm}\n"


def res(name, a, b, kind, l, mm=0):
    """A 0.5 um wide poly resistor, l in um (rppd: 260 Ohm/sq, rhigh: 1360 Ohm/sq)."""
    return f"X{name} {a} {b} 0 {kind} w=0.5u l={l}u mm_ok={mm}\n"


def startup(sense, pull, mm=0):
    """Pulls the PMOS mirror gate 'pull' low until the node 'sense' has risen; draws a few nA afterwards.
    SU5 is a thick-oxide device: a thin-oxide one leaks nanoamperes when off and bends the bandgap above 50 C."""
    return (mos("SU1", "su1", "su1", "vdd", "vdd", "pmos", 0.3, 10) + mos("SU2", "su2", "su2", "su1", "su1", "pmos", 0.3, 10)
            + mos("SU3", "st", "st", "su2", "su2", "pmos", 0.3, 10) + mos("SU4", "st", sense, 0, 0, "nmos", 2, 1)
            + mos("SU5", pull, "st", 0, 0, "nmos", 1, 1, v="hv"))


# ---------------------------------------------------------------- bias generator
R_BIAS = 1350.0            # um of 0.5 um rppd: about 700 kOhm
K_BIAS = 8


def bias_core(mm=0, su=True):
    return (mos("M1", "vbn", "vbn", 0, 0, "nmos", 5, 4, 1, mm) + mos("M2", "vbp", "vbn", "vs", 0, "nmos", 5, 4, K_BIAS, mm)
            + res("RS", "vs", 0, "rppd", R_BIAS, mm)
            + mos("M3", "vbn", "vbp", "vdd", "vdd", "pmos", 2, 20, 1, mm) + mos("M4", "vbp", "vbp", "vdd", "vdd", "pmos", 2, 20, 1, mm)
            + mos("M5", "iout", "vbp", "vdd", "vdd", "pmos", 2, 20, 1, mm) + "Vout iout 0 0.6\n"
            + (startup("vbn", "vbp") if su else ""))


def bias_netlists():
    nl = {}
    for c, (m, r) in CORNERS.items():
        nl[f"sup_bias_{c}"] = f"""* bias generator, {c}
{libs(m, r, hv=True)}Vdd vdd 0 {VDD}
{bias_core()}.nodeset v(vbn)=0.2 v(vbp)=0.7
.control
dc temp -20 100 5
wrdata /work/out/sup_bias_{c}_t.txt i(Vout) i(Vdd)
dc Vdd 0.6 1.5 0.02
wrdata /work/out/sup_bias_{c}_v.txt i(Vout) i(Vdd)
.endc
.end
"""
    for tag, su in (("su", True), ("nosu", False)):
        nl[f"sup_bias_{tag}"] = f"""* bias generator, supply ramp of 1 ms, start-up circuit: {su}
{libs(hv=True)}Vdd vdd 0 pwl(0 0 1m {VDD} 1 {VDD})
{bias_core(su=su)}Cp vbp vdd 1p
Cn vbn 0 1p
.control
tran 5u 10m 0 5u
wrdata /work/out/sup_bias_{tag}.txt i(Vout) v(vbn) v(vdd)
.endc
.end
"""
    nl["sup_bias_mc"] = f"""* bias generator, mismatch
{libs('mos_tt_mismatch', 'res_typ_mismatch', hv=True)}Vdd vdd 0 {VDD}
{bias_core(1)}.nodeset v(vbn)=0.2 v(vbp)=0.7
.control
set rndseed=5
let run = 0
dowhile run < {N_MC}
  op
  print i(Vout)
  mc_source
  let run = run + 1
end
.endc
.end
"""
    return nl


# ---------------------------------------------------------------- bandgap
R1_BG, R2_BG, R3_BG = 158.0, 1175.0, 1148.0       # um of 0.5 um rhigh


def bandgap_core(mm=0, vos=0.0):
    p = lambda n, d: mos(n, d, "pg", "vdd", "vdd", "pmos", 16, 10, 1, mm)
    return (p("P1", "a") + p("P2", "b") + p("P3", "vref")
            + f"XQ1 a a 0 0 npn13G2 Nx=1\n" + "".join(f"XQ2{k} c c 0 0 npn13G2 Nx=1\n" for k in range(8))
            + res("R1", "b", "c", "rhigh", R1_BG, mm) + res("R2A", "a", 0, "rhigh", R2_BG, mm)
            + res("R2B", "b", 0, "rhigh", R2_BG, mm) + res("R3", "vref", 0, "rhigh", R3_BG, mm)
            + f"Vos bx b {vos}\n"
            + mos("A1", "pg", "a", "t", 0, "nmos", 20, 4, 1, mm) + mos("A2", "y", "bx", "t", 0, "nmos", 20, 4, 1, mm)
            + mos("A3", "pg", "y", "vdd", "vdd", "pmos", 2, 20, 1, mm) + mos("A4", "y", "y", "vdd", "vdd", "pmos", 2, 20, 1, mm)
            + mos("A5", "t", "vbn", 0, 0, "nmos", 5, 4, 1, mm) + mos("A6", "vbn", "vbn", 0, 0, "nmos", 5, 4, 1, mm)
            + "Ibias vdd vbn 100n\nCc pg vdd 4p\nCl vref 0 10p\n" + startup("vref", "pg"))


def bandgap_netlists():
    nl = {}
    ns = ".nodeset v(a)=0.65 v(b)=0.65 v(vref)=1.0 v(pg)=0.75\n"
    for c, (m, r) in CORNERS.items():
        nl[f"sup_bg_{c}"] = f"""* current-mode bandgap, {c}
{libs(m, r, 'hbt_typ', hv=True)}Vdd vdd 0 dc {VDD} ac 1
{bandgap_core()}{ns}.control
dc temp -20 100 5
wrdata /work/out/sup_bg_{c}_t.txt v(vref) i(Vdd) v(a) v(c)
dc Vdd 1.0 1.5 0.01
wrdata /work/out/sup_bg_{c}_v.txt v(vref)
ac dec 10 1 1meg
wrdata /work/out/sup_bg_{c}_ac.txt vm(vref)
.endc
.end
"""
    nl["sup_bg_n"] = f"""* bandgap, output noise
{libs(hbt='hbt_typ', hv=True)}Vdd vdd 0 dc {VDD} ac 1
{bandgap_core()}{ns}.control
noise v(vref) Vdd dec 10 0.1 100k
setplot noise1
wrdata /work/out/sup_bg_n.txt onoise_spectrum
.endc
.end
"""
    nl["sup_bg_os"] = f"""* bandgap with 1 mV of amplifier offset
{libs(hbt='hbt_typ', hv=True)}Vdd vdd 0 {VDD}
{bandgap_core(vos=1e-3)}{ns}.control
op
print v(vref)
.endc
.end
"""
    nl["sup_bg_mc"] = f"""* bandgap, mismatch of the MOSFETs and resistors
{libs('mos_tt_mismatch', 'res_typ_mismatch', 'hbt_typ', hv=True)}Vdd vdd 0 {VDD}
{bandgap_core(1)}{ns}.control
set rndseed=5
let run = 0
dowhile run < {N_MC}
  op
  print v(vref)
  mc_source
  let run = run + 1
end
.endc
.end
"""
    nl["sup_bg_su"] = f"""* bandgap, supply ramp of 1 ms
{libs(hbt='hbt_typ', hv=True)}Vdd vdd 0 pwl(0 0 1m {VDD} 1 {VDD})
{bandgap_core()}.control
tran 2u 5m 0 5u
wrdata /work/out/sup_bg_su.txt v(vref)
.endc
.end
"""
    return nl


# ---------------------------------------------------------------- regulator
def ldo_core(vin, cl="4.7u", esr=0.02):
    hv = dict(v="hv")
    return (f"Vin vin 0 dc {vin} ac 1\nVref ref 0 1.0\n"
            + mos("LP", "out", "pg", "vin", "vin", "pmos", 40, 0.4, 4, **hv)
            + mos("L1", "pg", "ref", "t", 0, "nmos", 10, 2, 2, **hv) + mos("L2", "y", "fb", "t", 0, "nmos", 10, 2, 2, **hv)
            + mos("L3", "pg", "y", "vin", "vin", "pmos", 2, 4, 1, **hv) + mos("L4", "y", "y", "vin", "vin", "pmos", 2, 4, 1, **hv)
            + mos("L5", "t", "vbn", 0, 0, "nmos", 5, 4, 8) + mos("L6", "vbn", "vbn", 0, 0, "nmos", 5, 4, 1)
            + "Ibias vin vbn 100n\nR1 out fb 400k\nR2 fb 0 2meg\n" + f"CL out ox {cl}\nRe ox 0 {esr}\n")


def ldo_netlists():
    nl = {}
    ns = ".nodeset v(out)=1.2 v(fb)=1.0\n"
    for vin in (1.35, 1.4, 1.5, 1.6, 1.8, 3.0):
        nl[f"sup_ldo_{vin}"] = f"""* regulator, Vin = {vin}
{libs(hv=True)}{ldo_core(vin)}Il out 0 100u
{ns}.control
op
print i(Vin) v(out)
ac dec 20 0.1 10meg
wrdata /work/out/sup_ldo_ac_{vin}.txt vm(out)
noise v(out) Vin dec 10 0.1 100k
setplot noise1
wrdata /work/out/sup_ldo_n_{vin}.txt onoise_spectrum
.endc
.end
"""
    nl["sup_ldo_dc"] = f"""* regulator, dropout and load regulation
{libs(hv=True)}{ldo_core(1.8)}Il out 0 100u
{ns}.control
dc Vin 1.0 3.3 0.01
wrdata /work/out/sup_ldo_vin.txt v(out) i(Vin)
dc Il 1u 1m 5u
wrdata /work/out/sup_ldo_il.txt v(out)
.endc
.end
"""
    nl["sup_ldo_step"] = f"""* regulator, load step 20 to 150 uA
{libs(hv=True)}{ldo_core(1.8)}Il out 0 pulse(20u 150u 2m 1u 1u 4m 20m)
{ns}.control
tran 5u 12m 0 5u
wrdata /work/out/sup_ldo_step.txt v(out)
.endc
.end
"""
    # loop gain: break the loop at fb with a huge inductor and drive the amplifier's feedback input
    lg = ldo_core(1.8).replace("Vin vin 0 dc 1.8 ac 1", "Vin vin 0 1.8").replace(" y fb t ", " y fx t ")
    nl["sup_ldo_loop"] = f"""* regulator, loop gain
{libs(hv=True)}{lg}Il out 0 100u
Lb fx fb 1g
Cb fx vt 1
Vt vt 0 dc 0 ac 1
{ns}.control
ac dec 20 0.1 10meg
wrdata /work/out/sup_ldo_loop.txt vdb(fb) cph(fb)
.endc
.end
"""
    return nl


# ---------------------------------------------------------------- oscillator
C_OSC = 17.87              # um, side of the square MIM timing capacitors
R_OSC = 1880.0             # um of 0.5 um rppd: about 970 kOhm


def osc_core():
    s = mos("B0", "vbp", "vbp", "vdd", "vdd", "pmos", 4, 4) + mos("BR", "vr", "vbp", "vdd", "vdd", "pmos", 4, 4)
    s += res("RR", "vr", 0, "rppd", R_OSC) + "Cr vr 0 5p\n"
    s += mos("N0", "vbn", "vbn", 0, 0, "nmos", 4, 2) + mos("BN", "vbn", "vbp", "vdd", "vdd", "pmos", 4, 4)
    for k, (on, off) in ((1, ("q", "qb")), (2, ("qb", "q"))):       # phase k: capacitor k charges while its switch is off
        s += (mos(f"C{k}P", f"c{k}", "vbp", "vdd", "vdd", "pmos", 4, 4)
              + mos(f"C{k}S", f"c{k}", off, 0, 0, "nmos", 2, 0.13)
              + f"XC{k} c{k} 0 cap_cmim w={C_OSC}u l={C_OSC}u\n"
              # comparator: NMOS pair (capacitor against vr), PMOS mirror, inverter; z goes low when c > vr
              + mos(f"K{k}1", f"x{k}", f"c{k}", f"kt{k}", 0, "nmos", 4, 0.5) + mos(f"K{k}2", f"y{k}", "vr", f"kt{k}", 0, "nmos", 4, 0.5)
              + mos(f"K{k}3", f"x{k}", f"x{k}", "vdd", "vdd", "pmos", 1, 0.5) + mos(f"K{k}4", f"y{k}", f"x{k}", "vdd", "vdd", "pmos", 1, 0.5)
              + mos(f"K{k}5", f"kt{k}", "vbn", 0, 0, "nmos", 4, 2)
              + mos(f"K{k}6", f"z{k}", f"y{k}", "vdd", "vdd", "pmos", 1, 0.13) + mos(f"K{k}7", f"z{k}", f"y{k}", 0, 0, "nmos", 0.3, 0.13)
              # two more inverters sharpen the edge: without them the capacitor resets before the latch has flipped
              + "".join(mos(f"I{k}{n}P", b, a, "vdd", "vdd", "pmos", 0.6, 0.13) + mos(f"I{k}{n}N", b, a, 0, 0, "nmos", 0.3, 0.13)
                        for n, a, b in ((1, f"z{k}", f"za{k}"), (2, f"za{k}", f"zb{k}"))))
    # NAND latch: zb1 low (capacitor 1 full) sets qb, zb2 low sets q
    for y, a, b, t in (("q", "zb2", "qb", 1), ("qb", "zb1", "q", 2)):
        s += (mos(f"G{t}A", y, a, "vdd", "vdd", "pmos", 1, 0.13) + mos(f"G{t}B", y, b, "vdd", "vdd", "pmos", 1, 0.13)
              + mos(f"G{t}C", y, a, f"g{t}", 0, "nmos", 1, 0.13) + mos(f"G{t}D", f"g{t}", b, 0, 0, "nmos", 1, 0.13)
              + f"CG{t} {y} 0 20f\n")                  # wiring and the divider's input
    return s


OSC_RUNS = [(f"t{t}", "typ", t, VDD) for t in (0, 27, 45, 85)] + \
           [("v1.1", "typ", 27, 1.1), ("v1.3", "typ", 27, 1.3), ("slow", "slow", 27, VDD), ("fast", "fast", 27, VDD)]


def osc_netlists():
    # a short time step: with 2 ns steps the simulator lands on the latch's metastable point and stays there
    nl = {}
    for tag, c, temp, vdd in OSC_RUNS:
        m, r = CORNERS[c]
        nl[f"sup_osc_{tag}"] = f"""* RC relaxation oscillator, {c}, {temp} C, {vdd} V
{libs(m, r, cap=True)}.temp {temp}
Vdd vdd 0 {vdd}
Iref vbp 0 {0.5e-6*(273.15+temp)/300.15:.4g}
{osc_core()}.ic v(c1)=0 v(c2)=0 v(q)={vdd} v(qb)=0
.control
option trtol=1
tran 0.2n 4u 0 0.2n
wrdata /work/out/sup_osc_{tag}.txt v(q) v(c1) v(c2) i(Vdd) v(vr)
.endc
.end
"""
    return nl


# ---------------------------------------------------------------- right-leg drive
C_RLD = 60.0               # um, side of the two MIM capacitors that make the amplifier an integrator (10.8 pF)
K_RLD = 10                 # output stage current in units of 0.1 uA
RLD_CB = (50, 100, 200, 300, 500)                  # body capacitance, pF
RLD_K = (2, 5, 10, 20)
RLD_OP = {"typ": ("typ", 27), "slow": ("slow", 27), "fast": ("fast", 27), "t0": ("typ", 0), "t45": ("typ", 45)}
RLD_STEPS, RLD_T = 8, 60e-3                        # overload test: mains 1x to 8x, three cycles each


def rld_core(k=K_RLD, temp=27, mm=0):
    """Two-stage amplifier used open loop: gm1/Cc makes it an integrator with a 5 kHz unity-gain frequency.
    'sns' is the average of the electrode voltages (ideal here), 'mid' the mid-supply, 'out' drives Ro."""
    return (mos("R1", "pn", "sns", "t", 0, "nmos", 2, 2, 1, mm) + mos("R2", "pg", "mid", "t", 0, "nmos", 2, 2, 1, mm)
            + mos("R3", "pn", "pn", "vdd", "vdd", "pmos", 1, 5, 1, mm) + mos("R4", "pg", "pn", "vdd", "vdd", "pmos", 1, 5, 1, mm)
            + mos("R5", "t", "vbn", 0, 0, "nmos", 0.5, 10, 1, mm) + mos("R6", "vbn", "vbn", 0, 0, "nmos", 0.5, 10, 5, mm)
            + mos("R7", "out", "pg", "vdd", "vdd", "pmos", 2, 0.5, k, mm) + mos("R8", "out", "vbn", 0, 0, "nmos", 0.5, 10, 5 * k, mm)
            + f"XCc pg out cap_cmim w={C_RLD}u l={C_RLD}u m=2\nIbias vdd vbn {100e-9 * (273.15 + temp) / 300.15:.4g}\nVmid mid 0 0.6\n")


def rld_body(mains="dc 0"):
    """Safety resistor, right-leg electrode (1k + 51k||47n), body to earth (200 pF) and to the mains (3 pF)."""
    return f"Ro out rl 150k\nRe1 rl re 1k\nRe2 re bd 51k\nCe re bd 47n\nCb bd 0 200p\nCm ma bd 3p\nVma ma 0 {mains}\n"


def rld_netlists():
    nl = {}
    ns = ".nodeset v(out)=0.6 v(bd)=0.6 v(sns)=0.6 v(pg)=0.85\n"
    brk = "Lb sns bd 1g\nCx sns vt 1\nVt vt 0 dc 0 ac 1\n"                 # breaks the loop at the sense input
    ac = "ac dec 40 0.1 1meg\nwrdata /work/out/{}.txt vdb(bd) cph(bd)\n"
    for tag, (c, temp) in RLD_OP.items():
        m, r = CORNERS[c]
        nl[f"sup_rld_{tag}"] = f"""* right-leg drive, loop gain, {c}, {temp} C
{libs(m, r, cap=True)}.temp {temp}
Vdd vdd 0 {VDD}
{rld_core(temp=temp)}{rld_body()}{brk}{ns}.control
op
print i(Vdd) i(Vmid) v(out)
""" + "".join(f"alter cb = {cb}p\n" + ac.format(f"sup_rld_{tag}_{cb}") for cb in RLD_CB) + ".endc\n.end\n"
    for k in RLD_K:
        nl[f"sup_rld_k{k}"] = f"""* right-leg drive, loop gain with an output stage of {k/10} uA
{libs(cap=True)}Vdd vdd 0 {VDD}
{rld_core(k)}{rld_body()}{brk}{ns}.control
op
print i(Vdd)
""" + "".join(f"alter cb = {cb}p\n" + ac.format(f"sup_rld_k{k}_{cb}") for cb in RLD_CB) + ".endc\n.end\n"
        if k == RLD_K[0]:
            continue
        nl[f"sup_rld_ov{k}"] = f"""* right-leg drive in the loop, mains coupling rising from 1x to {RLD_STEPS}x
{libs(cap=True)}Vdd vdd 0 {VDD}
{rld_core(k)}{rld_body().replace("Vma ma 0 dc 0", f"Bma ma 0 v = {230*np.sqrt(2):.2f}*(1+floor(time/{RLD_T}+1e-9))*sin(314.159265*time)")}Rs sns bd 1
{ns}.control
tran 40u {RLD_STEPS*RLD_T} 0 40u
wrdata /work/out/sup_rld_ov{k}.txt v(bd) v(out)
.endc
.end
"""
    nl["sup_rld_cl"] = f"""* right-leg drive in the loop: residual mains and noise on the body, start from a body at 0 V
{libs(cap=True)}Vdd vdd 0 {VDD}
{rld_core()}{rld_body("dc 0 ac 230")}Rs sns bd 1
{ns}.control
ac lin 1 50 50
print vm(bd)
ac lin 1 60 60
print vm(bd)
noise v(bd) Vma dec 20 0.5 100k
setplot noise1
wrdata /work/out/sup_rld_n.txt onoise_spectrum
.endc
.end
"""
    nl["sup_rld_su"] = f"""* right-leg drive, body starts at 0 V
{libs(cap=True)}Vdd vdd 0 {VDD}
{rld_core()}{rld_body()}Rs sns bd 1
.ic v(bd)=0 v(re)=0 v(rl)=0
.control
tran 1u 5m 0 1u
wrdata /work/out/sup_rld_su.txt v(bd) v(out)
.endc
.end
"""
    # fault: the sense input stuck at a rail and the body held by something else
    nl["sup_rld_fault"] = f"""* right-leg drive, saturated
{libs(cap=True)}Vdd vdd 0 {VDD}
{rld_core()}{rld_body()}Vs sns 0 0
Vbd bd 0 0
.control
op
print i(Vbd)
alter vs = 1.2
alter vbd = 1.2
op
print i(Vbd)
.endc
.end
"""
    nl["sup_rld_mc"] = f"""* right-leg drive, mismatch: the voltage it holds the body at
{libs('mos_tt_mismatch', 'res_typ', cap=True)}Vdd vdd 0 {VDD}
{rld_core(mm=1)}{rld_body()}Rs sns bd 1
{ns}.control
set rndseed=5
let run = 0
dowhile run < {N_MC}
  op
  print v(bd)
  mc_source
  let run = run + 1
end
.endc
.end
"""
    return nl


PARTS = {"bias": bias_netlists, "bandgap": bandgap_netlists, "ldo": ldo_netlists, "osc": osc_netlists, "rld": rld_netlists}


# ---------------------------------------------------------------- analysis
def grab(tag, expr):
    log = open(os.path.join(ch.OUT, tag + ".log")).read()
    return np.array([float(v) for v in re.findall(rf"^{re.escape(expr)}\s*=\s*([-+0-9.eE]+)", log, re.M)])


def csv(name, head, cols):
    path = os.path.join(ch.DATA, f"sg13_support_{name}.csv")
    np.savetxt(path, np.column_stack(cols), delimiter=",", header=head, comments="", fmt="%.6g")


def at(x, y, x0):
    return float(np.interp(x0, x, y))


def report_bias():
    t = {c: ch.load(f"sup_bias_{c}_t", 2) for c in CORNERS}
    v = {c: ch.load(f"sup_bias_{c}_v", 2) for c in CORNERS}
    csv("bias_t", "temp_C,typ_A,slow_A,fast_A,typ_total_A", [t["typ"][0]] + [t[c][1] for c in CORNERS] + [-t["typ"][2]])
    csv("bias_v", "vdd_V,typ_A,slow_A,fast_A", [v["typ"][0]] + [v[c][1] for c in CORNERS])
    T, I, It = t["typ"]
    i27 = at(T, I, 27)
    print(f"bias: {i27*1e9:.1f} nA at 27 C, supply current {-at(T, It, 27)*1e9:.0f} nA; "
          f"{(at(T, I, 45) - at(T, I, 0)) / 45 / i27 * 100:.2f} %/K over 0-45 C (PTAT: 0.33)")
    print("      corners at 27 C: " + ", ".join(f"{c} {at(t[c][0], t[c][1], 27)*1e9:.1f} nA" for c in CORNERS))
    V, Iv = v["typ"][:2]
    print(f"      supply sensitivity {(at(V, Iv, 1.3) - at(V, Iv, 1.1)) / 0.2 / i27 * 100:.1f} %/V over 1.1-1.3 V; "
          f"90 % of its value from {V[np.argmax(Iv > 0.9*i27)]:.2f} V")
    mc = grab("sup_bias_mc", "i(vout)")
    print(f"      mismatch, {len(mc)} samples: sigma {mc.std(ddof=1)/mc.mean()*100:.1f} %")
    a, b = ch.load("sup_bias_su", 3), ch.load("sup_bias_nosu", 3)
    tt = np.linspace(0, 10e-3, 501)
    csv("bias_su", "t_s,with_A,without_A,vdd_V", [tt, np.interp(tt, a[0], a[1]), np.interp(tt, b[0], b[1]), np.interp(tt, a[0], a[3])])
    print(f"      10 ms after a 1 ms supply ramp: {a[1][-1]*1e9:.1f} nA with the start-up circuit, {b[1][-1]*1e9:.3g} nA without")


def report_bandgap():
    t = {c: ch.load(f"sup_bg_{c}_t", 4) for c in CORNERS}
    csv("bg_t", "temp_C,typ_V,slow_V,fast_V,vbe1_V,vbe2_V", [t["typ"][0]] + [t[c][1] for c in CORNERS] + t["typ"][3:5])
    T, V, I = t["typ"][:3]
    k, kb = (T >= 0) & (T <= 85), (T >= 0) & (T <= 45)
    print(f"bandgap: Vref {at(T, V, 27):.4f} V, supply {-at(T, I, 27)*1e6:.2f} uA; 0-85 C spread {np.ptp(V[k])*1e3:.2f} mV "
          f"= {np.ptp(V[k])/V[k].mean()/85*1e6:.0f} ppm/K, 0-45 C {np.ptp(V[kb])*1e3:.2f} mV; corners " + ", ".join(f"{c} {at(t[c][0], t[c][1], 27):.4f}" for c in CORNERS))
    print(f"         VBE {at(T, t['typ'][3], 27)*1e3:.0f} mV, slope {np.polyfit(T[k], t['typ'][3][k], 1)[0]*1e3:.2f} mV/K, "
          f"dVBE {at(T, t['typ'][3]-t['typ'][4], 27)*1e3:.1f} mV")
    vv = ch.load("sup_bg_typ_v", 1)
    csv("bg_v", "vdd_V,vref_V", vv)
    print(f"         Vref at 1.1 / 1.15 / 1.2 / 1.3 V: " + " / ".join(f"{at(vv[0], vv[1], x):.4f}" for x in (1.1, 1.15, 1.2, 1.3)))
    f, a = ch.load("sup_bg_typ_ac", 1)
    fn, n = ch.load("sup_bg_n", 1)
    b = (fn >= 0.5) & (fn <= 1e3)
    tr = np.trapz if hasattr(np, "trapz") else np.trapezoid
    print(f"         supply rejection {-20*np.log10(at(f, a, 50)):.0f} dB at 50 Hz; noise {at(fn, n, 1)*1e6:.1f} uV/rtHz at 1 Hz, "
          f"{np.sqrt(tr(n[b]**2, fn[b]))*1e6:.0f} uVrms over 0.5 Hz-1 kHz")
    mc, os1 = grab("sup_bg_mc", "v(vref)"), grab("sup_bg_os", "v(vref)")
    csv("bg_mc", "vref_V", [mc])
    print(f"         mismatch, {len(mc)} samples: sigma {mc.std(ddof=1)*1e3:.1f} mV; 1 mV of amplifier offset moves Vref by "
          f"{(os1[0]-at(T, V, 27))*1e3:.1f} mV")
    s = ch.load("sup_bg_su", 1)
    ok = np.abs(s[1] - s[1][-1]) < 0.01 * s[1][-1]
    print(f"         start-up: {s[1][-1]:.3f} V, within 1 % from {s[0][len(ok) - np.argmin(ok[::-1])]*1e3:.2f} ms (ramp ends at 1 ms)")


def report_ldo():
    tr = np.trapz if hasattr(np, "trapz") else np.trapezoid
    cols = None
    for vin in (1.35, 1.4, 1.5, 1.6, 1.8, 3.0):
        f, a = ch.load(f"sup_ldo_ac_{vin}", 1)
        fn, n = ch.load(f"sup_ldo_n_{vin}", 1)
        cols = [f, a] if cols is None else cols + [a]
        b1, b2 = (fn >= 0.5) & (fn <= 100), (fn >= 0.5) & (fn <= 1e4)
        iq = -grab(f"sup_ldo_{vin}", "i(vin)")[0] - 100e-6
        print(f"ldo: Vin {vin} V: Iq {iq*1e6:.2f} uA, rejection " + " / ".join(f"{-20*np.log10(at(f, a, x)):.0f}" for x in (50, 4e3, 512e3))
              + f" dB at 50 Hz / 4 kHz / 512 kHz; noise {np.sqrt(tr(n[b1]**2, fn[b1]))*1e6:.0f} uVrms 0.5-100 Hz, "
                f"{np.sqrt(tr(n[b2]**2, fn[b2]))*1e6:.0f} uVrms to 10 kHz")
    csv("ldo_ac", "f_Hz,vin1.35,vin1.4,vin1.5,vin1.6,vin1.8,vin3.0", cols)
    v, o, i = ch.load("sup_ldo_vin", 2)
    csv("ldo_vin", "vin_V,vout_V", [v, o])
    print(f"     Vout {at(v, o, 1.8):.4f} V; within 1 % from Vin = {v[len(o) - np.argmax(np.abs(o[::-1]/at(v, o, 1.8) - 1) > 0.01)]:.2f} V at 100 uA; "
          f"line {(at(v, o, 3.0)-at(v, o, 1.5))/1.5*1e3:.2f} mV/V")
    il, o = ch.load("sup_ldo_il", 1)
    print(f"     load regulation 10 to 200 uA: {(at(il, o, 2e-4)-at(il, o, 1e-5))*1e3:.2f} mV")
    f, g, p = ch.load("sup_ldo_loop", 2)
    k = np.argmax(g < 0)
    print(f"     loop gain {g[0]:.0f} dB, crossover {f[k]/1e3:.1f} kHz, phase margin {np.degrees(p[k] - p[0]) + 180:.0f} deg")
    t, o = ch.load("sup_ldo_step", 1)
    tt = np.linspace(1e-3, 10e-3, 901)
    csv("ldo_step", "t_s,vout_V", [tt, np.interp(tt, t, o)])
    print(f"     load step 20 to 150 uA: {(o[(t > 2e-3) & (t < 6e-3)].min() - at(t, o, 1.9e-3))*1e3:.2f} mV dip")


def report_osc():
    rows = []
    for tag, c, temp, vdd in OSC_RUNS:
        t, q, c1, c2, i, vr = ch.load(f"sup_osc_{tag}", 5)
        k = t > 0.6e-6
        t, q = t[k], q[k]
        up = np.where((q[:-1] < vdd / 2) & (q[1:] >= vdd / 2))[0]
        te = t[up] + (vdd / 2 - q[up]) / (q[up + 1] - q[up]) * (t[up + 1] - t[up])
        f = (len(te) - 1) / (te[-1] - te[0])
        rows.append((temp, vdd, f, np.trapz(-i[k], t) / (t[-1] - t[0]) if hasattr(np, "trapz") else np.nan))
        print(f"osc {tag:5s}: {f/1e6:.4f} MHz, supply {rows[-1][3]*1e6:.2f} uA, vr {vr[-1]*1e3:.0f} mV, "
              f"peak on C1 {c1[k].max()*1e3:.0f} mV")
        if tag == "t27":
            tt = np.linspace(1e-6, 4e-6, 1501)
            csv("osc_wave", "t_s,q_V,c1_V,c2_V,vr_V", [tt] + [np.interp(tt, t, y) for y in (q, c1[k], c2[k], vr[k])])
    csv("osc", "temp_C,vdd_V,f_Hz,i_A", list(zip(*rows)))


def rld_loop(tag):
    """(loop gain at 50 Hz, crossover in Hz, phase margin in degrees) of one loop-gain run."""
    f, g, p = ch.load(tag, 2)
    k = np.argmax(g < 0)
    x = g[k - 1] / (g[k - 1] - g[k])                                    # interpolate the 0 dB crossing
    return 10 ** (at(f, g, 50) / 20), f[k - 1] * (f[k] / f[k - 1]) ** x, 180 + np.degrees(p[k - 1] + x * (p[k] - p[k - 1]) - p[0])


def report_rld():
    tr = np.trapz if hasattr(np, "trapz") else np.trapezoid
    for tag in RLD_OP:
        r = [rld_loop(f"sup_rld_{tag}_{cb}") for cb in RLD_CB]
        print(f"rld {tag:4s}: supply {-grab(f'sup_rld_{tag}', 'i(vdd)')[0]*1e6:.2f} uA; loop gain {r[2][0]:.0f} at 50 Hz, crossover "
              f"{r[2][1]/1e3:.2f} kHz (200 pF); phase margin at {RLD_CB} pF: " + " / ".join(f"{x[2]:.0f}" for x in r))
    pm = {k: [rld_loop(f"sup_rld_k{k}_{cb}")[2] for cb in RLD_CB] for k in RLD_K}
    isup = {k: -grab(f"sup_rld_k{k}", "i(vdd)")[0] for k in RLD_K}
    csv("rld_pm", "cb_pF," + ",".join(f"pm_{k}" for k in RLD_K), [RLD_CB] + [pm[k] for k in RLD_K])
    vcm = {}
    print(f"    output stage {RLD_K[0]/10} uA: supply {isup[RLD_K[0]]*1e6:.2f} uA, phase margin " + " / ".join(f"{x:.0f}" for x in pm[RLD_K[0]]))
    for k in RLD_K[1:]:
        t, b, o = ch.load(f"sup_rld_ov{k}", 2)
        tt = np.arange(0, RLD_STEPS * RLD_T, 1e-5)
        b, n = np.interp(tt, t, b), int(round(20e-3 / 1e-5))
        ends = [int(round((j + 1) * RLD_T / 1e-5)) for j in range(RLD_STEPS)]
        vcm[k] = [b[e - n:e].std() for e in ends]                       # rms over the last mains cycle of each step
        print(f"    output stage {k/10} uA: supply {isup[k]*1e6:.2f} uA, phase margin " + " / ".join(f"{x:.0f}" for x in pm[k])
              + "; body (uVrms) at 1x.. mains: " + " ".join(f"{v*1e6:.0f}" for v in vcm[k]))
    csv("rld_ov", "mains," + ",".join(f"vcm_{k}" for k in vcm), [np.arange(1, RLD_STEPS + 1)] + list(vcm.values()))
    print("    residual on the body, 230 V mains at 50 / 60 Hz: " + " / ".join(f"{x*1e6:.0f} uVrms" for x in grab("sup_rld_cl", "vm(bd)")))
    f, n = ch.load("sup_rld_n", 1)
    b = f <= 100
    print(f"    noise on the body {np.sqrt(tr(n[b]**2, f[b]))*1e6:.1f} uVrms over 0.5-100 Hz")
    mc = grab("sup_rld_mc", "v(bd)")
    print(f"    mismatch, {len(mc)} samples: body at {mc.mean()*1e3:.1f} mV, sigma {mc.std(ddof=1)*1e3:.1f} mV")
    print("    saturated, body at 0 V / 1.2 V: " + " / ".join(f"{x*1e6:.2f} uA" for x in grab("sup_rld_fault", "i(vbd)"))
          + f"; gate current of the sense input's twin {abs(grab('sup_rld_typ', 'i(vmid)')[0])*1e15:.0f} fA")
    t, b, o = ch.load("sup_rld_su", 2)
    off = np.abs(b - b[-1]) > 6e-3
    print(f"    body from 0 V: within 6 mV after {t[len(t) - np.argmax(off[::-1])]*1e3:.2f} ms, peak {b.max()*1e3:.0f} mV")


REPORT = {"bias": report_bias, "bandgap": report_bandgap, "ldo": report_ldo, "osc": report_osc, "rld": report_rld}


def main():
    ap = argparse.ArgumentParser(description="Support circuits in SG13G2: bias, bandgap, regulator, oscillator, right-leg drive")
    ap.add_argument("--only", choices=list(PARTS), help="run one circuit")
    ap.add_argument("--parse-only", action="store_true", help="analyse the outputs of the last run")
    ap.add_argument("--jobs", type=int, default=4, help="circuits simulated at the same time")
    args = ap.parse_args()
    parts = [args.only] if args.only else list(PARTS)
    if not args.parse_only:
        nl = {k: v for p in parts for k, v in PARTS[p]().items()}
        with ThreadPoolExecutor(args.jobs) as ex:                          # one container per circuit
            list(ex.map(lambda kv: ch.run({kv[0]: kv[1]}), nl.items()))
    for p in parts:
        REPORT[p]()


if __name__ == "__main__":
    main()
