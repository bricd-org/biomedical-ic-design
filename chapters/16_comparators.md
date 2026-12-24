---
title: 16. Comparators
parent: "Part III · Data Converters"
nav_order: 16
permalink: /part-3/ch16/
chapter: 16
---

# <span class="chapnum">Chapter 16</span>Comparators

A SAR converter makes one comparator decision per bit; its offset, noise and energy set much of the converter's performance.
{: .chapterlead }

<div class="tbox tbox-objectives" markdown="1">
<div class="tbox-title">In this chapter you will learn</div>

- compare static preamplifier-plus-latch, dynamic StrongARM and double-tail comparators;
- predict offset from Pelgrom coefficients and calibrate it;
- measure input-referred noise with transient-noise simulation, and see what the tail transistor does to it;
- control kickback and metastability;
- estimate energy per decision.

</div>

<div class="tbox tbox-insight" markdown="1">
<div class="tbox-title">Design question</div>

Which comparator gives 12-bit decisions at the lowest energy, and how do you verify its offset and noise?

</div>

The comparator of the Open-BioAFE SAR must resolve the 244 µV LSB of [Chapter 15]({% link chapters/15_switches.md %}), twelve times per conversion, 16 000 conversions per second. Speed is no issue at that rate. What matters is that its noise stays well below an LSB and that it spends little energy doing so.

## <span class="secnum">16.1</span>Comparator architectures

**Static preamplifier plus latch.** A continuous-time preamplifier gains up the input difference, and a latch regenerates it to logic levels when clocked. The preamplifier draws current all the time, which a microwatt converter cannot afford, but it shields the input from the latch's kickback and can be auto-zeroed.

**StrongARM latch.** A single clocked stage: when the clock rises, a tail switch lets the input pair discharge two precharged nodes at rates set by the input difference, and a cross-coupled inverter pair then regenerates the difference to full logic levels. It draws no static current, only the charge of each decision, and it is the standard comparator of low-power SARs ([Figure 16.1](#fig-16-1)).

<figure id="fig-16-1">
  <img src="{{ '/assets/figs/ch16_strongarm.svg' | relative_url }}" style="width:720px" alt="Transistor schematic of the StrongARM latch: clocked tail transistor, input pair, cross-coupled NMOS and PMOS pairs, and four clocked reset transistors">
  <figcaption><span class="capnum">Figure 16.1.</span> <strong>The StrongARM latch.</strong> While CLK is low, four PMOS switches precharge the internal nodes P and Q and the outputs to \(V_\mathrm{DD}\), and the tail M0 is off. When CLK rises, M0 turns on and the input pair M1–M2 discharges P and Q at rates set by \(v_\mathrm{in+}\) and \(v_\mathrm{in-}\). Once the outputs have fallen by about a threshold, the cross-coupled pairs M3–M6 take over and regenerate the difference to full logic levels. Only the charge of the nodes is drawn per decision; an SR latch (not drawn) holds the result while the comparator resets.</figcaption>
</figure>

**Double-tail.** The integrating input stage and the regenerating latch get separate tails and clocks. The input stage can integrate longer and with a lower common mode, which improves noise and works at low supplies, at the price of a second clock phase.

For a 1.2 V, 16 kS/s, 12-bit converter, a dynamic comparator, StrongARM or double-tail, is the clear choice. The rest of the chapter sizes it.

## <span class="secnum">16.2</span>Offset and calibration

The comparator's offset is the input-pair mismatch of Pelgrom's law, plus the latch's mismatch divided by the gain of the integration phase. With the SG13G2 coefficients ([Chapter 5]({% link chapters/05_devices.md %})), a 4 µm² input pair has $$\sigma(V_\mathrm{os}) = 5.5/\sqrt4 = 2.8$$ mV (NMOS) or 1.6 mV (PMOS), eleven and six LSBs ([Figure 16.2](#fig-16-2)b). That is the input pair alone. A Monte Carlo of the whole StrongARM in SG13G2 ([Lab 7]({% link labs/lab07_comparator.md %})) gives 4.5 mV in the fast mode: the minimum-size latch transistors add their own mismatch, divided by the small gain of a short integration phase.

In a SAR this matters much less than it seems. The comparator compares every bit against the *same* threshold, so its offset shifts the whole transfer curve. It is a converter offset, not a nonlinearity, and [Chapter 14]({% link chapters/14_adcspecs.md %}) showed that offset is harmless in a biomedical channel whose DC level is removed anyway. Two cases still need care. A pipelined or two-comparator scheme compares against two thresholds, and there the offsets must match. And a large offset eats into the input range. A foreground calibration at power-up, shorting the inputs and trimming a small capacitor DAC on the comparator's internal nodes until the output toggles, brings it below an LSB.

## <span class="secnum">16.3</span>Noise

Comparator noise does not shift the curve; it blurs every decision. For an integrating comparator with a weak-inversion input pair, the noise and signal can be compared as charges. During the integration phase each input device delivers a charge $$Q_\mathrm{int}$$ with shot-noise variance $$qQ_\mathrm{int}$$ (the variance of $$Q_\mathrm{int}/q$$ independent electrons), so the difference of the two charges has a variance of $$2qQ_\mathrm{int}$$. An input difference changes that charge difference by $$g_\mathrm{m}V_\mathrm{in}T = V_\mathrm{in}Q_\mathrm{int}/(nU_T)$$. Comparing the two:

<div class="tbox tbox-keyeq" markdown="1">
<div class="tbox-title">Key equation · Input-referred noise of an integrating comparator (weak inversion)</div>

$$
\sigma_v = \sqrt2\,nU_T\sqrt{\frac{q}{Q_\mathrm{int}}} = \sqrt{\frac{kT}{C_\mathrm{L}}\cdot\frac{2n^2U_T}{\Delta V}}, \qquad Q_\mathrm{int} = C_\mathrm{L}\Delta V
$$

</div>

The second form uses the load capacitance $$C_\mathrm{L}$$ that the input pair discharges by $$\Delta V$$. The noise is a $$kT/C$$ term, scaled by $$2n^2U_T/\Delta V$$. Lower noise means more charge per decision, which means more energy.

<div class="tbox tbox-example" markdown="1">
<div class="tbox-title">Worked Example 16.1 · Noise and energy of the 12-bit comparator</div>

Aim for $$\sigma_v \le$$ LSB/4 = 61 µV. That is a little less than the quantisation noise itself, LSB/√12 = 70 µV, so it costs about 0.4 bit: an ideal 12-bit converter drops from 74.0 to 71.6 dB. With $$n = 1.22$$, the input pair must integrate $$Q_\mathrm{int} = 2q(nU_T/\sigma_v)^2 = 86$$ fC per device ([Figure 16.2](#fig-16-2)a). Discharging the integration nodes by 0.5 V, that is $$C_\mathrm{L} = 171$$ fF.

The energy per decision is about $$2C_\mathrm{L}V_\mathrm{DD}^2 = 0.49$$ pJ, or 5.9 pJ for twelve decisions, 0.09 µW at 16 kS/s. That is almost a third of the 20 pJ budget of a 10 fJ/step SAR ([Chapter 14]({% link chapters/14_adcspecs.md %})). A 10-bit comparator needs sixteen times less: 5.3 fC, 11 fF and 31 fJ per decision.

</div>

The example points to the standard trick. Only the last few decisions of a conversion need the full noise performance; the first bits decide between voltages hundreds of LSBs apart. A SAR that uses a fast, noisy comparator mode for the early bits and the low-noise mode only for the last two or three, or that repeats and averages only the final decision, saves most of the comparator's energy ([Chapter 18]({% link chapters/18_sar.md %})).


<figure id="fig-16-2">
  <img src="{{ '/assets/figs/ch16_comparator.svg' | relative_url }}" style="width:720px" alt="Input-referred noise of an integrating comparator versus integrated charge, and comparator offset versus input-device area for SG13G2 NMOS and PMOS pairs">
  <figcaption><span class="capnum">Figure 16.2.</span> <strong>Noise is bought with charge; offset is bought with area.</strong> (a) Input-referred noise of an integrating comparator with a weak-inversion input pair (n = 1.22) against the charge each input device integrates per decision; 12 bits at LSB/4 needs about 86 fC, 10 bits about 5 fC. (b) Offset standard deviation of an SG13G2 input pair against device area, with one 12-bit LSB. In a SAR the offset is a static converter offset and can be calibrated. Computed in <code>figsrc/ch16_figs.py</code>.</figcaption>
</figure>

**When the pair leaves weak inversion.** The key equation above assumes weak inversion, and a comparator does not stay there by itself. Its tail is a switch, and a wide switch lets through all the current it can. Stronger inversion costs noise, because each unit of charge then carries less transconductance. With the inversion coefficient $$IC$$ of [Chapter 5]({% link chapters/05_devices.md %}) the noise becomes

<div class="tbox tbox-keyeq" markdown="1">
<div class="tbox-title">Key equation · Comparator noise at any inversion level</div>

$$
\sigma_v = \sqrt2\,nU_T\sqrt{\frac{q}{Q_\mathrm{int}}}\cdot\sqrt{\frac{2\gamma}{G}}, \qquad G = \frac{1}{\tfrac12 + \sqrt{\tfrac14 + IC}}
$$

</div>

with $$\gamma$$ rising from 1/2 in weak to 2/3 in strong inversion. The last factor is 1 in weak inversion, 1.4 at $$IC = 1$$ and 2.6 at $$IC = 21$$. To win back a factor of 2.6 with charge takes seven times the capacitance and seven times the energy.

Verify noise with a **transient-noise** simulation: apply a small DC input, run many comparisons with noise enabled, and fit the fraction of "1" decisions against the input to a Gaussian error function. Its standard deviation is the input-referred noise. An AC noise analysis cannot do this, because the comparator is a time-varying, regenerative circuit.

<div class="tbox tbox-example" markdown="1">
<div class="tbox-title">Worked Example 16.2 · Measuring the noise of a StrongARM</div>

`labs/spice/sg13_compnoise.py` runs the StrongARM of [Lab 7]({% link labs/lab07_comparator.md %}) with 171 fF on each integration node and a noise current in each input device, at five input levels with 200 decisions each. It does so for two tail transistors ([Figure 16.3](#fig-16-3)):

| Tail | Current per side | $$IC$$ | Time to fall 0.4 V | Key equation, 0.5 V | Simulated | Energy |
|---|---|---|---|---|---|---|
| 2/0.13 µm, a wide switch | 66 µA | 21 | 1.2 ns | 159 µVrms | **145 ± 8 µVrms** | 0.56 pJ |
| 0.3/18 µm, limits the current | 0.8 µA | 0.26 | 97 ns | 70 µVrms | **69 ± 4 µVrms** | 0.59 pJ |

The wide switch makes a comparator that decides in a nanosecond, which nobody asked for, and is more than twice as noisy as Worked Example 16.1 promised. The long, narrow tail halves the noise for the same energy. It takes 97 ns, out of the 4.8 µs a bit has. For the full 61 µVrms, raise the capacitance to about 220 fF.

</div>

<figure id="fig-16-3">
  <img src="{{ '/assets/figs/ch16_noise.svg' | relative_url }}" style="width:720px" alt="Percentage of decisions for one against the input difference for two tail transistors, with fitted error functions of 145 and 69 microvolts; input-referred noise against the inversion coefficient, with both simulated points close to the key equation">
  <figcaption><span class="capnum">Figure 16.3.</span> <strong>The same capacitance and energy give half the noise when the tail limits the current.</strong> (a) Share of "1" decisions against the input for the two tails of Worked Example 16.2, 200 decisions per point, with fitted error functions; the bars are one standard error. (b) The key equation for 171 fF and 0.5 V against the inversion coefficient of the input pair, with the two simulated values. Only the input pair is noisy in this simulation. From <code>labs/spice/sg13_compnoise.py</code>, drawn by <code>figsrc/ch16_noise_figs.py</code>.</figcaption>
</figure>

## <span class="secnum">16.4</span>Kickback and metastability

**Kickback.** When the latch regenerates, its internal nodes swing by the full supply in a fraction of a nanosecond, and the input devices' gate–drain capacitance couples part of that swing back to the inputs. In a SAR the inputs are the CDAC's top plates, which are floating, so the kickback charge changes the held voltage. A 1 fF gate–drain capacitance swinging 1.2 V onto 4 pF is 0.3 mV, an LSB. Symmetric layout makes most of it common mode, a large CDAC dilutes it, and a small preamplifier or cascode isolates it.

**Metastability.** An input very close to the threshold produces a tiny initial difference, and the latch needs a long time to regenerate it. With regeneration time constant $$\tau = C/g_\mathrm{m}$$ and an integration gain $$A$$, the probability that a decision is still unresolved after a time $$t$$ is about $$(V_\mathrm{DD}/(A\,V_\mathrm{FS}))e^{-t/\tau}$$. For a low-power latch with $$\tau = 200$$ ps and $$A = 10$$, an error probability of $$10^{-9}$$ needs 3.7 ns. Each bit of the 16 kS/s SAR has about 4.8 µs, so at biosignal rates metastability is a matter of design hygiene, not of speed. An asynchronous SAR, which triggers the next bit on the comparator's ready signal, still needs a timeout so that a metastable decision cannot stall the conversion ([Chapter 18]({% link chapters/18_sar.md %})).

## <span class="secnum">16.5</span>Energy per decision

The comparator's energy is almost all charge drawn from the supply: the integration nodes precharged and discharged each decision ($$C_\mathrm{L}V_\mathrm{DD}\Delta V$$ per node), the latch's regeneration, and the clock drivers. The noise requirement fixes $$C_\mathrm{L}$$, so the energy per decision scales as $$1/\sigma_v^2$$: four times per bit of resolution, the thermal-noise rule of [Chapter 14]({% link chapters/14_adcspecs.md %}) again. At 12 bits the comparator is no longer a small part of the SAR's energy. Spend its low-noise energy only on the decisions that need it.

<div class="tbox tbox-insight" markdown="1">
<div class="tbox-title">What this means for your design</div>

Use a dynamic comparator, StrongARM or double-tail, with no static current. Size its input pair for kickback and common-mode range, not for offset, which in a SAR is a static converter offset and can be calibrated. Size its integration capacitance for noise: LSB/4 at 12 bits needs about 170 fF and about 0.5 pJ per decision, and only if the tail holds the input pair in weak inversion. A tail that is just a wide switch more than doubles the noise. Then cut the average by using the low-noise mode only for the last bits. Verify with transient-noise and Monte Carlo simulation; the AC analysis cannot see either property.

</div>

<div class="tbox tbox-specnote" markdown="1">
<div class="tbox-title">Open-BioAFE target</div>

Comparator: double-tail dynamic latch, NMOS input pair held in weak inversion by a current-limiting tail (about 1 µA per side), noise about 69 µVrms in the final-bit mode with 171 fF (220 fF for LSB/4 = 61 µVrms), offset calibrated at power-up to below 1 LSB, about 0.6 pJ per low-noise decision and about 0.1 pJ in the fast mode (0.57 and 0.08 pJ in the SG13G2 StrongARM of Lab 7). The fast mode's noise, about 0.5 mV with the same tail, is more than the lowest decisions' redundancy can absorb, so the radix-1.8 SAR uses seven low-noise and seven fast decisions, about 4.6 pJ per conversion ([Chapter 18]({% link chapters/18_sar.md %}), Lab 8).

</div>

<div class="tbox tbox-pitfall" markdown="1">
<div class="tbox-title">Common pitfall</div>

Measuring comparator noise with a single transient run. One run gives one decision per clock and needs thousands of decisions per input level to estimate a probability. Sweep five to ten input levels across ±2σ with transient noise on (in ngspice, explicit `trnoise` sources at the input devices), and fit the error function. A thousand decisions in all give σ to about 6 %; a hundred, to about 20 %. Splitting them over parallel runs is fine if the runs are independent, and that needs checking. ngspice's `setseed` does not reach the `trnoise` sources, and the first version of this chapter's simulation repeated nearly the same noise in all its runs. The fit looked just as good, and its error bars meant nothing. Correlate the runs with each other before you pool them.

</div>

<div class="tbox tbox-tryit" markdown="1">
<div class="tbox-title">Labs for this chapter</div>

[Lab 7]({% link labs/lab07_comparator.md %}) designs the StrongARM comparator in SG13G2, finds its offset with Monte Carlo, measures its energy per decision, and measures its input-referred noise with added noise sources (ngspice adds no device noise to a transient by itself). Compare your noise with [Figure 16.2](#fig-16-2)a at the charge your design integrates.

</div>

**Read with this chapter.** Razavi {% include cite.html keys="razavi" %}, Pelgrom {% include cite.html keys="pelgrom" %} (comparators), the IHP Analog Academy, whose SAR module starts from a dynamic comparator {% include cite.html keys="ihpacademy" %}.

<div class="tbox tbox-takeaways" markdown="1">
<div class="tbox-title">Key takeaways</div>

- Dynamic comparators (StrongARM, double-tail) draw only the charge of each decision; they suit a microwatt SAR.
- Comparator offset is a static converter offset in a SAR (2.8 mV for a 4 µm² NMOS pair) and can be calibrated.
- Integrating-comparator noise is $$\sqrt2\,nU_T\sqrt{q/Q_\mathrm{int}}$$: LSB/4 at 12 bits needs about 86 fC per device and about 0.5 pJ per decision.
- That holds in weak inversion only. A wide tail switch pushes the pair to $$IC = 21$$ and the simulated noise to 145 µVrms; a current-limiting tail gives 69 µVrms for the same energy.
- Kickback onto the floating CDAC must be made common mode or isolated; metastability is negligible at biosignal rates but needs a timeout in asynchronous SARs.
- Energy per decision grows four times per bit; use the low-noise mode only for the last bits.

</div>
