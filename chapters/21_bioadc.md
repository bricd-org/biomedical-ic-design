---
title: 21. Biomedical Converter Innovations
parent: "Part III · Data Converters"
nav_order: 21
permalink: /part-3/ch21/
chapter: 21
---

# <span class="chapnum">Chapter 21</span>Biomedical Converter Innovations

In recent designs the boundary between the amplifier and the converter is dissolving.
{: .chapterlead }

<div class="tbox tbox-objectives" markdown="1">
<div class="tbox-title">In this chapter you will learn</div>

- explain direct digitisation with ΔΣ front-ends that take the electrode as input;
- design for the large input range that motion artefacts require;
- describe VCO- and time-based ADCs, and say how far their input may swing;
- explain how a noise-shaping SAR and a zoom converter get more bits from a small array;
- compare level-crossing and event-driven sampling with uniform sampling;
- assess compressive sensing for biosignals.

</div>

<div class="tbox tbox-insight" markdown="1">
<div class="tbox-title">Design question</div>

When does it pay to merge the amplifier and the ADC, and when to sample only on events?

</div>

Open-BioAFE follows the classic partition: a chopped LNA, a PGA and filter, then a SAR or an incremental ΔΣ converter. That partition is conservative on purpose, because every block can be designed, simulated and measured on its own. Recent research chips blur it in several ways. This chapter explains each, with the budgets of the earlier chapters in hand.

## <span class="secnum">21.1</span>Direct digitisation

A **direct-digitisation** front-end has no separate LNA. A ΔΣ modulator takes the electrode voltage as its input, through input capacitors or a transconductor, and its loop gain does the amplifying. The first integrator acts as the low-noise stage, chopped to remove its flicker noise, and the DAC feedback sits at the input ([Figure 21.1](#fig-21-1)a).

<figure id="fig-21-1">
  <img src="{{ '/assets/figs/ch21_arch.svg' | relative_url }}" style="width:720px" alt="A direct-digitisation front-end, a delta-sigma loop whose DAC feeds back to the electrode input, and a VCO-based ADC made of an oscillator, an edge counter and a first difference">
  <figcaption><span class="capnum">Figure 21.1.</span> <strong>Two ways to blur the line between amplifier and converter.</strong> (a) Direct digitisation: the electrode drives a ΔΣ loop through \(C_\mathrm{in}\), and the DAC feeds back at the same summing node, so the loop, not a separate LNA, provides the gain and the input range. (b) A VCO-based ADC: the oscillator's frequency follows the input; counting its edges in each sampling period and taking the first difference gives a first-order noise-shaped output from almost purely digital circuits.</figcaption>
</figure>

The motivation is dynamic range. A conventional chain applies a gain of 100 or more before the converter, so a 30 mV motion artefact or a 300 mV electrode offset saturates it, and the channel loses data until the high-pass recovers ([Chapter 10]({% link chapters/10_dsl.md %})). A direct-digitising loop has no gain before the quantiser to saturate. Its input range is set by the DAC and can be hundreds of millivolts, while its noise is set by the first integrator, so it can tolerate the artefact and still resolve the microvolt EEG under it. [Chapter 2]({% link chapters/02_signals.md %}) found that a DC-coupled channel needs about 103 dB, almost 17 bits; direct digitisation is how recent designs reach that at microwatts.

The costs: the first integrator must meet the front-end's noise specification *and* the converter's linearity at full input range; the input impedance is that of the loop's input capacitors or transconductor, often switched and low ([Chapter 9]({% link chapters/09_chopper.md %})); and the converter can no longer be designed and tested separately.

<div class="tbox tbox-example" markdown="1">
<div class="tbox-title">Worked Example 21.1 · An EEG channel with ±350 mV of range</div>

The channel must take 300 mV of electrode offset, a 30 mV artefact and the EEG under them, with less than 1.5 µVrms of noise. From a full-scale sine to that noise is **104 dB**. `figsrc/ch21_designs_figs.py` models a second-order loop at Open-BioAFE's 512 kHz clock, with a 32-level quantiser and DAC ([Figure 21.2](#fig-21-2)):

- quantisation adds only 0.10 µVrms from 0.5 to 100 Hz; with a first stage of 60 nV/√Hz the total is **0.63 µVrms**;
- the first integrator sees the difference between the input and the DAC, at most **44 mV**, not 330 mV. That is what the 32 levels buy. With a 1-bit DAC the difference would swing over hundreds of millivolts, and no microwatt transconductor is linear over that range;
- in the 8–13 Hz band the loop returns the EEG's 9.3 µVrms, right through the artefact. A chain with a gain of 100 and ±0.5 V of output range clips at 5 mV. It loses 0.45 s of signal, and the corners of the clipped waveform put 345 µVrms into the same band.

</div>

<figure id="fig-21-2">
  <img src="{{ '/assets/figs/ch21_direct.svg' | relative_url }}" style="width:720px" alt="A 30 millivolt motion artefact followed exactly by direct digitisation and clipped at 5 millivolts by a chain with a gain of 100; in the 8 to 13 hertz band the direct converter overlays the input while the clipped chain shows a burst of about a millivolt">
  <figcaption><span class="capnum">Figure 21.2.</span> <strong>A clipped artefact does more harm than a large one.</strong> (a) A synthetic EEG with a 30 mV motion artefact on a 300 mV offset (removed for the plot), as the direct-digitising loop returns it and as a chain with a gain of 100 does. (b) The same three signals in the 8–13 Hz band: the direct converter's output lies on the input, while the clipping creates a false burst. The amplifier's recovery is not modelled, so the real loss is longer. Computed in <code>figsrc/ch21_designs_figs.py</code>.</figcaption>
</figure>

The same model puts numbers on three costs that are easy to miss:

- **The DAC's elements.** Each of its steps is 22.6 mV, so an element that is wrong by 0.1 % adds an error of 23 µV that moves with the signal. The usual answer is *dynamic element matching*: rotate the elements so that each is used equally often, which moves their errors out of the band.
- **The reference's noise.** With 300 mV of offset at the input, the DAC delivers 300 mV of reference all the time, noise included. The 1.0 V bandgap of [Chapter 17]({% link chapters/17_cdac.md %}) has about 167 µVrms between 0.5 and 100 Hz, which would be 50 µVrms at the electrode. Even behind that chapter's 0.05 Hz filter 1.5 µVrms remain, the whole noise budget. A conventional chain never meets this problem, because it blocks the offset before the reference comes in. A direct-digitising channel needs a quieter reference, or a slow servo loop that removes the offset first.
- **A switched input.** A switched-capacitor first stage with 1 µVrms of sampled noise in 500 Hz needs 33 pF per side, which at 512 kHz loads the electrode with 58 kΩ. Practical designs use a transconductor, or chopped capacitors with impedance boosting.

## <span class="secnum">21.2</span>VCO- and time-domain ADCs

A voltage-controlled oscillator turns its input voltage into a frequency. Counting its cycles in each sampling period integrates that frequency, and the count's quantisation error is carried over to the next period, so a **VCO-based ADC** is a first-order noise-shaping quantiser built almost entirely from digital gates ([Figure 21.1](#fig-21-1)b). It needs no precise capacitors, scales with technology, and uses very little area.

Its limit is the VCO's tuning curve: frequency is not a linear function of voltage, so an open-loop VCO-ADC distorts beyond about 40–60 dB. Putting the VCO inside a ΔΣ loop, where the loop gain suppresses its nonlinearity, or using it only as the quantiser of a conventional loop, recovers the linearity. Supply sensitivity is the other weakness: a ring oscillator's frequency follows its supply, so the supply must be clean or the measurement made differential with two matched oscillators.

<div class="tbox tbox-example" markdown="1">
<div class="tbox-title">Worked Example 21.2 · How far may the oscillator swing?</div>

Take two matched ring oscillators, 30 edges per cycle, centred on 2 MHz and tuned by ±1 MHz in opposite directions, and read their edge counts at 64 kHz. In a 500 Hz band the quantisation alone would allow **105 dB** at full scale.

Now bend the tuning curve by 3 % with a cubic term; the pair cancels the even-order ones. At full scale the third harmonic sits at −43 dB and the SNDR drops to **43 dB**. For every 10 dB less swing the harmonic falls by 20 dB relative to the signal, so the best result, 88 dB, comes 25 dB below full scale ([Figure 21.3](#fig-21-3)a).

</div>

A loop gets the same benefit without giving up input range. Its gain makes the oscillator see only a small remainder of the signal, while the feedback DAC handles the full swing. Straayer and Perrott {% include cite.html keys="straayer2008" %} give a complete design with a VCO as the multi-bit quantiser of a ΔΣ loop.

## <span class="secnum">21.3</span>Noise-shaping SAR and zoom converters

Two hybrids fill the gap between the SAR of [Chapter 18]({% link chapters/18_sar.md %}) and the ΔΣ converter of [Chapter 20]({% link chapters/20_dscircuits.md %}). Both use the fact that biosignals are slow, so there is time for more than one look at them.

**Noise-shaping SAR.** After its last decision a SAR's capacitor array still holds the *residue*, the difference between the sample and the final code. An ordinary SAR throws it away. A **noise-shaping SAR** {% include cite.html keys="fredenburg2012" %} keeps it and adds it to the next sample, as the integrator of a ΔΣ modulator would. The quantisation error is then pushed to high frequencies, and so is the comparator's noise, because it is part of the residue. The sampling noise is not: each sample brings its own.

<div class="tbox tbox-example" markdown="1">
<div class="tbox-title">Worked Example 21.3 · Thirteen bits from a 10-bit array</div>

A 10-bit SAR with a 1 V range, 1 pF per side and 200 µVrms of comparator noise converts at 16 kS/s, and a digital filter keeps 500 Hz: an oversampling ratio of 16. The same script gives:

- without the residue, **71.0 dB** in the band;
- with it, **81.8 dB**, or 13.3 bits, within 1 dB of the 82.8 dB that the sampling noise allows ([Figure 21.3](#fig-21-3)b);
- if 10 % of the residue leaks away between samples, 81.4 dB. A passive capacitor that shares its charge is good enough, and no precise amplifier is needed.

The 12-bit design of Chapter 18 has four times as many units and needs 61 µVrms from its comparator for the last decisions, which by [Chapter 16]({% link chapters/16_comparators.md %})'s rule costs eleven times more energy per decision. In exchange the noise-shaping version makes sixteen conversions for each output. It does not save energy by itself; it replaces matching and a quiet comparator with speed.

</div>

<figure id="fig-21-3">
  <img src="{{ '/assets/figs/ch21_shaping.svg' | relative_url }}" style="width:720px" alt="SNDR of a VCO-based converter against input level, peaking at 88 decibels 25 decibels below full scale when the tuning curve has a 3 per cent cubic error; spectra of a plain and a noise-shaping 10-bit SAR, the latter lower in the 500 hertz signal band and higher near the Nyquist frequency">
  <figcaption><span class="capnum">Figure 21.3.</span> <strong>Curvature limits a VCO; keeping the residue helps a SAR.</strong> (a) SNDR in 500 Hz of the VCO-based converter of Worked Example 21.2 against the input level, with a straight and a slightly curved tuning characteristic. (b) Output spectra of the 10-bit SAR of Worked Example 21.3 with and without the residue carried over. Inside the signal band the noise is about 11 dB lower; it returns at frequencies the digital filter removes. Computed in <code>figsrc/ch21_designs_figs.py</code>.</figcaption>
</figure>

**Zoom converters.** A **zoom ADC** works in two steps {% include cite.html keys="chae2013" %}. A coarse SAR of a few bits first finds which segment of the range the input is in. An incremental ΔΣ converter then takes the DAC levels around that segment as its references and resolves only what is left. With 5 coarse bits, and a fine range of one step either way as margin for coarse errors, the fine converter covers a sixteenth of the full range, a gain of 4 bits. In the script's model a second-order incremental converter reaches 15.9 bits in 512 cycles and 11.8 bits in 128, so the zoom version gets to **15.8 bits in 128 cycles**, four times faster. (These are rms errors over many inputs; Chapter 19 quotes the worst case, about a bit lower.) Its first integrator also sees a sixteenth of the swing, so its amplifier can be small.

There are two conditions. The coarse DAC must be linear to the *final* resolution, which again calls for dynamic element matching. And the input must stay inside the fine range during one conversion. For a ±0.5 V range the margin is 31 mV in 0.25 ms, or 125 V/s; a 30 mV artefact at 2 Hz moves at 0.4 V/s, so for biosignals the second condition is no problem at all.

**Table 21.1. Converter architectures for biosignals.**
{: .tabcaption #tab-21-1 }

| Architecture | What it shapes | What limits it | Where it fits |
|---|---|---|---|
| SAR ([Chapter 18]({% link chapters/18_sar.md %})) | nothing | unit matching, comparator noise | up to 12 bits, one converter shared by many channels |
| Noise-shaping SAR | quantisation and comparator noise | sampling noise | 12–14 bits in a band of up to a few kilohertz |
| Incremental ΔΣ ([Chapter 20]({% link chapters/20_dscircuits.md %})) | quantisation noise | cycles per conversion | 16 bits, simple analog circuits |
| Zoom | quantisation noise | DAC linearity, input speed | more than 16 bits for slow signals |
| VCO-based | quantisation noise, first order | tuning curve, supply noise | very small area, inside a loop |
| Direct-digitising ΔΣ | quantisation noise | noise *and* linearity of the first stage, reference noise | large offsets and artefacts |

## <span class="secnum">21.4</span>Level-crossing and event-driven sampling

A uniform sampler takes 500 samples per second of an ECG whether the heart is beating or the signal is flat between beats. A **level-crossing** ADC samples only when the signal has moved by a threshold $$\delta$$ since the last sample. It records the time of the crossing rather than the value. Its data rate, and much of its power, follows the signal's activity.

[Figure 21.4](#fig-21-4) shows how. Two continuous-time comparators watch the input against the DAC level plus and minus $$\delta$$. When one fires, asynchronous logic steps an up/down counter, the DAC moves both thresholds by $$\delta$$, and an event register stores the direction with a time stamp from a free-running timer. No clock samples the input, so the comparators' delay and the timer's resolution set the timing error, and a feature smaller than $$\delta$$, like the P wave in the figure, is never seen at all.

<figure id="fig-21-4">
  <img src="{{ '/assets/figs/ch21_lc_arch.svg' | relative_url }}" style="width:720px" alt="Level-crossing ADC block diagram with two comparators, asynchronous up/down logic, a DAC that sets both thresholds, and an event register with a timer; below, a synthetic heartbeat with level lines, the tracked level and the up and down events">
  <figcaption><span class="capnum">Figure 21.4.</span> <strong>A level-crossing ADC samples when the signal moves, not when a clock ticks.</strong> (a) Two comparators compare the input with the DAC level \(\pm\delta\); each firing steps the counter and the DAC and stores one event, a direction bit and a time stamp. (b) One synthetic heartbeat with \(\delta\) an eighth of the R wave: 19 events, crowded on the QRS complex and absent on the flat segments; the P wave, smaller than \(\delta\), produces none. From <code>figsrc/ch21_lc_arch_svg.py</code>.</figcaption>
</figure>

<div class="tbox tbox-example" markdown="1">
<div class="tbox-title">Worked Example 21.4 · Level-crossing sampling of an ECG</div>

`figsrc/ch21_figs.py` applies an ideal level-crossing sampler to the synthetic 1 mV ECG of `biosig.ecg()` and reconstructs it by linear interpolation ([Figure 21.5](#fig-21-5)):

- $$\delta = 7.6$$ µV: 562 samples per second and 2.4 µVrms of error, about the same rate as uniform sampling;
- $$\delta = 27$$ µV: **156 samples per second**, three times fewer than 500 S/s, with 9.5 µVrms of error, 1 % of the R wave;
- $$\delta = 62$$ µV: 62 samples per second and 29 µVrms of error.

Most of the samples fall on the QRS complex, where the signal changes quickly; the flat segments cost almost nothing.

</div>

The saving depends entirely on the signal. A sparse ECG or a spike train with long quiet periods benefits; an EEG, which is busy all the time, does not. The samples are non-uniform in time, so the digital processing that follows must either work with irregular samples or resample, and the threshold sets a resolution floor that, at useful compression, is far above the 1.5 µVrms noise target. Level crossing suits feature extraction (heart rate, spike detection) more than diagnostic recording.

<figure id="fig-21-5">
  <img src="{{ '/assets/figs/ch21_levelcrossing.svg' | relative_url }}" style="width:720px" alt="An ECG sampled by a level-crossing ADC with a 50 microvolt threshold, and samples per second and reconstruction error versus threshold">
  <figcaption><span class="capnum">Figure 21.5.</span> <strong>Event-driven sampling spends samples where the signal moves.</strong> (a) A synthetic ECG and the samples a level-crossing ADC with δ = 50 µV takes: dense on the QRS complexes, sparse on the flat segments. (b) Samples per second (left axis) and rms reconstruction error with linear interpolation (right axis) against the crossing threshold, with the 500 S/s of uniform sampling. Computed in <code>figsrc/ch21_figs.py</code> with <code>biosig.ecg()</code>.</figcaption>
</figure>

## <span class="secnum">21.5</span>Compressive sensing

**Compressive sensing** goes further. If a signal is sparse in some basis, such as wavelets for ECG, it can be recovered from far fewer random linear combinations of its samples than its Nyquist rate suggests. The chip computes the random projections, cheaply, with additions and sign flips, and transmits only them; the receiver solves an optimisation problem to reconstruct the signal.

The saving is in the radio, which in a wireless biosignal system often costs more energy per bit than the sensing ([Chapter 27]({% link chapters/27_soc.md %})). The cost is reconstruction: it is computationally heavy, happens off chip, and degrades gracefully but noticeably as the compression rises. Compression ratios of two to four are realistic for ECG at clinically acceptable error; EEG compresses less. For a chip that does its own feature extraction ([Part IV]({% link parts/part-4.md %})), sending features instead of compressed raw data usually saves more.

## <span class="secnum">21.6</span>The dissolving AFE/ADC boundary

The surveys of converter performance {% include cite.html keys="murmannsurvey" %} and the biomedical sessions of the major circuit conferences show the same trend year after year: the LNA, the filter and the converter merge into one loop, the converter's input range grows to swallow artefacts, and more of the work moves to digital logic. When you read such a design, check it with the budgets of this tutorial:

- **noise**: the input-referred noise over the stated band, and the NEF of the whole channel, not of the first stage ([Chapter 6]({% link chapters/06_noise.md %}));
- **input impedance**, measured with the chopper or the switched input running ([Chapter 10]({% link chapters/10_dsl.md %}));
- **CMRR** with an imbalanced source, not only the amplifier's own ([Chapter 7]({% link chapters/07_ia.md %}));
- **range**: the largest artefact or offset tolerated without losing data;
- **energy**: what the power figure includes, such as references, clocks, decimation and bias ([Chapter 14]({% link chapters/14_adcspecs.md %})).

<div class="tbox tbox-insight" markdown="1">
<div class="tbox-title">What this means for your design</div>

Merge the amplifier and the converter when the input range matters more than modularity: direct digitisation tolerates large artefacts and electrode offsets without saturating, at the price of a first stage that must be both quiet and linear, and of a reference as quiet as the offset demands. If you only need a bit or two more from a SAR, keep its residue before you make its array larger. Sample on events when the signal is sparse and the application needs features rather than morphology: three times fewer ECG samples for 1 % error. Keep the classic partition, as Open-BioAFE does, when each block must be designed, verified and characterised on its own, which is the right choice for a first open-source chip.

</div>

<div class="tbox tbox-specnote" markdown="1">
<div class="tbox-title">Open-BioAFE target</div>

Open-BioAFE keeps the classic partition (chopped LNA, PGA, SAR or incremental ΔΣ), with the DC servo loop's output digitised as an electrode-offset monitor to keep the information a direct-digitising design would capture ([Chapter 10]({% link chapters/10_dsl.md %})). Level-crossing and compressive modes are left for a later revision.

</div>

<div class="tbox tbox-pitfall" markdown="1">
<div class="tbox-title">Common pitfall</div>

Comparing an event-driven converter with a uniform one by samples per second alone. Each level-crossing sample carries a time stamp as well as a value, and its accuracy depends on the timing resolution; the reconstruction error, not the sample count, is the fair measure. Compare both at the same error, as in [Figure 21.5](#fig-21-5)b.

</div>

<div class="tbox tbox-tryit" markdown="1">
<div class="tbox-title">Try it in Python</div>

Run `figsrc/ch21_figs.py` on an EEG from `biosig.eeg()` instead of the ECG, and compare the samples per second at the same reconstruction error. `figsrc/ch21_designs_figs.py` holds the models of Sections 21.1 to 21.3: reduce the direct-digitising loop to 8 levels and watch the first integrator's swing. Then add 5 µVrms of noise to the ECG before sampling and see what happens to the level-crossing rate at small thresholds.

</div>

**Read with this chapter.** Murmann {% include cite.html keys="murmannsurvey" %} for the survey, Fredenburg and Flynn {% include cite.html keys="fredenburg2012" %} for the noise-shaping SAR, Chae, Souri and Makinwa {% include cite.html keys="chae2013" %} for the zoom ADC, Yazicioglu, Van Hoof and Puers {% include cite.html keys="yazicioglubook" %} for biopotential readout architectures, Pavan, Schreier and Temes {% include cite.html keys="schreier" %} for VCO-based quantisers in ΔΣ loops.

<div class="tbox tbox-takeaways" markdown="1">
<div class="tbox-title">Key takeaways</div>

- Direct digitisation closes a ΔΣ loop around the electrode: no gain to saturate, large artefact range, but a first stage that must be quiet and linear.
- With 300 mV of electrode offset the reference's noise appears at the input, multiplied by the ratio of offset to reference.
- VCO-based ADCs are digital first-order shaping quantisers; 3 % of curvature limits them to 43 dB at full scale, so they need a loop around them.
- A noise-shaping SAR carries its residue to the next sample: 10 bits of array give 13.3 bits in a band 16 times below Nyquist. A zoom converter lets a coarse SAR set the range of a ΔΣ converter and needs four times fewer cycles for 16 bits.
- Level-crossing sampling of an ECG gives about three times fewer samples than 500 S/s at 1 % error; it suits sparse signals and feature extraction.
- Compressive sensing saves radio energy at the price of off-chip reconstruction; sending features often saves more.
- Check new designs with the same noise, impedance, CMRR, range and energy budgets as a conventional chain.

</div>
