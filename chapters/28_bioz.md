---
title: 28. Bioimpedance Sensing and IQ Demodulation
parent: "Part IV · Biosignal Processing and Systems"
nav_order: 28
permalink: /part-4/ch28/
chapter: 28
---

# <span class="chapnum">Chapter 28</span>Bioimpedance Sensing and IQ Demodulation

Inject a small AC current, measure the voltage, and recover the complex impedance of tissue or of the electrode interface.
{: .chapterlead }

<div class="tbox tbox-objectives" markdown="1">
<div class="tbox-title">In this chapter you will learn</div>

- model tissue and electrodes with the Cole model and its dispersion;
- explain why a tetrapolar (four-electrode) measurement removes electrode impedance;
- design excitation sources: sine DAC with V-to-I converter, Howland and OTA-based current sources, square and pseudo-sine waves, multi-sine and chirp;
- implement IQ (quadrature) demodulation in the analog and digital domains and predict its errors;
- run ECG and impedance on the same electrodes by frequency separation;
- size the current source, calibrate the phase, and decide whether to cancel the baseline;
- respect the frequency-dependent patient-current limits.

</div>

<div class="tbox tbox-insight" markdown="1">
<div class="tbox-title">Design question</div>

What excitation frequency, current and demodulator give the required $$\Delta Z$$ resolution within the safety limits?

</div>

Everything so far has *listened* to the body. Bioimpedance sensing asks the body a question instead: it injects a known AC current and measures the voltage it produces. The ratio is a complex impedance that changes with breathing, with blood volume, with body composition, and with the state of the electrode contact. That last use, tracking every electrode's impedance while it records, is the optional impedance-aware channel of Open-BioAFE.

## <span class="secnum">28.1</span>Applications

- **Impedance pneumography**: breathing changes the thorax's impedance by of the order of an ohm on a baseline of tens of ohms, measured through the ECG electrodes themselves;
- **impedance cardiography**: each heartbeat changes it by about a tenth of that, from which stroke volume is estimated;
- **body composition** (bioimpedance analysis and spectroscopy): the frequency dependence separates intracellular and extracellular water;
- **electrical impedance tomography**: many electrodes around a body section, reconstructed into an image of conductivity;
- **electrodermal activity**: skin conductance, which follows sweat-gland activity and arousal;
- **electrode-contact quality**: the electrode impedance itself, the generalisation of the lead-off detection of [Chapter 12]({% link chapters/12_cmcontrol.md %}#lead-off-detection);
- **cell and tissue impedance spectroscopy** in the laboratory.

## <span class="secnum">28.2</span>Tissue and electrode models

Tissue is a mix of conducting fluids and cell membranes that behave as capacitors. At low frequencies current flows around the cells, through the extracellular fluid only; at high frequencies it also passes through them. The **Cole model** describes the transition:

<div class="tbox tbox-keyeq" markdown="1">
<div class="tbox-title">Key equation · Cole model of tissue impedance</div>

$$
Z(f) = R_\infty + \frac{R_0 - R_\infty}{1 + (jf/f_\mathrm{c})^{\alpha}}
$$

</div>

$$R_0$$ is the low-frequency (extracellular) resistance, $$R_\infty$$ the high-frequency one, $$f_\mathrm{c}$$ the characteristic frequency and $$\alpha$$ (0.5–1) the spread of cell sizes and shapes. The example of [Figure 28.1](#fig-28-1) uses $$R_0 = 60$$ Ω, $$R_\infty = 30$$ Ω, $$f_\mathrm{c} = 30$$ kHz and $$\alpha = 0.7$$: 42 Ω at −12° at 50 kHz.

The electrodes are in series with the tissue, and they are far larger. In a **bipolar** measurement, where the same two electrodes inject the current and sense the voltage, the reading is $$Z_\mathrm{tissue} + 2Z_\mathrm{e}$$: with the wet electrode model of [Chapter 3]({% link chapters/03_electrodes.md %}) about 2 kΩ at 50 kHz around 42 Ω of tissue, and about 10 kΩ with dry electrodes. A **tetrapolar** measurement injects the current through one pair and senses the voltage with a second pair. The sensing pair carries almost no current, so its electrode impedance drops no voltage, and the reading is the tissue alone ([Figure 28.1](#fig-28-1)a).

The dynamic range follows: a $$\Delta Z$$ of a tenth of an ohm (cardiac) on 42 Ω of tissue, which may itself sit on kilohms of electrode impedance, is a change of a few parts in ten thousand. Section 28.5 shows what subtracting that baseline gains, and what it does not.

The demo below draws the Cole model and the point a 10 µA readout measures. It starts at this section's example (R<sub>0</sub> = 60 Ω, R<sub>∞</sub> = 30 Ω, f<sub>c</sub> = 30 kHz, α = 0.7: 42 Ω at −12° at 50 kHz); switch to a bipolar measurement and see what the electrodes do to it.

{::nomarkdown}
{% include demos/cole.html %}
{:/}

## <span class="secnum">28.3</span>Excitation

The excitation should be a current, so that the voltage measured is the impedance times a known value. The options:

- a **sine DAC with a voltage-to-current converter**: clean, but a DAC and a linear transconductor at tens of kilohertz cost area and power;
- a **Howland current source**: an op-amp with matched resistors, with an output impedance set by the resistor matching;
- an **OTA-based current source** on chip, whose output impedance and common-mode control decide how much of the current reaches the body rather than the parasitics;
- **square-wave** or **pseudo-sine** excitation from switched current sources: almost free in a CMOS chip, but rich in odd harmonics (section 28.4);
- **multi-sine** or **chirp** excitation for spectroscopy, measuring many frequencies at once.

The current must respect the patient-current limits of [Chapter 4]({% link chapters/04_interference.md %}), which rise with frequency above 1 kHz: for a type CF applied part in normal condition, 10 µA at DC and 1 kHz, and **500 µA at 50 kHz**. The excitation must also be balanced, so that its common mode does not appear at the ECG inputs.

**Sizing the source.** Three numbers decide whether the current that leaves the source is the current that reaches the tissue. `figsrc/ch28_design_figs.py` works them out for 50 µArms at 50 kHz.

- *Output voltage.* The source drives two electrodes in series with the tissue: 2.0 kΩ with wet electrodes and 10.1 kΩ with dry ones. The peak voltage is 0.14 V or **0.72 V**. A 1.2 V supply leaves about 0.9 V between the switches and the mirror, so dry electrodes at 50 µA are close to the limit, and 20 µA is the safer choice.
- *Stray capacitance.* Pads, protection diodes and cable sit in parallel with the electrodes and take part of the current ([Figure 28.3](#fig-28-3)a). With wet electrodes 100 pF, roughly a metre of cable, costs 0.7 % and 3.7°. With dry electrodes the same 100 pF costs **8 % and 17°**. Put the source next to the electrode, drive the cable's shield, or measure the current that returns and divide by it. This error happens outside the chip, so no on-chip calibration sees it.
- *Direct current.* A series capacitor of 1 µF, 3 Ω at 50 kHz, is invisible to the measurement and blocks any d.c. if a switch sticks.

**Choosing the frequency.** The quadrature reference must be a quarter period late, so a quarter period should be a whole number of clocks. From Open-BioAFE's 512 kHz clock the choices near 50 kHz are 64 kHz (two clocks per quarter) and 42.7 kHz (three). At 64 kHz the excitation is the 16th harmonic of the 4 kHz chopper. That sounds bad and is good: a square wave has only odd harmonics, so the nearest are 60 and 68 kHz, and the products land 4 kHz away from the ECG band. The incremental converter attenuates 64 kHz by 52 dB and folds the rest onto d.c., where the high-pass filter removes it. The SAR modes sample at 16 kS/s, which also folds 64 kHz onto d.c.; the anti-alias filter has to do the work there.

## <span class="secnum">28.4</span>IQ demodulation

The measured voltage is a sine at the excitation frequency whose amplitude and phase carry the impedance. **IQ demodulation** recovers both: multiply the signal by an in-phase and a quadrature reference at the same frequency, and low-pass filter each product. The two DC outputs are the real and imaginary parts of $$Z$$, times the current:

<div class="tbox tbox-keyeq" markdown="1">
<div class="tbox-title">Key equation · IQ demodulation</div>

$$
I = \frac{\lvert Z\rvert I_\mathrm{exc}}{2}\cos\varphi, \quad Q = \frac{\lvert Z\rvert I_\mathrm{exc}}{2}\sin\varphi, \qquad \lvert Z\rvert = \frac{2\sqrt{I^2 + Q^2}}{I_\mathrm{exc}}, \quad \varphi = \operatorname{atan2}(Q, I)
$$

</div>

This is synchronous detection, the principle of the lock-in amplifier: anything not at the reference frequency, ECG, noise and interference, averages out in the low-pass filter, whose bandwidth sets the noise. The resolution follows directly:

<div class="tbox tbox-example" markdown="1">
<div class="tbox-title">Worked Example 28.1 · ΔZ resolution within the safety limit</div>

With a readout noise of 50 nV/√Hz at the excitation frequency and a 10 Hz output bandwidth (respiration and heartbeat), the input noise is $$50\ \text{nV} \times \sqrt{10} = 0.16$$ µVrms. Dividing by the current ([Figure 28.1](#fig-28-1)b):

- 10 µA gives **16 mΩ** rms, enough for respiration (of the order of an ohm) but marginal for the cardiac signal (of the order of 0.1 Ω);
- 50 µA gives **3.2 mΩ**, a tenth of the limit at 50 kHz, and enough for both;
- 500 µA, the CF limit at 50 kHz, would give 0.3 mΩ.

At 50 µA a 1 Ω change is a 50 µV signal, which a front-end designed for microvolts measures easily.

</div>

<figure id="fig-28-1">
  <img src="{{ '/assets/figs/ch28_bioz.svg' | relative_url }}" style="width:720px" alt="Cole tissue impedance versus frequency compared with bipolar readings including wet or dry electrodes, and impedance resolution versus excitation current for three readout noise levels with the patient-current limit">
  <figcaption><span class="capnum">Figure 28.1.</span> <strong>Measure the tissue with four electrodes; pick the current from the noise and the safety limit.</strong> (a) A Cole tissue model (R<sub>0</sub> = 60 Ω, R<sub>∞</sub> = 30 Ω, f<sub>c</sub> = 30 kHz, α = 0.7), which a tetrapolar measurement reads, against a bipolar reading that adds two wet or two dry electrode impedances. (b) The rms impedance resolution in a 10 Hz bandwidth against the excitation current, for three readout noise densities, with the type-CF patient-current limit at 50 kHz. Computed in <code>figsrc/ch28_figs.py</code>.</figcaption>
</figure>

The demodulator can be built three ways, each with its own error:

- **analog multipliers**: accurate, but linear multipliers at tens of kilohertz cost power;
- **square-wave (chopper-style) demodulators**: switches that multiply by ±1, essentially free and the natural partner of the choppers of [Chapter 9]({% link chapters/09_chopper.md %}). A square wave contains odd harmonics with weights 1/3, 1/5, …, so it also demodulates any signal at three, five, … times the excitation frequency. With a square-wave excitation as well, the tissue's response at those harmonics, where its impedance differs, adds an error. A pseudo-sine excitation without third and fifth harmonics, or a sine excitation, removes most of it;
- **digital IQ after the ADC**: exact multiplication and filtering in logic, but the ADC must sample the excitation frequency and handle the full baseline.

All three suffer from **reference phase errors** (a phase offset rotates $$I$$ into $$Q$$, so magnitude is robust but phase is not) and **I/Q gain mismatch**. Both are calibrated with a known on-chip resistor.

<div class="tbox tbox-example" markdown="1">
<div class="tbox-title">Worked Example 28.2 · What 100 ns of delay does</div>

At 50 kHz, 100 ns of delay in the amplifier or the clock path is a rotation of 1.8°. The example tissue is 41.4 − j8.8 Ω. The rotation leaves the magnitude alone, changes the real part by 0.3 Ω, or 0.7 %, and the imaginary part by 1.3 Ω, or **15 %**. Breathing and heartbeat, which change mostly the real part, do not notice. Body composition, which is read from the phase, is ruined.

**Calibration.** Switch a known resistor in place of the tissue, take the complex reading $$D_\mathrm{cal}$$, then measure the tissue and compute

$$Z = R_\mathrm{cal}\,\frac{D}{D_\mathrm{cal}}$$

One complex division removes gain and delay together. A mismatch between the two demodulators survives it, because an ideal resistor exercises only one of them; measure the resistor a second time with the two references swapped. That error is small in any case: 1 % of gain mismatch is 0.12° here. An on-chip poly resistor has almost no phase but varies by ±10 % and more from chip to chip, so it calibrates the phase well and the magnitude poorly. For absolute ohms, compare it once with an external precision resistor.

</div>

**How much do square waves cost?** For the tissue above, square-wave current and square-wave references read 40.5 Ω at −9.5°, 4.2 % low. A calibration resistor does not remove this error, because a resistor has the same impedance at every harmonic. Leaving the current off for a third of the time, one sixth of a period between pulses, removes the third harmonic; the reading becomes 42.8 Ω at −12.3°, 1.1 % high. It needs no extra circuit, only different switch timing. The SG13G2 circuit of [Lab 15]({% link labs/lab15_bioz.md %}) adds errors of its own, 2.1 % and 1.3° at 20 µA and 3.1 % and 1.2° at 50 µA against the ideal square-wave reading. Those come from its switches and its settling, and they are what the calibration resistor is for.

## <span class="secnum">28.5</span>Readout architecture

The readout is an instrumentation amplifier at the excitation frequency, followed by the demodulators and low-pass filters, with a baseline-cancellation loop that subtracts the large static impedance so that the small changes use the converter's range. The IQ outputs are slow, a few hertz to tens of hertz, so the SAR converter of [Chapter 18]({% link chapters/18_sar.md %}) digitises them at a fraction of its capacity ([Figure 28.2](#fig-28-2)).

<figure id="fig-28-2">
  <img src="{{ '/assets/figs/ch28_readout.svg' | relative_url }}" style="width:720px" alt="Tetrapolar measurement: a current source drives the outer electrodes, the inner electrodes feed an instrumentation amplifier, whose output is multiplied by cosine and sine references, low-pass filtered and digitised by the SAR">
  <figcaption><span class="capnum">Figure 28.2.</span> <strong>The tetrapolar impedance readout.</strong> A 50 kHz current flows through the outer electrodes (I+, I−); the inner pair (V+, V−) carries no current, so their impedances \(Z_\mathrm{e}\) drop no voltage and the amplifier sees only \(I_\mathrm{exc}Z\). Multiplying by in-phase and quadrature references and low-pass filtering gives the real and imaginary parts, which the shared SAR digitises. The baseline-cancellation loop described in the text is not drawn.</figcaption>
</figure>

**Is baseline cancellation worth it?** At 50 µA the example tissue gives 2.1 mVrms, and a heartbeat of 0.1 Ω changes that by 5 µV. Two separate effects are at work, and only one of them needs the cancellation.

<div class="tbox tbox-example" markdown="1">
<div class="tbox-title">Worked Example 28.3 · A heartbeat on a 42 Ω baseline</div>

**Quantisation.** Let the 12-bit converter cover 0–100 Ω, so that it fits every patient. Its LSB is 24 mΩ, a quarter of the heartbeat, and its quantisation noise 7 mΩ, twice the readout noise. That looks like a reason to cancel. But the readings are averaged: at 100 readings per second the simulated error between 0.7 and 10 Hz is 4.0 mΩ, against 2.8 mΩ with a range of only 8 Ω. Reading faster and averaging more closes the gap for free.

**Amplitude noise.** The baseline multiplies every fluctuation of the current and of the reference. The readout noise, 3.2 mΩ, is 75 ppm of 42 Ω, so the current must be steadier than that. A current mirror with $$g_\mathrm{m}/I_\mathrm{D} = 10$$ V⁻¹ reaches 75 ppm with only 7.5 µVrms of noise at its gate, and the unfiltered bandgap of [Chapter 17]({% link chapters/17_cdac.md %}) has 167 ppm, which alone makes 7 mΩ. No averaging helps, because this noise lies in the signal band.

Subtract the baseline with a copy of *the same current* through an on-chip resistor, and the fluctuation is subtracted with it. With 1 Ω left over, 167 ppm become 0.2 mΩ, and the readout noise dominates again ([Figure 28.3](#fig-28-3)b).

</div>

<figure id="fig-28-3">
  <img src="{{ '/assets/figs/ch28_design.svg' | relative_url }}" style="width:720px" alt="Magnitude and phase error of the reading against stray capacitance for wet and dry electrodes, dry errors reaching 8 per cent and 17 degrees at 100 picofarads; impedance resolution against the current's amplitude noise with the full 42 ohm baseline and with 1 ohm left after cancellation">
  <figcaption><span class="capnum">Figure 28.3.</span> <strong>Stray capacitance spoils the current, and the baseline multiplies its noise.</strong> (a) Error of a 50 kHz reading caused by capacitance across the current source, for wet and dry electrodes. (b) Resolution in 10 Hz at 50 µArms with 50 nV/√Hz of readout noise, against the relative noise of the current, with the full baseline and with 1 Ω left after subtracting a copy of the same current. The dashed lines mark the noise of Chapter 17's bandgap from 0.5 to 100 Hz, with and without its 0.05 Hz filter. Computed in <code>figsrc/ch28_design_figs.py</code>.</figcaption>
</figure>

So generate the cancellation signal from the excitation itself, with a 6-bit resistor or current DAC (1.6 Ω per step over 100 Ω). Change its code only when the output nears the end of its range, and record the code. The software can then add the known step back and keep the absolute impedance. A continuous servo loop would do the job without any logic, but a loop fast enough to follow a moving electrode also removes part of the breathing.

**Power.** While it is on, a 50 µA excitation costs about 60 µW from 1.2 V, more than the whole eight-channel recorder. Duty cycling trades it against resolution: 1 ms bursts 25 times a second cost 1.5 µW and give 22 mΩ per reading, enough for breathing and not for the heartbeat. For checking electrode contacts, 1 ms once a second is plenty and costs 0.06 µW.

**ECG and impedance on the same electrodes** work by frequency separation: the ECG lives below 150 Hz, the excitation at tens of kilohertz. The ECG front-end's low-pass and decimation filters reject the excitation; the impedance demodulator rejects the ECG. The chopper and the excitation must not share a frequency, or harmonics, with each other. Multi-frequency and multi-channel systems, such as EIT, multiplex the excitation and readout across electrode pairs.

For Open-BioAFE's impedance-aware mode, the same idea runs on every recording electrode at once: one small out-of-band excitation shared by all channels, IQ demodulation timed with the chopper clock, and duty cycling while the contacts are stable, so that each sample carries its own contact-quality figure ([Chapter 29]({% link chapters/29_arch.md %})). Pallàs-Areny and Webster's treatment of sensors and signal conditioning {% include cite.html keys="pallasareny" %} and Webster's chapter on bioimpedance {% include cite.html keys="webster" %} cover the classical background.

<div class="tbox tbox-insight" markdown="1">
<div class="tbox-title">What this means for your design</div>

Measure tissue with four electrodes, or the electrodes will dominate the reading by fifty to more than two hundred times. Excite at tens of kilohertz, where the patient-current limit is hundreds of microamperes, and pick the current from the resolution you need: 50 µA and a 50 nV/√Hz readout resolve 3 mΩ in 10 Hz. Demodulate synchronously, with square-wave switches if you use a sine-like excitation, and calibrate phase and gain with an on-chip resistor. If the baseline is much larger than the change you want, cancel it with a copy of the same current, so that the current's own noise goes with it.

</div>

<div class="tbox tbox-specnote" markdown="1">
<div class="tbox-title">Open-BioAFE target</div>

Optional impedance channel: balanced pseudo-sine current excitation at about 50 kHz, 10–50 µA (well inside the 500 µA CF limit), tetrapolar or electrode-tracking configuration, square-wave IQ demodulators synchronised with the chopper clock, baseline cancellation, IQ outputs digitised by the SAR; ΔZ resolution about 3 mΩ rms in 10 Hz at 50 µA; calibration against an on-chip resistor.

</div>

<div class="tbox tbox-pitfall" markdown="1">
<div class="tbox-title">Common pitfall</div>

Checking the excitation current against the DC patient-current limit, or only against the limit at the fundamental. A square-wave excitation has odd harmonics, each with its own limit, and a fault can leave a DC component on the electrodes. Check the whole spectrum of the excitation, in normal and single-fault conditions, and block DC with series capacitors.

</div>

<div class="tbox tbox-tryit" markdown="1">
<div class="tbox-title">Labs for this chapter</div>

[Lab 15]({% link labs/lab15_bioz.md %}) builds the impedance readout: a Cole tissue model, a tetrapolar measurement and digital IQ in Python, then an SG13G2 current source and a square-wave IQ demodulator. Start from `figsrc/ch28_figs.py`: add a respiration $$\Delta Z$$ of 0.5 Ω at 0.25 Hz to the tissue, demodulate it digitally, and compare analog square-wave demodulation with digital IQ.

</div>

**Read with this chapter.** Pallàs-Areny and Webster {% include cite.html keys="pallasareny" %}, Webster {% include cite.html keys="webster" %} (bioimpedance), and the patient-current limits of IEC 60601-1 {% include cite.html keys="iec60601-1" %}.

<div class="tbox tbox-takeaways" markdown="1">
<div class="tbox-title">Key takeaways</div>

- The Cole model describes tissue's transition from extracellular to total conduction; the example tissue is 42 Ω at −12° at 50 kHz.
- A bipolar reading adds two electrode impedances (about 2 kΩ wet, 10 kΩ dry at 50 kHz); a tetrapolar reading removes them.
- The patient-current limit rises with frequency: 500 µA for type CF at 50 kHz.
- IQ demodulation recovers magnitude and phase by synchronous detection; with 50 µA and 50 nV/√Hz it resolves 3.2 mΩ in 10 Hz.
- Square-wave demodulators are cheap but see odd harmonics; calibrate phase and gain with an on-chip resistor.
- Stray capacitance across the source matters with dry electrodes: 100 pF costs 8 % and 17° at 50 kHz.
- 100 ns of delay leaves the magnitude alone and changes the reactance by 15 %; one complex division by a resistor's reading removes it.
- Cancelling the baseline helps mainly against amplitude noise of the current, and only if the cancelling signal is a copy of that current.
- ECG and impedance share electrodes by frequency separation.

</div>
