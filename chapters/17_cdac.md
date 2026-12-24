---
title: 17. Capacitive DACs and References
parent: "Part III · Data Converters"
nav_order: 17
permalink: /part-3/ch17/
chapter: 17
---

# <span class="chapnum">Chapter 17</span>Capacitive DACs and References

The capacitive DAC is the SAR's sampling capacitor, its subtractor and its reference all at once; its matching sets the linearity and its switching sets much of the energy.
{: .chapterlead }

<div class="tbox tbox-objectives" markdown="1">
<div class="tbox-title">In this chapter you will learn</div>

- compare binary-weighted, split (bridge) and C-2C capacitor arrays;
- compute the switching energy of the conventional, monotonic, $$V_\mathrm{cm}$$-based and merged-capacitor schemes;
- size the unit capacitor from matching and from $$kT/C$$;
- choose between MOM and MIM capacitors in SG13G2 and lay them out in common centroid;
- design reference buffering and decoupling;
- make a 1 V bandgap reference from a 1.2 V supply with SG13G2's HBTs.

</div>

<div class="tbox tbox-insight" markdown="1">
<div class="tbox-title">Design question</div>

How small can the unit capacitor be for 12-bit linearity, and which switching scheme minimises the DAC energy?

</div>

In a charge-redistribution SAR the input is sampled onto an array of binary-weighted capacitors. During conversion the array's bottom plates are switched between the references one bit at a time, and the comparator watches the floating top plate ([Chapter 18]({% link chapters/18_sar.md %})). [Chapter 15]({% link chapters/15_switches.md %}) asked for about 4 pF per side; [Chapter 14]({% link chapters/14_adcspecs.md %}) showed that 1 % unit mismatch costs 4.5 dB of SNDR at 12 bits. This chapter reconciles the two and chooses the switching scheme.

## <span class="secnum">17.1</span>Capacitor array topologies

**Binary-weighted.** Bit $$k$$ is $$2^k$$ unit capacitors, plus one dummy, $$2^N$$ units in all. It is the most linear arrangement for a given unit, because every weight is built from identical units, but the total grows as $$2^N$$.

**Split (bridge).** A small bridge capacitor attenuates an LSB sub-array, so a 12-bit array can be built as two 6-bit arrays of 64 units each. The total shrinks by a factor of 30, but the bridge capacitor's value and the top plate's parasitic capacitance must be accurate, and every unit of the MSB sub-array now carries 64 LSB of weight, so its mismatch matters 64 times more. Split arrays usually need calibration.

**C-2C.** A ladder of unit and double-unit capacitors, the capacitive analogue of an R-2R ladder. Its total grows only linearly with $$N$$, but parasitics at every node spoil its linearity beyond 8–10 bits.

<figure id="fig-17-1">
  <img src="{{ '/assets/figs/ch17_arrays.svg' | relative_url }}" style="width:720px" alt="A binary-weighted capacitor array and a split array with a bridge capacitor, each capacitor's bottom plate switching between three references">
  <figcaption><span class="capnum">Figure 17.1.</span> <strong>Two ways to build the capacitive DAC.</strong> (a) Binary-weighted: the input is sampled on the common top plate, which also drives the comparator; each bottom plate switches between \(V_\mathrm{ref+}\) (+), \(V_\mathrm{cm}\) (c) and \(V_\mathrm{ref-}\) (−), and a dummy unit completes the \(2^N\) units. (b) Split: a bridge capacitor \(C_\mathrm{b}\) attenuates the LSB sub-array, so each half needs only \(2^{N/2}\) units; for exact weights \(C_\mathrm{b}\) must equal the LSB sub-array's total divided by \(2^{N/2} - 1\) (4C/3 here), including the top-plate parasitics. The Open-BioAFE SAR uses a binary-style array with radix-1.8 weights and \(V_\mathrm{cm}\)-based switching.</figcaption>
</figure>

For 12 bits the binary array is the honest choice, provided its unit can be small. Section 17.3 shows how small. [Figure 17.1](#fig-17-1) draws the binary and split arrays.

## <span class="secnum">17.2</span>Switching schemes and energy

Every conversion charges and discharges parts of the array from the references, and that charge, times the reference voltage, is the DAC's energy. `figsrc/ch17_figs.py` computes it by charge conservation on the floating top plate, for every output code, in units of $$C_uV_\mathrm{ref}^2$$ ([Figure 17.2](#fig-17-2)a):

- **Conventional**: each bit is first tried by switching its capacitor to $$V_\mathrm{ref}$$; if the trial was too high, it is switched back, wasting the charge. Average **1193** at 10 bits, 4777 at 12 bits.
- **Monotonic**: the input is sampled on the top plates and every step only lowers one side, so no charge is ever thrown away, and the array needs one bit fewer. Average **256** at 10 bits, which matches the 255.5 usually quoted for this scheme, and 1024 at 12 bits. Its drawback is that the common-mode voltage at the comparator falls during the conversion.
- **$$V_\mathrm{cm}$$-based** (and the closely related merged-capacitor switching): all bottom plates start at mid-reference and move up or down by half a reference, which halves the voltage steps. Average **213** at 10 bits, 853 at 12 bits, with a constant common mode, at the price of a third reference level.

The exact averages depend on conventions, such as whether the sampling phase is counted and how large the array is, so published values differ by tens of percent. The ranking does not.

<div class="tbox tbox-example" markdown="1">
<div class="tbox-title">Worked Example 17.1 · DAC energy of the 12-bit SAR</div>

With 4 pF per side and 4096 units, $$C_u = 0.98$$ fF. With $$V_\mathrm{ref} = 1$$ V and the $$V_\mathrm{cm}$$-based scheme, each conversion costs $$853 \times 0.98\ \text{fF} \times 1\ \text{V}^2 = 0.84$$ pJ, 13 nW at 16 kS/s. The conventional scheme would cost 4.7 pJ.

Compare with the comparator's 4.6 pJ per conversion ([Chapter 16]({% link chapters/16_comparators.md %})): with an efficient switching scheme, the DAC is no longer the largest consumer.

</div>

## <span class="secnum">17.3</span>Unit-capacitor sizing

Two requirements set the unit capacitor, and they pull in opposite directions.

**Noise** ($$kT/C$$, [Chapter 15]({% link chapters/15_switches.md %})) sets the total: at least 1.7 pF per side, about 4 pF for leakage margin.

**Matching** sets the unit. In the binary array the mid-scale step compares the MSB against all the other bits, so its DNL scatters by about $$\sigma_u\sqrt{2^N}$$ LSB ([Chapter 14]({% link chapters/14_adcspecs.md %})):

<div class="tbox tbox-keyeq" markdown="1">
<div class="tbox-title">Key equation · Unit capacitor from matching</div>

$$
\sigma_\mathrm{DNL,mid} \approx \sigma_u\sqrt{2^N}, \qquad \sigma_u = \frac{A_C}{\sqrt{A_\mathrm{unit}}} \quad\Rightarrow\quad A_\mathrm{unit} \ge \left(\frac{A_C\sqrt{2^N}}{\sigma_\mathrm{DNL,max}}\right)^2
$$

</div>

<div class="tbox tbox-example" markdown="1">
<div class="tbox-title">Worked Example 17.2 · What 12-bit matching costs in SG13G2</div>

SG13G2 MIM capacitors have $$A_C = 1$$ %·µm and 1.5 fF/µm² ([Chapter 5]({% link chapters/05_devices.md %})). For a mid-scale DNL within ±0.5 LSB at three standard deviations, $$\sigma_u \le 0.26$$ %, which needs 14.8 µm² per unit: **22 fF**, and **91 pF** per side for the whole array ([Figure 17.2](#fig-17-2)b). That is 23 times the noise requirement, and 23 times the switching energy.

The 4 pF array has 0.98 fF units. With MIM matching they would have $$\sigma_u = 1.24$$ % and a mid-scale DNL of 0.79 LSB at one standard deviation, so the array will have missing codes unless something corrects it. And 0.65 µm² is only half the smallest MIM capacitor the PDK draws (Section 17.4).

</div>

The resolution is to keep the small array and correct its errors digitally: redundant, non-binary weights that tolerate a wrong decision, and a foreground calibration that measures each weight once and stores it ([Chapter 18]({% link chapters/18_sar.md %})). Matching then has to be good enough only for the redundancy to absorb, which is a factor of several looser.

<figure id="fig-17-2">
  <img src="{{ '/assets/figs/ch17_cdac.svg' | relative_url }}" style="width:720px" alt="Switching energy versus output code for conventional, monotonic and Vcm-based CDAC switching, and mid-scale DNL versus unit capacitor size with the total array capacitance">
  <figcaption><span class="capnum">Figure 17.2.</span> <strong>Smart switching cuts the energy fivefold; matching asks for 23 times the capacitance noise needs.</strong> (a) Energy drawn from the reference per conversion of a differential 10-bit array against the output code, for three switching schemes (charge-conservation model). (b) Mid-scale DNL standard deviation of a 12-bit binary array against the unit capacitor in SG13G2 MIM (top axis: total capacitance per side), with the kT/C and leakage sizes of Chapter 15 and the 0.5 LSB (3σ) criterion. Computed in <code>figsrc/ch17_figs.py</code>.</figcaption>
</figure>

## <span class="secnum">17.4</span>Capacitors in SG13G2

SG13G2 offers two kinds of capacitor. **MIM** capacitors are a dielectric layer between two dedicated metal plates near the top of the stack: 1.5 fF/µm², 1 %·µm matching, low parasitic capacitance to the substrate, but a minimum size: the PDK's `cmim` cell is at least 1.14 × 1.14 µm², about 1.95 fF ([Lab 14]({% link labs/lab14_layout.md %})). A 1 fF unit is therefore below what can be drawn as MIM: it must be a MOM capacitor, or the array must use 1.95 fF units and 8 pF per side, which doubles the switching energy and reduces each unit's mismatch by √2, from 1.24 % to 0.88 %. **MOM** capacitors are interdigitated fingers in the ordinary metal layers (the `cap_cmom` models): they can be made far smaller, down to a fraction of a femtofarad, at lower density and with matching that must be taken from the PDK's statistical models and from layout care.

Whichever is used, the layout decides the matching as much as the device does:

- **Common centroid**: place the units of each bit symmetrically around the array's centre, so that linear gradients in oxide thickness or temperature cancel;
- **Dummy units** around the array's edge, so that every active unit sees the same neighbours;
- **Shielded routing**: the top-plate node is the comparator input, so keep its wiring short, shielded by a grounded layer below, and keep the parasitic capacitance to the bottom-plate lines equal for every bit.

The IHP Analog Academy SAR module {% include cite.html keys="ihpacademy" %} and the JKU SAR design {% include cite.html keys="jkusar" %} show complete open layouts to learn from.

## <span class="secnum">17.5</span>References

The references deliver the DAC's switching charge. A charge that arrives late, or a reference that droops while it is delivered, is a conversion error.

At the MSB decision the array draws up to about $$C_\mathrm{DAC}V_\mathrm{ref}/2 = 2$$ pC from the reference. Delivered from an on-chip decoupling capacitor of 100 pF, that is a 20 mV droop, which the reference buffer must restore to within half an LSB, 122 µV, before the decision. Each bit of the 16 kS/s converter has about 4.8 µs, so the buffer must settle by a factor of 160 ($$\ln 160 = 5.1$$ time constants) in that time: $$\tau \le 0.94$$ µs. On 100 pF that needs a transconductance of about 106 µS, roughly 4 µA in weak inversion. Running continuously, that is 4.8 µW, or 300 pJ per conversion at 16 kS/s, fifteen times the converter's whole energy budget.

The way out is to move the charge reservoir off chip. With a 1 µF capacitor on a reference pin, the MSB's 2 pC causes a droop of only 2 µV, far below an LSB, and the on-chip buffer has to supply only the *average* reference current: 0.84 pJ per conversion at 1 V and 16 kS/s is 13 nA. A bandgap and a slow, low-power buffer suffice. The price is one pin and one external capacitor, which a wearable system can afford. Where no pin is available, a reference whose droop is the same for every conversion, so that it calibrates out, or a duty-cycled buffer that runs only during conversions, are the alternatives.

## <span class="secnum">17.6</span>Making the reference: a bandgap at 1.2 V

The buffer needs a voltage to buffer, and it must not follow the battery, the temperature or the process. A **bandgap reference** adds two voltages that move in opposite directions. The base-emitter voltage of a bipolar transistor falls by about 1.5 mV per kelvin. The *difference* between two of them, one running at $$N$$ times the current density of the other, is $$\Delta V_{BE} = U_T\ln N$$ and rises with absolute temperature. The right weighting cancels the two slopes. SG13G2 is a BiCMOS process, so it offers a true bipolar transistor, the `npn13G2` HBT, instead of the parasitic one a plain CMOS process has to use.

The textbook circuit stacks the two voltages and arrives near 1.2 V, which leaves no room under a 1.2 V supply. The **current-mode** version {% include cite.html keys="banba1999" %} adds two *currents* and turns the sum into any voltage you like ([Figure 17.3](#fig-17-3)). The amplifier holds nodes a and b at the same voltage, $$V_{BE1}$$. The current in $$R_1$$ is then $$\Delta V_{BE}/R_1$$, the current in each $$R_2$$ is $$V_{BE1}/R_2$$, and P3 mirrors their sum into $$R_3$$:

<div class="tbox tbox-keyeq" markdown="1">
<div class="tbox-title">Key equation · Current-mode bandgap</div>

$$
V_\mathrm{ref} = \frac{R_3}{R_2}\left(V_{BE1} + \frac{R_2}{R_1}\,U_T\ln N\right)
$$

</div>

<figure id="fig-17-3">
  <img src="{{ '/assets/figs/ch17_bandgap_sch.svg' | relative_url }}" style="width:720px" alt="Schematic of a current-mode bandgap: three PMOS current sources, an amplifier comparing nodes a and b, node a with one HBT and a resistor R2 to ground, node b with R1 in series with eight HBTs and a second R2, and the output current flowing into R3">
  <figcaption><span class="capnum">Figure 17.3.</span> <strong>Adding currents instead of voltages fits a 1 V reference under a 1.2 V supply.</strong> The amplifier drives P1 and P2 until nodes a and b are equal. Each branch then carries a falling current through \(R_2\) and a rising one through its HBT. P3 copies the sum into \(R_3\). The start-up circuit is the one of <a href="{% link chapters/05_devices.md %}#fig-5-4">Figure 5.4</a>, sensing \(V_\mathrm{ref}\).</figcaption>
</figure>

Only resistor *ratios* appear, so the ±15 % process spread of the high-value `rhigh` resistor, and its temperature coefficient, cancel.

<div class="tbox tbox-example" markdown="1">
<div class="tbox-title">Worked Example 17.3 · A 1.1 µA bandgap in SG13G2</div>

At about 130 nA the HBT's $$V_{BE}$$ is 610 mV at 27 °C and falls by 1.46 mV/K; with $$N = 8$$, $$\Delta V_{BE}$$ is 55 mV and rises by 0.19 mV/K. Cancelling the slopes takes $$R_2/R_1 \approx 7.5$$. The weighted sum is $$610 + 7.44 \times 55 = 1020$$ mV, and $$R_3/R_2 = 0.98$$ brings it to 1.0 V. With $$R_1 = 430$$ kΩ, $$R_2 = 3.2$$ MΩ and $$R_3 = 3.1$$ MΩ the circuit draws **1.1 µA** in all.

Note the sum: 1.02 V, not the 1.2 V of the textbook. $$V_{BE}$$ extrapolates to 1.05 V at absolute zero, because the germanium in the HBT's base narrows its bandgap. A design copied from a silicon process with its old resistor ratio would drift.

The simulation (`labs/spice/sg13_support.py`, [Figure 17.4](#fig-17-4)) gives **0.999 V**, moving by 0.8 mV from 0 to 45 °C and by 1.4 mV (16 ppm/K) up to 85 °C, and by no more than 1.3 mV between the slow and fast corners. Mismatch is the larger error: σ = **8.5 mV**, almost all from the amplifier's offset, which reaches the output multiplied by about $$R_3/R_1$$: 1 mV in, 8.5 mV out.

</div>

<figure id="fig-17-4">
  <img src="{{ '/assets/figs/ch17_bandgap.svg' | relative_url }}" style="width:720px" alt="The falling base-emitter part and the rising delta base-emitter part of the bandgap voltage add up to a flat line at 1.0 V against temperature; histogram of the reference voltage over 100 mismatch samples, 980 to 1021 mV">
  <figcaption><span class="capnum">Figure 17.4.</span> <strong>The temperature slopes cancel; the amplifier's offset does not.</strong> (a) The two parts of the reference voltage and their sum against temperature, typical corner. (b) The reference voltage of 100 mismatch samples at 27 °C. Simulated with <code>labs/spice/sg13_support.py</code>, drawn by <code>figsrc/support_figs.py</code>.</figcaption>
</figure>

Three details decide whether such a circuit works on silicon:

- **Leakage in the start-up device.** The first version used a thin-oxide transistor to pull the PMOS gates low at power-up. Switched off, it still leaked a few nanoamperes at 85 °C, which the 50 nA output stage of the amplifier had to absorb as an extra offset: the reference bent upwards above 50 °C and drifted 14 mV by 85 °C. A thick-oxide transistor in the same place cut that tenfold. At nanoampere bias, every transistor that is "off" belongs in the error budget.
- **Supply rejection.** At 50 Hz only 32 dB of a supply ripple is removed, so the bandgap belongs behind a regulator ([Chapter 27]({% link chapters/27_soc.md %})).
- **Noise.** The microampere budget makes the amplifier noisy: 216 µVrms from 0.5 Hz to 1 kHz. Reference noise multiplies the signal, so it matters only near full scale, where it sits 73 dB down, about as much as a 12-bit converter's own quantisation noise. The reservoir capacitor removes it: 3.1 MΩ and 1 µF form a low-pass filter at 0.05 Hz.

That last filter is also why the buffer is needed. Drawn straight from $$R_3$$, the array's 13 nA would lower the reference by 40 mV, and the capacitor would take 15 seconds to charge. The buffer drives the pin, charges it quickly at power-up, and can then be slow. Trim the reference once per chip, at one temperature, to remove the offset error; for heart rate, band powers or spike times the untrimmed 1 % is good enough.

<div class="tbox tbox-insight" markdown="1">
<div class="tbox-title">What this means for your design</div>

Use a binary array of about 1 fF units, 4 pF per side, sized by noise and leakage, and let redundancy and calibration (Chapter 18) handle the mismatch, which at that size is 0.8 LSB at mid-scale. Switch it with the $$V_\mathrm{cm}$$-based or monotonic scheme: 0.8–1 pJ per conversion instead of 4.7. Lay it out in common centroid with dummies and a shielded top plate. Budget the reference: a fast on-chip buffer would cost fifteen times the converter's energy, so give the reference an off-chip 1 µF capacitor and let a 13 nA buffer supply the average current. Take its voltage from a current-mode bandgap, budget for its amplifier's offset, and check every off transistor for leakage.

</div>

<div class="tbox tbox-specnote" markdown="1">
<div class="tbox-title">Open-BioAFE target</div>

12-bit CDAC with the radix-1.8 weights of [Chapter 18]({% link chapters/18_sar.md %}), about 1 fF MOM units (the smallest MIM cell, 1.95 fF, would double the array to 8 pF per side), 4 pF per side, $$V_\mathrm{cm}$$-based switching (0.84 pJ per conversion), common-centroid layout with dummies, redundancy and foreground calibration in the SAR logic. Reference: 1.0 V current-mode bandgap (1.1 µA, 16 ppm/K, σ = 8.5 mV before trimming) and low-power buffer (average current about 13 nA) with an off-chip 1 µF decoupling capacitor on the reference pin.

</div>

<div class="tbox tbox-pitfall" markdown="1">
<div class="tbox-title">Common pitfall</div>

Forgetting the top plate's parasitic capacitance. It does not add to the weights but to the total, so it attenuates the DAC's full-scale step at the comparator, and any part of it that depends on the code (for example from routing over bottom-plate lines) adds nonlinearity. Extract the layout ([Chapter 30]({% link chapters/30_flow.md %})) and simulate the extracted array before trusting a schematic's DNL.

</div>

<div class="tbox tbox-tryit" markdown="1">
<div class="tbox-title">Try it in Python</div>

Add the merged-capacitor scheme to `energy()` in `figsrc/ch17_figs.py`, and add a top-plate parasitic of 20 % of the array to see how the full-scale step shrinks. Then combine `biosig.cdac_weights()` with a unit of 0.98 fF at the MIM matching of 1 %·µm ($$\sigma_u = 1.24$$ %) and count the missing codes.

</div>

**Read with this chapter.** Pelgrom {% include cite.html keys="pelgrom" %} (capacitor matching and DACs), the IHP Analog Academy {% include cite.html keys="ihpacademy" %}, the JKU 12-bit SAR {% include cite.html keys="jkusar" %}.

<div class="tbox tbox-takeaways" markdown="1">
<div class="tbox-title">Key takeaways</div>

- Binary arrays are the most linear per unit; split and C-2C arrays save capacitance but need calibration or lose linearity.
- Monotonic and $$V_\mathrm{cm}$$-based switching cut the DAC energy about fivefold against conventional switching (213–256 against 1193 $$C_uV_\mathrm{ref}^2$$ at 10 bits).
- 12-bit matching in SG13G2 MIM needs 22 fF units and 91 pF per side; noise needs only 1.7–4 pF, so a small array with redundancy and calibration wins.
- Common-centroid layout, dummies and a shielded top plate are part of the matching.
- A fast on-chip reference buffer would cost about 300 pJ per conversion; an off-chip 1 µF capacitor keeps the droop at 2 µV and the buffer at 13 nA.
- A current-mode bandgap with SG13G2 HBTs makes 1.0 V from 1.2 V at 1.1 µA with 16 ppm/K; the amplifier's offset, multiplied by about eight, is its main error.

</div>
