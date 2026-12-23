---
title: 9. Chopper Stabilisation and Offset Cancellation
parent: "Part II · The Analog Front-End"
nav_order: 9
permalink: /part-2/ch09/
chapter: 9
---

# <span class="chapnum">Chapter 9</span>Chopper Stabilisation and Offset Cancellation

Chopping moves the signal above the flicker-noise corner, amplifies it there and brings it back, leaving the offset and $$1/f$$ noise behind.
{: .chapterlead }

<div class="tbox tbox-objectives" markdown="1">
<div class="tbox-title">In this chapter you will learn</div>

- explain chopping as modulation and demodulation in the frequency domain;
- predict the residual offset and the output ripple of a chopper amplifier;
- design a ripple-reduction loop;
- compare chopping, auto-zeroing and correlated double sampling;
- quantify the input-impedance cost of an input chopper.

</div>

<div class="tbox tbox-insight" markdown="1">
<div class="tbox-title">Design question</div>

How much offset, ripple and input-impedance loss does chopping leave behind, and how do you suppress each?

</div>

Chapters [5]({% link chapters/05_devices.md %}), [7]({% link chapters/07_ia.md %}) and [8]({% link chapters/08_lna.md %}) kept arriving at the same conclusion. Flicker noise in the EEG band forces input devices of thousands of square micrometres, the input pair's offset of 0.1–0.4 mV is a hundred times the noise target, and the capacitively coupled IA's own CMRR stops at about 78 dB. Chopping fixes all three. This chapter shows how, and what it costs.

## <span class="secnum">9.1</span>The modulation view of chopping

A **chopper** is four switches that either pass a differential signal straight through or cross it over, swapping the two wires. Driven by a clock at $$f_\mathrm{ch}$$, it multiplies the signal by a square wave $$m(t) = \pm1$$. Put one chopper at the amplifier's input and an identical one at its output, and the signal is multiplied twice, $$m^2 = 1$$: it passes through unchanged, apart from the amplifier's gain. The amplifier's own offset and flicker noise enter *after* the input chopper, so they are multiplied only once.

In the frequency domain, multiplying by a square wave copies a spectrum to the odd harmonics of $$f_\mathrm{ch}$$, with weights $$4/(\pi k)$$ for harmonic $$k$$. The input chopper moves the biosignal from baseband up around $$f_\mathrm{ch}$$, where the amplifier is quiet. The output chopper moves it back down. At the same time it moves the amplifier's offset and $$1/f$$ noise up to $$f_\mathrm{ch}$$, where a low-pass filter removes them ([Figure 9.1](#fig-9-1)).

<figure id="fig-9-1">
  <img src="{{ '/assets/figs/ch09_chopper_arch.svg' | relative_url }}" style="width:720px" alt="Chopper amplifier block diagram with input chopper, amplifier, output chopper and low-pass filter, and sketches of the spectrum at each of five nodes">
  <figcaption><span class="capnum">Figure 9.1.</span> <strong>Chopping in the frequency domain.</strong> The input chopper moves the biosignal ① up to the chopping frequency ②, marked by the tick on each axis. The amplifier adds its offset and \(1/f\) noise at baseband ③. The output chopper swaps the two: the signal returns to baseband and the offset and \(1/f\) noise move up to \(f_\mathrm{ch}\) ④. A low-pass filter (dashed response) removes most of them, leaving a small ripple ⑤ that Sections 9.2 and 9.3 deal with.</figcaption>
</figure>

<div class="tbox tbox-keyeq" markdown="1">
<div class="tbox-title">Key equation · What chopping leaves at baseband</div>

$$
S_\mathrm{out}(f) = \sum_{k\ \mathrm{odd}} \frac{4}{\pi^2 k^2}\Bigl[S_\mathrm{amp}(kf_\mathrm{ch} - f) + S_\mathrm{amp}(kf_\mathrm{ch} + f)\Bigr] \;\approx\; S_\mathrm{white}\Bigl(1 + \frac{f_\mathrm{c}}{f_\mathrm{ch}}\cdot 0.85\Bigr)
$$

</div>

The baseband noise of a chopped amplifier is its white noise plus whatever flicker noise remains near $$f_\mathrm{ch}$$ and its harmonics. If $$f_\mathrm{ch}$$ is well above the flicker corner $$f_\mathrm{c}$$, the remainder is small. The factor $$0.85 = (8/\pi^2)\sum_{k\ \mathrm{odd}} k^{-3}$$ comes from summing the harmonics of the $$1/f$$ part.

<div class="tbox tbox-example" markdown="1">
<div class="tbox-title">Worked Example 9.1 · Chopping the SG13G2 input pair</div>

The 1000 µm² NMOS pair at 1 µA per device has a flicker corner of $$1.58\times10^{-13}/(18.5\ \text{nV})^2 = 460$$ Hz. Unchopped, its noise over 0.5–100 Hz is 1.32 µVrms, nearly all flicker (the 1.29 µVrms of [Chapter 5]({% link chapters/05_devices.md %}) plus the thermal floor). Chopped at 4 kHz, the baseband spectrum is flat at the thermal floor ([Figure 9.2](#fig-9-2)a) and the noise falls to **0.273 µVrms**, 5 % above the 0.26 µVrms thermal floor of the pair.

A 100 µm² pair has a corner of 4.6 kHz. Chopped at the same 4 kHz it gives 0.367 µVrms, 40 % above the floor; it needs about 10 kHz to come within 20 % ([Figure 9.3](#fig-9-3)b).

</div>

<figure id="fig-9-2">
  <img src="{{ '/assets/figs/ch09_chop.svg' | relative_url }}" style="width:720px" alt="Noise spectrum of an input pair unchopped and chopped at 4 kHz, and the output of a chopper amplifier before and after low-pass filtering">
  <figcaption><span class="capnum">Figure 9.2.</span> <strong>Chopping trades flicker noise in the band for ripple at the chopping frequency.</strong> (a) Input-referred noise of the SG13G2 NMOS pair (1000 µm² and 1 µA per device): unchopped, flicker noise dominates the EEG band (shaded); chopped at 4 kHz, the band is at the thermal floor and the flicker noise sits at f<sub>ch</sub> and its harmonics. (b) A 50 µV, 10 Hz input through a chopper amplifier whose gain is 100 for the signal and for its own offset, with 0.55 mV of offset in the input pair: after the output chopper the offset is a ±55 mV square wave at 4 kHz (grey band); a second-order low-pass filter at 200 Hz reduces it to about 0.14 mV and leaves the 5 mV signal (blue) on the ideal output (dashed). Computed in <code>figsrc/ch09_figs.py</code>.</figcaption>
</figure>

## <span class="secnum">9.2</span>Residual offset and ripple

Chopping does not make the offset vanish. It moves it, and it adds a small offset of its own.

**Ripple.** The amplifier's offset, multiplied by the output chopper, becomes a square wave at $$f_\mathrm{ch}$$ whose amplitude is the offset times the gain the offset sees, which is the amplifier's gain at DC. For a 100 µm² pair, $$\sigma(V_\mathrm{os}) = 5.5/\sqrt{100} = 0.55$$ mV ([Chapter 5]({% link chapters/05_devices.md %})), and at a DC gain of 100 the ripple is ±55 mV ([Figure 9.2](#fig-9-2)b). That is almost twice the largest EEG at the output (300 µV, or 30 mV after the gain), and it takes swing away from the signal. A second-order low-pass filter at 200 Hz attenuates it by $$(4000/200)^2 = 400$$, to about 0.14 mV. Inside the amplifier, however, the ripple is still there, and its slewing and the following stage's linear range must cope with it.

The gain at DC is a design choice. In the capacitively coupled amplifier of [Chapter 10]({% link chapters/10_dsl.md %}), the capacitors set the gain of 100 for the chopped signal at 4 kHz, but at DC only the 10 GΩ resistors across $$C_\mathrm{fb}$$ close the loop, and they give the offset a gain of about one. The ripple is then about as large as the offset itself: [Lab 5]({% link labs/lab05_chopper.md %}) measures 1.2 mV at 4 kHz for 1 mV of offset, the $$4/\pi$$ of a square wave's fundamental. The ±55 mV is what to expect from an amplifier that passes DC with its full gain.

**Residual offset.** The input chopper's switches inject charge on every transition. If the two halves inject slightly different charges $$\Delta q$$, the mismatch flows through the source impedance $$R_\mathrm{s}$$ twice per period, and the average current $$2f_\mathrm{ch}\Delta q$$ produces a DC error:

$$V_\mathrm{os,res} \approx 2 f_\mathrm{ch}\,\Delta q\,R_\mathrm{s}.$$

With $$\Delta q = 1$$ fC and $$f_\mathrm{ch} = 4$$ kHz, that is 0.4 µV for a 50 kΩ wet electrode but 8 µV for a 1 MΩ dry one. The residual offset grows with $$f_\mathrm{ch}$$, so the chopping frequency should sit just above the flicker corner rather than as high as possible. Small, matched switches with dummy devices keep $$\Delta q$$ low.

**Clock errors.** A chopper clock whose duty cycle is not exactly 50 %, or whose two phases overlap or leave a gap, demodulates the signal imperfectly: the effective gain drops and a residue of the ripple appears at baseband. Non-overlapping clocks with a short, well-defined gap and a symmetric layout keep this small. Synchronising the chopper clock with the converter's sampling clock keeps the ripple and its harmonics from aliasing into the band ([Chapter 13]({% link chapters/13_sampling.md %})).

**When not to chop.** Chopping pays when the signal lies below the flicker corner. In spike mode it does not: the band, 0.3–7 kHz, contains the 4 kHz chopping frequency itself. The LNA, with a bandwidth of about 18 kHz at 2 µA, needs several microseconds to settle after each chopper edge. That costs 14 % of the gain and leaves an image of the signal mirrored about 8 kHz, twice the chopping frequency: a 5 kHz component also appears at 3 kHz, at 14 % of its size, and no filter can remove it. The ripple, 1.4 µVrms referred to the input, falls in the band too. A 32 kHz chopper clears the band, but the same LNA then keeps only a fifth of its gain and the input impedance drops to 0.8 MΩ. Open-BioAFE therefore holds all its choppers still in spike mode. Without them the 1000 µm² input pair has 2.3 µVrms of noise over the band, only about 10 % above its thermal floor. The input capacitors then block the electrode offset by themselves, and the 10 GΩ feedback resistors of [Chapter 10]({% link chapters/10_dsl.md %}) set a high-pass corner of 80 Hz, below the spike band, and add 0.8 µVrms. These numbers come from a behavioural model, `spike_mode()` in `figsrc/ch09_figs.py`.

The demo below puts the two sections together. It starts at Open-BioAFE's choice, 1000 µm² input devices (corner 460 Hz, 18.5 nV/√Hz per device, 0.17 mV of offset) chopped at 4 kHz; switch the chopper off, slide f<sub>ch</sub> below the corner, or move to dry electrodes and watch the residual offset.

{::nomarkdown}
{% include demos/chop.html %}
{:/}

## <span class="secnum">9.3</span>Ripple-reduction loops

Filtering the ripple after the amplifier works, but it leaves the ripple inside it. A **ripple-reduction loop** removes the offset at its source. It senses the ripple after the output chopper, where the offset has become a square wave at $$f_\mathrm{ch}$$ and the signal is back at baseband. A third chopper demodulates the ripple to DC and moves the signal up to $$f_\mathrm{ch}$$, an integrator accumulates the DC part, and the result is fed back as a correction current into the amplifier's first stage until the ripple disappears. The integrator's gain is high only near DC, so the loop nulls the static offset and hardly touches the signal. The reference design of Yazicioglu et al. {% include cite.html keys="yazicioglu2007" %}, a 60 µW ExG front-end with 60 nV/√Hz of input noise, took another route: an AC-coupled chopped amplifier, which blocks the electrode offset, followed by a filter that removes the chopping spikes.

An amplifier that passes DC with a gain of 100 needs such a loop if its input devices are small: 100 µm² means 0.55 mV of offset and ±55 mV of internal ripple. Larger input devices reduce the problem (1000 µm², 0.17 mV and ±17 mV) and allow a lower chopping frequency. Open-BioAFE uses the larger devices, and its feedback resistors keep the offset's gain near one, so the ripple is a fraction of a millivolt and the loop is a safeguard rather than a necessity.

## <span class="secnum">9.4</span>Auto-zero and correlated double sampling

**Auto-zeroing** is the other classic way to remove offset and flicker noise. In one phase the amplifier's inputs are shorted and its offset is sampled onto a capacitor; in the next phase the stored value is subtracted from the signal. **Correlated double sampling** does the same thing with two samples of the output per period. Both cancel offset and the slow part of the flicker noise well.

Their weakness is noise folding. Sampling the amplifier's white noise, whose bandwidth $$f_\mathrm{n}$$ is far above the sampling rate $$f_\mathrm{s}$$, aliases all of it into the baseband, raising the white noise power by roughly $$2f_\mathrm{n}/f_\mathrm{s}$$. For an amplifier with $$f_\mathrm{n} = 24$$ kHz auto-zeroed at 4 kHz, that is a factor of about 12 in power, 3.5 in amplitude. Chopping is a continuous-time multiplication, folds nothing, and keeps the white noise at its floor. That is why biopotential front-ends chop, while auto-zeroing remains useful in sampled circuits such as the comparators of [Chapter 16]({% link chapters/16_comparators.md %}).

## <span class="secnum">9.5</span>Chopper spikes and input impedance

The input chopper has one serious cost. In a capacitively coupled IA it sits in front of the input capacitors, and on every transition it reverses the voltage across them. The electrode must supply the charge for that reversal twice per period, which looks like a resistor:

<div class="tbox tbox-keyeq" markdown="1">
<div class="tbox-title">Key equation · Input impedance of a chopped capacitively coupled IA</div>

$$
Z_\mathrm{in,diff} \approx \frac{1}{2 f_\mathrm{ch} C_\mathrm{in}}
$$

</div>

<div class="tbox tbox-example" markdown="1">
<div class="tbox-title">Worked Example 9.2 · The impedance a 4 kHz chopper leaves</div>

With $$C_\mathrm{in} = 20$$ pF, the differential input impedance is 25 MΩ at 1 kHz, **6.25 MΩ at 4 kHz** and 2.5 MΩ at 10 kHz ([Figure 9.3](#fig-9-3)a). At 10 kHz the amplifier just meets the 2.5 MΩ the ECG standards require ([Chapter 3]({% link chapters/03_electrodes.md %})). At 4 kHz it has a margin of 2.5 over the standard, but it is sixteen times below the 100 MΩ that dry electrodes need. A 1 MΩ dry electrode in front of 6.25 MΩ loses 14 % of the signal and converts common mode into differential mode through any imbalance.

</div>

Every choice of chopping frequency is therefore a three-way trade. Higher $$f_\mathrm{ch}$$ removes more flicker noise; lower $$f_\mathrm{ch}$$ keeps the input impedance and the residual offset in check. The amplifier's bandwidth must exceed $$f_\mathrm{ch}$$ by a comfortable factor, which costs current. [Chapter 10]({% link chapters/10_dsl.md %}) restores the impedance with a positive-feedback boosting loop.

<figure id="fig-9-3">
  <img src="{{ '/assets/figs/ch09_tradeoff.svg' | relative_url }}" style="width:720px" alt="Input impedance of a chopped capacitively coupled IA versus chopping frequency, and in-band noise versus chopping frequency for two input device sizes">
  <figcaption><span class="capnum">Figure 9.3.</span> <strong>The chopping frequency trades input impedance against flicker noise.</strong> (a) Differential input impedance 1/(2f<sub>ch</sub>C<sub>in</sub>) for three input capacitors, against the 2.5 MΩ of the ECG standards and the 100 MΩ dry electrodes need. (b) Noise over 0.5–100 Hz of a chopped NMOS pair at 1 µA per device, against the chopping frequency, for 100 and 1000 µm² devices. Large devices reach the thermal floor at a few kilohertz; small ones need ten. Computed in <code>figsrc/ch09_figs.py</code>.</figcaption>
</figure>

<div class="tbox tbox-insight" markdown="1">
<div class="tbox-title">What this means for your design</div>

Chop the first stage just above its flicker corner. With 1000 µm² input devices that is about 4 kHz, which brings the noise to within 5 % of the thermal floor. Expect three costs and plan for each: a ripple at $$f_\mathrm{ch}$$ of the offset times the amplifier's DC gain (keep that gain low, filter the ripple or null it with a ripple-reduction loop), a residual offset of $$2f_\mathrm{ch}\Delta qR_\mathrm{s}$$ (small switches, dummies, matched layout), and an input impedance of $$1/(2f_\mathrm{ch}C_\mathrm{in})$$ (boost it, Chapter 10). Keep the chopper clock clean, non-overlapping and synchronous with the converter.

</div>

<div class="tbox tbox-specnote" markdown="1">
<div class="tbox-title">Open-BioAFE target</div>

Chopping frequency 4 kHz, synchronous with the converter clock, in the ECG, EEG and EMG modes; choppers held still in spike mode. Input pair 1000 µm² per device (for example $$W/L = 100/10$$ µm), 1 µA each: chopped noise 0.27 µVrms over 0.5–100 Hz before the capacitive noise gain, about 0.31 µVrms after it. Offset ripple about ±0.2 mV (1σ) at the LNA output, because the feedback resistors of Chapter 10 hold the offset's gain near one (it would be ±17 mV at a DC gain of 100); removed by the following low-pass filter, with a ripple-reduction loop in reserve. Input impedance 6.25 MΩ before boosting.

</div>

<div class="tbox tbox-pitfall" markdown="1">
<div class="tbox-title">Common pitfall</div>

Simulating a chopper amplifier only with AC and noise analyses. Chopping is a time-varying operation, so a plain `.noise` run shows the unchopped spectrum, and `.ac` misses the ripple, the residual offset and the input-impedance loss entirely. Use a transient with the noise injected as explicit `trnoise` sources, as Lab 5 does (ngspice adds no device noise to a transient and has no periodic noise analysis), or at least a long transient with a small sine input, and measure the input current to get the true input impedance.

</div>

<div class="tbox tbox-tryit" markdown="1">
<div class="tbox-title">Labs for this chapter</div>

[Lab 5]({% link labs/lab05_chopper.md %}) adds input and output choppers and a DC servo loop to your LNA: $$1/f$$ removal, ripple, input-impedance loss and ±300 mV offset tolerance. Reproduce [Figure 9.3](#fig-9-3)b first with `figsrc/ch09_figs.py`, then compare it with a transient-noise simulation of your amplifier.

</div>

**Read with this chapter.** Yazicioglu et al. {% include cite.html keys="yazicioglu2007" %}, Yazicioglu, Van Hoof and Puers {% include cite.html keys="yazicioglubook" %}.

<div class="tbox tbox-takeaways" markdown="1">
<div class="tbox-title">Key takeaways</div>

- Two choppers pass the signal and move the amplifier's offset and $$1/f$$ noise to $$f_\mathrm{ch}$$; the baseband noise approaches the white floor when $$f_\mathrm{ch}$$ is above the flicker corner.
- For the 1000 µm² SG13G2 pair (corner 460 Hz), chopping at 4 kHz cuts the EEG-band noise from 1.32 to 0.27 µVrms.
- The offset becomes a ripple at $$f_\mathrm{ch}$$ of offset × DC gain (±55 mV for a 100 µm² pair at a DC gain of 100, but only about the offset itself when a feedback resistor holds the DC gain at one); a ripple-reduction loop nulls it at its source.
- Charge-injection mismatch leaves $$2f_\mathrm{ch}\Delta qR_\mathrm{s}$$ of residual offset, 0.4–8 µV for 1 fC at 4 kHz.
- Auto-zeroing folds wideband noise into the band; chopping does not.
- A chopped CCIA's input impedance is $$1/(2f_\mathrm{ch}C_\mathrm{in})$$: 6.25 MΩ for 20 pF at 4 kHz, too low for dry electrodes without boosting.

</div>
