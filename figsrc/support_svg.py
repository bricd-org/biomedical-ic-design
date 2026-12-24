"""Write the schematics of the support circuits: assets/figs/ch05_bias_sch.svg (constant-gm bias generator) and
assets/figs/ch17_bandgap_sch.svg (current-mode bandgap)."""
import os

FIGS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "figs")
INK, SEC, AMB, BLU, RED = "#1D2A30", "#56656B", "#9A6212", "#1F64A8", "#B5473A"


class Sheet:
    def __init__(self, name, w, h, title):
        self.name, self.o = name, []
        self.o.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
                      f'font-family="\'Libre Franklin\', \'Helvetica Neue\', Arial, sans-serif">\n  <title>{title}</title>')

    def wire(self, d, col=INK, w=1.5, dash=False):
        self.o.append(f'  <path d="{d}" stroke="{col}" stroke-width="{w}" fill="none"' + (' stroke-dasharray="5 4"' if dash else "") + "/>")

    def dot(self, x, y):
        self.o.append(f'  <circle cx="{x}" cy="{y}" r="2.6" fill="{INK}"/>')

    def text(self, x, y, t, size=9.5, col=SEC, anchor="start", bold=False, italic=False):
        self.o.append(f'  <text x="{x}" y="{y}" font-size="{size}" fill="{col}" text-anchor="{anchor}"'
                      + (' font-weight="700"' if bold else "") + (' font-style="italic"' if italic else "") + f">{t}</text>")

    def gnd(self, x, y):
        self.wire(f"M{x} {y} V{y+6} M{x-8} {y+6} H{x+8} M{x-5} {y+9.5} H{x+5} M{x-2} {y+13} H{x+2}")

    def mos(self, x, y, p=False, left=True, col=INK):
        """Channel at x, centre y; drain and source at y -+ 20; gate 20 to the left (or right)."""
        s = -1 if left else 1
        self.wire(f"M{x} {y-20} V{y-9} H{x+s*7} M{x} {y+20} V{y+9} H{x+s*7} M{x+s*7} {y-13} V{y+13} M{x+s*11} {y-11} V{y+11}", col)
        if p:
            self.o.append(f'  <circle cx="{x+s*13.5}" cy="{y}" r="2.5" fill="#fff" stroke="{col}" stroke-width="1.4"/>')
            self.wire(f"M{x+s*16} {y} H{x+s*22}", col)
        else:
            self.wire(f"M{x+s*11} {y} H{x+s*22}", col)

    def res(self, x, y0, y1, label, side=1):
        """Vertical resistor between y0 and y1."""
        m = (y0 + y1) / 2
        self.wire(f"M{x} {y0} V{m-15} M{x} {m+15} V{y1}")
        self.o.append(f'  <rect x="{x-6}" y="{m-15}" width="12" height="30" rx="2" fill="#fff" stroke="{INK}" stroke-width="1.5"/>')
        self.text(x + side * 11, m + 3.5, label, 10, INK, "start" if side > 0 else "end", italic=True)

    def npn(self, x, y, label):
        """Diode-connected npn, collector at (x, y-22), emitter to ground."""
        self.wire(f"M{x} {y-22} V{y-13} L{x-10} {y-4} M{x-10} {y+4} L{x} {y+13} V{y+22}")
        self.wire(f"M{x-10} {y-11} V{y+11}", w=2.4)
        self.wire(f"M{x-10} {y} H{x-20} V{y-17} H{x}", w=1.3)
        self.o.append(f'  <path d="M{x} {y+13} l-7.5 -2.2 l4 -4.6 z" fill="{INK}"/>')
        self.dot(x, y - 17)
        self.gnd(x, y + 22)
        self.text(x + 9, y + 3, label, 9.5, INK)

    def save(self):
        with open(os.path.join(FIGS, self.name), "w") as fh:
            fh.write("\n".join(self.o + ["</svg>", ""]))
        print("wrote", self.name)


def sub(a, b):
    return f'{a}<tspan font-size="7" dy="2.5">{b}</tspan><tspan dy="-2.5">&#8203;</tspan>'


def bias():
    s = Sheet("ch05_bias_sch.svg", 720, 270, "A constant-gm bias generator: two NMOS devices of ratio 1 to 8 with a source resistor, "
              "a PMOS mirror, an output device, and a start-up circuit that switches itself off")
    VDD, YP, YN = 26, 66, 160
    s.wire(f"M40 {VDD} H640", w=2); s.text(646, VDD + 4, sub("V", "DD") + " = 1.2 V", 10, INK, bold=True)
    x1, x2, x3 = 300, 420, 540
    # PMOS mirror: gates on one line
    for x, lab in ((x1, "M3"), (x2, "M4"), (x3, "M5")):
        s.wire(f"M{x} {VDD} V{YP-20}"); s.mos(x, YP, p=True, left=(x != x1) or True)
        s.text(x + 8, YP + 4, lab, 9.5, INK, bold=True)
    gy = YP + 34
    for x in (x1, x2, x3):
        s.wire(f"M{x-22} {YP} H{x-28} V{gy}")
    s.wire(f"M{x1-28} {gy} H{x2} M{x2} {gy} H{x3-28}"); s.dot(x2, gy); s.dot(x2 - 28, gy)
    # crossing of the gate line and M3's drain: hop drawn as a gap
    s.o.append(f'  <rect x="{x1-4}" y="{gy-2}" width="8" height="4" fill="#fff"/>')
    s.wire(f"M{x1} {YP+20} V{YN-20}"); s.wire(f"M{x2} {YP+20} V{YN-20}")
    # NMOS pair, gates facing each other
    s.mos(x1, YN, left=False); s.mos(x2, YN)
    s.wire(f"M{x1+22} {YN} H{x2-22}")
    s.wire(f"M{x1} {YN-30} H{x1+34} V{YN}"); s.dot(x1, YN - 30); s.dot(x1 + 34, YN)
    s.text(x1 - 10, YN + 4, "M1, 1×", 9.5, INK, "end", bold=True); s.text(x2 + 8, YN + 4, "M2, " + '<tspan font-style="italic">K</tspan>× = 8×', 9.5, INK, bold=True)
    s.gnd(x1, YN + 20); s.res(x2, YN + 20, YN + 74, sub("R", "s") + ' <tspan font-style="normal" font-size="9">702 kΩ</tspan>'); s.gnd(x2, YN + 74)
    s.text(x1 + 40, YN - 6, "n", 9, BLU, bold=True); s.text(x2 + 6, gy - 5, "p", 9, BLU, bold=True)
    # output
    s.wire(f"M{x3} {YP+20} V{YP+58}"); s.o.append(f'  <path d="M{x3} {YP+66} l-4 -9 h8 z" fill="{AMB}"/>')
    s.text(x3, YP + 82, sub("I", "out") + ' <tspan font-style="normal">= 100 nA</tspan>', 10.5, AMB, "middle", italic=True)
    s.text(x3, YP + 97, "and more copies", 9, SEC, "middle")
    # start-up
    s.o.append(f'  <rect x="52" y="40" width="176" height="196" rx="4" fill="none" stroke="{AMB}" stroke-width="1.2" stroke-dasharray="5 4"/>')
    s.text(140, 252, "start-up: off once n has risen", 9.5, AMB, "middle", bold=True)
    xs = 104
    s.wire(f"M{xs} {VDD} V60"); s.o.append(f'  <rect x="{xs-15}" y="60" width="30" height="40" rx="2" fill="#fff" stroke="{INK}" stroke-width="1.5"/>')
    s.text(xs, 77, "3 PMOS", 7.5, INK, "middle"); s.text(xs, 87, "diodes", 7.5, INK, "middle")
    s.wire(f"M{xs} 100 V172"); s.mos(xs, 192, left=False); s.gnd(xs, 212)
    s.wire(f"M{xs+22} 192 H252 V{YN-30} H{x1}"); s.text(xs - 8, 196, "S4", 9.5, INK, "end", bold=True)
    xt = 196
    s.mos(xt, 134); s.wire(f"M{xs} 134 H{xt-22}"); s.dot(xs, 134); s.gnd(xt, 154)
    s.wire(f"M{xt} 114 V{gy} H{x1-28}"); s.dot(x1 - 28, gy); s.text(xt + 8, 138, "S5", 9.5, INK, bold=True)
    s.save()


def bandgap():
    s = Sheet("ch17_bandgap_sch.svg", 720, 300, "A current-mode bandgap: an amplifier holds two branches at equal voltage, one with a "
              "single HBT and one with eight HBTs and a resistor; both carry parallel resistors, and a mirrored current makes the output voltage")
    VDD, YP, YA = 26, 66, 150
    s.wire(f"M150 {VDD} H640", w=2); s.text(646, VDD + 4, sub("V", "DD") + " = 1.2 V", 10, INK, bold=True)
    xa, xb, xo = 230, 440, 570
    for x, lab in ((xa, "P1"), (xb, "P2"), (xo, "P3")):
        s.wire(f"M{x} {VDD} V{YP-20}"); s.mos(x, YP, p=True); s.text(x + 8, YP + 4, lab, 9.5, INK, bold=True)
    gy = 44
    for x in (xa, xb, xo):
        s.wire(f"M{x-22} {YP} H{x-28} V{gy}")
    s.wire(f"M{xa-28} {gy} H{xo-28}")
    for x in (xa, xb, xo):
        s.o.append(f'  <rect x="{x-4}" y="{gy-2}" width="8" height="4" fill="#fff"/>') if x != xo else None
        if x != xo:
            s.wire(f"M{x} {VDD} V{YP-20}")
    s.dot(xb - 28, gy)
    # amplifier between the branches, output up to the gates
    s.o.append(f'  <path d="M312 138 H372 L342 94 Z" fill="#E4EEF8" stroke="{INK}" stroke-width="1.5"/>')
    s.wire(f"M342 94 V{gy}"); s.dot(342, gy)
    s.text(325, 134, "−", 12, INK, "middle", bold=True); s.text(359, 134, "+", 12, INK, "middle", bold=True)
    s.wire(f"M325 138 V{YA} H{xa} M359 138 V{YA} H{xb}"); s.dot(xa, YA); s.dot(xb, YA)
    s.wire(f"M{xa} {YP+20} V{YA}"); s.wire(f"M{xb} {YP+20} V{YA}")
    s.text(xa + 6, YA - 6, "a", 9, BLU, bold=True); s.text(xb - 12, YA - 6, "b", 9, BLU, bold=True)
    # branch a: Q1 and R2
    s.wire(f"M{xa} {YA} V226"); s.npn(xa, 248, sub("Q", "1") + " 1×")
    s.wire(f"M{xa} {YA+8} H{xa-60} V{YA+30}"); s.dot(xa, YA + 8); s.res(xa - 60, YA + 30, 270, sub("R", "2"), -1); s.gnd(xa - 60, 270)
    # branch b: R1, Q2 and R2
    s.res(xb, YA, 222, sub("R", "1"), -1); s.wire(f"M{xb} 222 V226"); s.npn(xb, 248, sub("Q", "2") + " 8×")
    s.wire(f"M{xb} {YA+8} H{xb+62} V{YA+30}"); s.dot(xb, YA + 8); s.res(xb + 62, YA + 30, 270, sub("R", "2")); s.gnd(xb + 62, 270)
    # output
    s.wire(f"M{xo} {YP+20} V{YA+30}"); s.res(xo, YA + 30, 270, sub("R", "3")); s.gnd(xo, 270)
    s.wire(f"M{xo} 120 H{xo+46}"); s.dot(xo, 120); s.o.append(f'  <circle cx="{xo+49}" cy="120" r="3" fill="#fff" stroke="{INK}" stroke-width="1.4"/>')
    s.text(xo + 58, 124, sub("V", "ref") + ' <tspan font-style="normal">= 1.0 V</tspan>', 10.5, AMB, italic=True)
    s.save()


if __name__ == "__main__":
    bias()
    bandgap()
