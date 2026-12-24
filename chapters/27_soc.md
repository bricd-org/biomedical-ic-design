---
title: 27. On-Chip Processing and System Integration
parent: "Part IV · Biosignal Processing and Systems"
nav_order: 27
permalink: /part-4/ch27/
chapter: 27
---

# <span class="chapnum">Chapter 27</span>On-Chip Processing and System Integration

On a wearable or implant, the radio usually costs more energy than the sensing; computing on chip is how you spend less of it.
{: .chapterlead }

<div class="tbox tbox-objectives" markdown="1">
<div class="tbox-title">In this chapter you will learn</div>

- place feature extraction and small machine-learning models in silicon;
- use the seizure-detection SoC of Verma et al. {% include cite.html keys="verma2010" %} as a case study;
- compress biosignal data before transmission;
- design power management with LDOs and energy harvesting;
- compare BLE, backscatter and inductive data links;
- size a BLE link for raw and feature streams: PHY, connection interval, payload, buffer and radio power;
- size a stimulator: supply voltage, charge balance and safe charge.

</div>

<div class="tbox tbox-insight" markdown="1">
<div class="tbox-title">Design question</div>

Which processing belongs on the Open-BioAFE chip, and which data must leave it?

</div>

Chapters [24]({% link chapters/24_ecg.md %})–[26]({% link chapters/26_emg.md %}) found that heartbeats, seizures and gestures can be recognised from a few numbers per window. This chapter asks what that is worth in a system, where the front-end is only one consumer among several, and adds the remaining pieces of a complete biosignal chip: power management, the data link and, briefly, stimulation ([Figure 27.1](#fig-27-1)).

<figure id="fig-27-1">
  <img src="{{ '/assets/figs/ch27_system.svg' | relative_url }}" style="width:720px" alt="System partition: electrodes, the analog front-end and converters, on-chip processing, an external radio link and phone, with power management from a battery or harvester and an optional stimulator">
  <figcaption><span class="capnum">Figure 27.1.</span> <strong>The system around the front-end.</strong> On chip, the front-end and converters feed a processing block that computes features, runs small classifiers and compresses raw data; three regulators supply the analog, converter and digital sections from a battery or harvester; an optional stimulator drives current back into the electrodes. Off chip, a radio carries the data at a cost of nanojoules per bit, which is why features (solid) rather than raw samples (dashed) should cross the link by default.</figcaption>
</figure>

## <span class="secnum">27.1</span>Feature extraction and edge ML in silicon

Every bit that leaves the chip costs energy in the radio; every operation on chip costs energy in the logic. The comparison decides the partition.

<div class="tbox tbox-example" markdown="1">
<div class="tbox-title">Worked Example 27.1 · What raw data costs in the radio</div>

Eight channels of raw samples need 64 kb/s for ECG (500 S/s, 16 bits), 33 kb/s for EEG (256 S/s, 16 bits) and 192 kb/s for EMG (2 kS/s, 12 bits); one spike channel at 30 kS/s and 12 bits needs 360 kb/s. The features of the previous chapters need 0.3 kb/s (RR intervals and rhythm flags), 0.4 kb/s (six band powers per 2 s window and channel), 2.6 kb/s (four features per channel at five windows per second) and 12.5 kb/s (spike times and 1.6 ms snippets of 48 eight-bit samples, at 30 spikes per second): **29 to 190 times less** ([Figure 27.2](#fig-27-2)a).

A Bluetooth-Low-Energy-class radio costs of the order of 5 nJ per transmitted bit, all overheads included. Raw EMG then costs 960 µW in the radio, twelve times the 80 µW of the whole eight-channel front-end; raw ECG 320 µW; the ECG, EEG and EMG features 2–13 µW ([Figure 27.2](#fig-27-2)b), and the spike times and snippets 62 µW.

</div>

The features cost little to compute. Band power is a filter, a squarer and an accumulator per band; MAV, WL, ZC and SSC are additions and comparisons; Pan–Tompkins is a few filters and a threshold. In a 130 nm process these operations cost picojoules each, and the feature path runs on the decimated, reduced-word-length data of Part IV. Small classifiers, such as a linear discriminant, a decision tree or a support-vector machine with a handful of support vectors, fit as well, especially with per-patient training done offline and only the parameters loaded on chip.

<figure id="fig-27-2">
  <img src="{{ '/assets/figs/ch27_soc.svg' | relative_url }}" style="width:720px" alt="Data rate per mode for raw samples and on-chip features, and radio power versus energy per bit for raw and feature data compared with the analog front-end power">
  <figcaption><span class="capnum">Figure 27.2.</span> <strong>Features cut the data by 29 to 190 times, and the radio power with it.</strong> (a) Data rate of eight channels of raw samples and of the on-chip features of Chapters 24–26 for each mode (spikes: one channel, times and 48-sample, 8-bit snippets). (b) Radio power against the radio's energy per transmitted bit for raw data (solid) and features (dashed), with the 80 µW of the eight-channel analog front-end; the dotted lines mark a BLE-class radio and a backscatter link. Computed in <code>figsrc/ch27_figs.py</code>; the energy-per-bit values are order-of-magnitude assumptions.</figcaption>
</figure>

## <span class="secnum">27.2</span>Case study: an EEG seizure-detection SoC

The SoC of Verma et al. {% include cite.html keys="verma2010" %} is the reference design for this partition: a chopper-stabilised instrumentation amplifier, a SAR converter and a feature processor for one EEG channel on each chip. The processor computes spectral energy features, and a central device runs the seizure detector on the features of all the worn chips rather than on raw EEG streamed to it. Reading it after Part IV, look for three numbers: the energy of the analog front-end per channel, the energy of the feature computation per channel, and the data rate the chip would need without the features. The pattern of this chapter, in which features cost far less than transmission, is what made the design worthwhile.

## <span class="secnum">27.3</span>Compression

When raw data must leave the chip, for clinical review or for training a classifier, compression reduces the cost. **Lossless** coding of the differences between successive samples, with a variable-length code such as a Huffman or Rice code, typically halves to thirds the data for ECG and EEG, because successive samples are close. **Lossy** methods, such as transform coding with wavelets, level-crossing sampling ([Chapter 21]({% link chapters/21_bioadc.md %})) or compressive sensing, go further at a controlled loss of fidelity. Spikes are compressed by detection itself, as [Chapter 26]({% link chapters/26_emg.md %}) showed. Lossless difference coding is cheap enough for any chip and should be the default for raw streams.

## <span class="secnum">27.4</span>Power management

A microvolt front-end needs a quiet supply. A low-dropout regulator (LDO) between the battery and the analog circuits suppresses the battery's and the digital circuits' noise, but adds its own: an LDO's output noise of a few tens of microvolts across the band is common, and it reaches the signal through the front-end's limited power-supply rejection. With 80 dB of PSRR, 30 µVrms becomes 3 nVrms at the input, which is harmless; with 40 dB it becomes 0.3 µVrms, a fifth of the EEG budget. Separate LDOs for the analog front-end, the converters and the digital logic, and a fully differential front-end, keep the PSRR high. Clock edges and digital switching currents must stay off the analog supply and substrate.

**What the battery does.** The supply a wearable chip sees is not quiet. A coin cell falls from 3.0 to about 2.0 V over its life and has an internal resistance of 10–20 Ω, more when cold or nearly empty. Each radio packet draws milliamperes from it, so the battery voltage dips at the packet rate, which is a few hertz to a few tens of hertz: inside the EEG band.

<div class="tbox tbox-example" markdown="1">
<div class="tbox-title">Worked Example 27.2 · A radio packet on the EEG supply</div>

A 5 mA packet across 20 Ω of battery resistance is a **100 mV** dip. Three things stand between it and the input-referred signal: the regulator, the front-end's own supply rejection of 80 dB, and nothing else.

- With 70 dB from the regulator, the dip is 32 µV on the 1.2 V rail and **3 nV** at the input.
- With the regulator short of headroom, at 27 dB, it is 4.5 mV on the rail and **0.45 µV** at the input, a third of the EEG noise budget, at a rate that looks like a rhythm.
- With 40 dB of front-end rejection and a healthy regulator, 0.32 µV.

</div>

**A regulator in SG13G2.** `labs/spice/sg13_support.py` simulates one: a 3.3 V thick-oxide PMOS pass device, an error amplifier with a 0.8 µA tail that compares a fraction of the output with the 1.0 V bandgap, and a 4.7 µF external capacitor. The reference and the amplifier's bias current are ideal here, so its numbers are the regulator's own:

- it draws **1.5 µA** itself and holds 1.2 V within 0.8 mV from 10 to 200 µA of load;
- its supply rejection at 50 Hz is 102 dB from a 3.0 V input, 70 dB from 1.8 V and only **27 dB** from 1.35 V ([Figure 27.3](#fig-27-3)a);
- a load step from 20 to 150 µA, a digital block waking up, moves the output by 0.6 mV, without ringing (86° of phase margin);
- its output noise is 16 µVrms from 0.5 to 100 Hz.

The 1.35 V case is the one to remember. The output is only 1 mV off, and it stays within 1 % down to an input of 1.30 V, so a voltmeter would call this regulator healthy. But its error amplifier has run out of headroom and lost its gain, and the rejection went with it: 63 dB at 1.6 V, 57 dB at 1.5 V, 42 dB at 1.4 V. Below 1.3 V the output simply follows the battery. A datasheet's *dropout* voltage says where the output voltage fails; the rejection fails some 0.2 V earlier, so specify the headroom for rejection. This amplifier needs 1.6 V for 60 dB, which a coin cell gives to the end of its life. A supply closer to 1.2 V calls for an amplifier with a folded output stage.

<figure id="fig-27-3">
  <img src="{{ '/assets/figs/ch27_ldo.svg' | relative_url }}" style="width:720px" alt="Supply rejection of the regulator against frequency for inputs of 3.0, 1.8 and 1.35 volts, about 102, 70 and 27 decibels at low frequency; output voltage change of 0.6 millivolts during a 4 millisecond load step">
  <figcaption><span class="capnum">Figure 27.3.</span> <strong>A regulator stops rejecting its supply before it stops regulating.</strong> (a) Supply rejection of the SG13G2 regulator at a 100 µA load for three input voltages; the dashed lines mark the mains, the chopper and the ΔΣ clock. (b) Output change for a load step from 20 to 150 µA and back, 1.8 V input. Reference and bias are ideal. Simulated with <code>labs/spice/sg13_support.py</code>, drawn by <code>figsrc/support_figs.py</code>.</figcaption>
</figure>

**Who starts first.** The bandgap of [Chapter 17]({% link chapters/17_cdac.md %}) removes only 32 dB of its own supply's ripple, so it should run from the regulated rail. But the regulator needs the bandgap to make that rail. Either a crude reference on the battery side starts the regulator, which then hands over to the bandgap, or the bandgap itself is built from thick-oxide devices and runs from the battery. Whichever you choose, simulate the whole chain through a power-up, a brown-out and a restart.

A linear regulator passes the load current straight through, so battery life follows from *current*, not power: the chip draws the same microamperes from a 3 V cell as from a 1.2 V one, and 60 % of the cell's energy at 3 V ends up as heat in the pass device. A switching converter recovers most of that, and brings back a ripple the regulator then has to remove; at 100 µA the simple solution usually wins.


Wearables run from small batteries, typically tens to hundreds of milliampere-hours. At 1.2 V and 100 µW for the whole chip, 83 µA, a 100 mAh cell lasts about 50 days. **Energy harvesting** (thermoelectric from body heat, photovoltaic, or radio-frequency power) delivers tens of microwatts at best on the body, which a feature-transmitting chip can live on and a raw-streaming one cannot.

## <span class="secnum">27.5</span>Data links

Three kinds of link dominate:

- **Active radios** such as BLE: standard, interoperable with phones, of the order of nanojoules per bit, and duty-cycled to save power at low data rates.
- **Backscatter**: the chip modulates the reflection of a carrier sent by a reader, instead of generating its own; tens to hundreds of picojoules per bit on the chip side, but the reader must be close and powered.
- **Inductive links** for implants: a coil pair carries both power and data through the skin, with data rates from tens of kilobits to megabits per second.

The link chooses itself once the data rate is known: features fit any of them; raw spikes or raw multichannel EMG need a capable, power-hungry link or a wire.

## <span class="secnum">27.6</span>Getting the data out over BLE

Bluetooth Low Energy is the link almost every wearable uses, because every phone already speaks it {% include cite.html keys="btcore,gomez2012" %}. Its cost per bit is only half the story; the other half is how a continuous stream fits a protocol built for short, infrequent messages.

**How a BLE connection moves data.** The phone (the *central*) and the sensor (the *peripheral*) meet at **connection events**, one every **connection interval** $$T_\mathrm{CI}$$, from 7.5 ms to 4 s, chosen by the central. In each event the peripheral sends some number of packets, each acknowledged before the next, and both radios then sleep until the next event. Each packet carries one link-layer payload: 27 bytes in the original specification, up to 251 bytes with **Data Length Extension**. After the L2CAP and ATT headers (7 bytes), an ATT notification carries 20 or 244 bytes of your data. The radio runs at 1 Mb/s (LE 1M PHY) or, since Bluetooth 5, at 2 Mb/s (LE 2M); the **Coded** PHY trades rate (500 or 125 kb/s) for range.

<div class="tbox tbox-keyeq" markdown="1">
<div class="tbox-title">Key equation · BLE throughput</div>

$$R = \frac{N_\mathrm{pkt}\, 8 L}{T_\mathrm{CI}}, \qquad N_\mathrm{pkt} \le \frac{T_\mathrm{CI}}{t_\mathrm{data} + t_\mathrm{IFS} + t_\mathrm{ack} + t_\mathrm{IFS}}$$

$$L$$ is the ATT payload (20 or 244 bytes), $$N_\mathrm{pkt}$$ the packets per event, $$t_\mathrm{IFS}$$ = 150 µs the gap between packets. In practice the phone also caps $$N_\mathrm{pkt}$$, often at four to seven, and sets a minimum interval, often 15 ms.

</div>

<div class="tbox tbox-example" markdown="1">
<div class="tbox-title">Worked Example 27.3 · What one BLE link can carry</div>

A 244-byte notification on an encrypted link is 265 bytes on air with preamble, access address, header, MIC and CRC: 2.12 ms at 1 Mb/s. With the two 150 µs gaps and the central's 80 µs empty acknowledgement, one packet takes 2.50 ms, so the link tops out at $$244 \times 8 / 2.50\ \text{ms} \approx$$ **780 kb/s**. At 2 Mb/s the same packet takes 1.41 ms: about **1.4 Mb/s**. Those are ceilings. With the original 20-byte payload and a phone that allows four packets every 30 ms, the same radio carries $$4 \times 20 \times 8 / 30\ \text{ms} =$$ **21 kb/s**.

</div>

**Fitting Open-BioAFE's streams.** Add about 4 % for framing (below) to the raw rates of section 27.1:

| Stream | Rate | A BLE setting that carries it |
|---|---|---|
| features: ECG, EEG, EMG | 0.35–2.7 kb/s | 1M PHY, 20-byte payload, interval 100–500 ms |
| spike times and snippets, one channel | 13 kb/s | 1M, 244-byte payload, 100 ms, 1 packet |
| raw EEG, 8 × 256 S/s × 16 b | 34 kb/s | 1M, 244-byte payload, 50 ms, 1–2 packets per event |
| raw ECG, 8 × 500 S/s × 16 b | 67 kb/s | 1M, 244-byte payload, 30 ms, 2 packets |
| raw EMG, 8 × 2 kS/s × 12 b | 200 kb/s | 2M, 244-byte payload, 15 ms, 2 packets |
| one spike channel, 30 kS/s × 12 b | 375 kb/s | 2M, 244-byte payload, 15 ms, 3 packets |
| ten spike channels | 3.7 Mb/s | does not fit: send spike times or snippets ([Chapter 26]({% link chapters/26_emg.md %})) |

**What it costs.** A useful first model of the radio's average power is $$P \approx E_b R + E_\mathrm{ev}/T_\mathrm{CI}$$: an energy per bit $$E_b$$ of a few nanojoules (about 5 nJ at 1M, nearer 3 nJ at 2M, where each bit spends half as long on air) plus a fixed cost $$E_\mathrm{ev}$$ for every event, of the order of 10 µJ for waking the radio, starting its crystal and exchanging the empty packets. Both numbers are order-of-magnitude assumptions; read your radio's power profiler for real ones. Raw ECG at a 30 ms interval then costs about 0.34 mW for the bits and 0.33 mW for the events. Stretch the interval to 100 ms, sending more packets per event, and the total falls to about 0.44 mW; send 5 kb/s of features at 500 ms and it is about 46 µW (26 µW for the bits, 20 µW for the events), about half the front-end's own 80 µW. Long intervals and full packets are the cheapest way to move the same bits.

**Buffering.** Between events the samples wait in a FIFO, in the front-end or in the radio's processor. It must hold at least $$R\,T_\mathrm{CI}$$, and in practice three to five times that, because the link layer retransmits a lost packet at the next event and the phone sometimes skips events: raw EMG at 15 ms needs about 1.5 kB.

**Framing, loss and time.** Open-BioAFE's SPI port and its data-ready line (the specification at the end of this chapter) feed a BLE system-on-chip, which reads each frame and packs whole frames into notifications. Give every notification a small header: a sequence number, so that a gap shows a lost packet, and the converter's sample counter, so that the receiver places the samples in time by the chip's own clock, not by when the packet arrived. For raw ECG, an 8-byte header and 14 frames of 8 channels × 16 bits make a 232-byte notification, 3.4 % of overhead. BLE's link layer already retransmits until each packet is acknowledged, so data is lost only when the connection drops or a FIFO overflows; the sequence numbers make either visible.

**Two devices, one time base.** Two sensors, one on each ear or one on each arm, have independent clocks. Even 50 ppm apart, two 500 S/s streams slip by one sample every 40 seconds. Timestamps by sample counter, realigned at regular sync points, fix that in software; Bluetooth 5.2's isochronous channels, built for LE Audio, give both devices common anchor points; and two devices wired together can simply share one clock.

{::nomarkdown}
{% include demos/ble.html %}
{:/}

## <span class="secnum">27.7</span>Stimulation

Closed-loop devices, such as responsive neurostimulators and functional electrical stimulation, also *deliver* current through electrodes ([Chapter 33]({% link chapters/33_closedloop.md %})). A stimulator is a current-steering DAC that drives **biphasic** pulses: a cathodic phase that excites the tissue and an anodic phase that takes the charge back. Current rather than voltage, because the electrode's impedance changes with time and the tissue responds to charge. Three questions size it.

**How much voltage does it need?** The current flows through the access resistance $$R_\mathrm{S}$$ of electrode and tissue and charges the electrode's double-layer capacitance $$C_\mathrm{dl}$$ ([Figure 27.4](#fig-27-4)a):

<div class="tbox tbox-keyeq" markdown="1">
<div class="tbox-title">Key equation · Electrode voltage and leftover charge of a stimulation pulse</div>

$$
V_\mathrm{pk} = I R_\mathrm{S} + \frac{I\,t_\mathrm{p}}{C_\mathrm{dl}}, \qquad \Delta V_\mathrm{res} = \varepsilon\,\frac{I\,t_\mathrm{p}}{C_\mathrm{dl}}, \qquad I_\mathrm{net} = \varepsilon\,I\,t_\mathrm{p}\,f
$$

</div>

$$t_\mathrm{p}$$ is the length of each phase, $$f$$ the pulse rate and $$\varepsilon$$ the relative mismatch between the two phases.

<div class="tbox tbox-example" markdown="1">
<div class="tbox-title">Worked Example 27.4 · 1 mA, 100 µs, 130 pulses per second</div>

`figsrc/ch27_stim_figs.py` models a 6 mm² platinum contact as 1 kΩ in series with 1 µF.

**Voltage.** The access resistance takes 1.0 V and the double layer 0.1 V, so the electrode needs **1.1 V** in each direction. Add about 0.2 V for each current source and a 1.2 V supply is already too small. With 3.3 V devices the same electrode takes up to about 2.6 mA; a 3 kΩ electrode, only 1 mA. This is why stimulators live on their own high-voltage supply.

**Charge balance.** Two current sources matched to 1 % leave 1 nC after every pulse. That sounds harmless, but at 130 pulses per second it is a direct current of **130 nA**, and 1 mV per pulse adds up to 1.3 V after ten seconds. Shorting the electrode between pulses through a 1 kΩ switch discharges it with a time constant of 2 ms, and the voltage left after a pulse stays at 1 mV ([Figure 27.4](#fig-27-4)b).

**Tissue.** The pulse carries 0.1 µC per phase, 1.7 µC/cm² on this contact.

</div>

<figure id="fig-27-4">
  <img src="{{ '/assets/figs/ch27_stim.svg' | relative_url }}" style="width:720px" alt="Electrode voltage during a biphasic pulse: a step of one volt from the access resistance plus a ramp of a tenth of a volt from the double layer; the voltage left after each pulse grows past one volt in ten seconds without shorting and stays at one millivolt with shorting">
  <figcaption><span class="capnum">Figure 27.4.</span> <strong>One per cent of mismatch is enough to polarise an electrode in seconds.</strong> (a) Voltage of a 1 kΩ, 1 µF electrode during a 1 mA, 100 µs biphasic pulse, with the part across the double layer. (b) Voltage left after each pulse at 130 pulses per second when the two phases differ by 1 %, with and without shorting the electrode between pulses. The model has no Faradaic path, so it shows the charge the circuit leaves, not the reactions that would then carry it away. Computed in <code>figsrc/ch27_stim_figs.py</code>.</figcaption>
</figure>

**What keeps it safe?** Charge left on the electrode drives electrochemical reactions that corrode the metal and damage tissue {% include cite.html keys="merrill2005" %}. Designs therefore keep several barriers, because each can fail: matched or calibrated current sources; shorting between pulses; and a **blocking capacitor** in series with each electrode, which makes a sustained direct current impossible even if a transistor fails short. The capacitor must be large, 1 µF here for another 0.1 V of swing, so it is an external part. A chip without one has to detect the fault instead.

Charge per phase has two limits of its own, one for the metal and one for the tissue. *The metal:* with 0.2 ms pulses platinum delivers 50 to 150 µC/cm² of its geometric area before it starts to split water {% include cite.html keys="rose1990" %}. *The tissue:* for large electrodes, damage is commonly screened with Shannon's rule, $$\log_{10}D + \log_{10}Q < k$$, with the density $$D$$ in µC/cm² per phase and the charge $$Q$$ in µC per phase {% include cite.html keys="shannon1992" %}. A limit of $$k = 1.5$$ is the cautious choice; in the data behind the rule, damage appears from about 1.85. The contact above, at 1.7 µC/cm² and a score of −0.8, is far below both limits.

**Do not use Shannon's rule for microelectrodes.** A 2000 µm² contact delivering 4 nC per phase scores −0.1 and seems just as safe. But 4 nC per phase is about where penetrating microelectrodes begin to damage tissue {% include cite.html keys="cogan2016" %}, and at 200 µC/cm² the contact also exceeds what platinum can deliver. Pulse rate and duty cycle matter too, and the rule contains neither. Treat all these figures as a first screening, and take the limits of a real stimulator from studies of its own electrode, tissue and pulse pattern.

**What does the recording channel see?** A volt at the stimulating contact appears as millivolts to hundreds of millivolts at its neighbours, against microvolts of signal. An amplifier with a gain of 100 clips, and its servo loop starts integrating the artefact. Direct-digitising front-ends ([Chapter 21]({% link chapters/21_bioadc.md %})) have the range to ride through it; a conventional chain disconnects or shorts its input during the pulse, freezes the servo loop, and uses the fast-settle mode of [Chapter 10]({% link chapters/10_dsl.md %}) afterwards, which costs about 26 ms per stimulus ([Chapter 33]({% link chapters/33_closedloop.md %})). Both the stimulator and the recorder must be clocked from the same reference, so that the blanking falls exactly on the pulse. Sarpeshkar {% include cite.html keys="sarpeshkar" %} treats both the energy-efficient electronics and the systems around them.

<div class="tbox tbox-insight" markdown="1">
<div class="tbox-title">What this means for your design</div>

Compute the features on chip and send them, with raw data only on demand and losslessly compressed: at nanojoules per radio bit, raw multichannel data costs ten times the front-end, features a small fraction of it. Give the analog front-end its own quiet LDO and keep its PSRR high. Choose the link from the data rate, not the other way round. Specify the regulator's headroom for supply rejection, not for output voltage: here 0.4 V, not 0.1 V. If the device stimulates, design charge balance in from the start, with more than one barrier.

</div>

<div class="tbox tbox-specnote" markdown="1">
<div class="tbox-title">Open-BioAFE target</div>

On chip: decimation, the feature paths of [Chapters 24–26]({% link chapters/24_ecg.md %}) (RR intervals, band powers, EMG features, spike times) and lossless difference coding for raw streams. Out: an SPI interface to an external BLE or backscatter radio, features by default (0.3–12.5 kb/s), raw data on demand, each with its signal-quality record (about 0.35 kb/s, [Chapter 31]({% link chapters/31_quality.md %})). Separate analog, converter and digital LDOs (about 1.5 µA each, ≥ 60 dB of rejection at 50 Hz down to 1.6 V); front-end PSRR ≥ 80 dB. No stimulator in the first revision.

</div>

<div class="tbox tbox-pitfall" markdown="1">
<div class="tbox-title">Common pitfall</div>

Quoting a microwatt front-end and leaving out the radio. A wearable's battery life is set by the whole system, and with raw streaming the radio usually dominates by an order of magnitude. Budget the link with the front-end from the first page ([Chapter 29]({% link chapters/29_arch.md %})).

</div>

<div class="tbox tbox-tryit" markdown="1">
<div class="tbox-title">Try it in Python</div>

Add a lossless Rice coder to `figsrc/ch27_figs.py` and measure its compression ratio on `biosig.ecg()` and `biosig.eeg()` samples quantised to 16 bits; then recompute the raw-data radio power with the compressed rate.

</div>

**Read with this chapter.** Verma et al. {% include cite.html keys="verma2010" %}, Sarpeshkar {% include cite.html keys="sarpeshkar" %} (ultra-low-power bioelectronics).

<div class="tbox tbox-takeaways" markdown="1">
<div class="tbox-title">Key takeaways</div>

- On-chip features cut the data by 29 to 190 times (spikes, EMG, EEG, ECG).
- At about 5 nJ per radio bit, raw EMG from eight channels costs 960 µW, twelve times the front-end; features cost 2–13 µW.
- Lossless difference coding halves to thirds raw ECG and EEG; spikes are compressed by detection.
- The front-end needs its own LDO and high PSRR: 80 dB turns 30 µV of supply noise into 3 nV.
- Links: BLE (nanojoules per bit), backscatter (tens of picojoules), inductive for implants; the data rate chooses.
- BLE carries about 780 kb/s at 1M and 1.4 Mb/s at 2M at best, tens of kb/s on default settings; raw ECG, EEG and EMG fit with long payloads, many-channel spikes do not. Long intervals and full packets save power; timestamp every packet with the sample counter.
- A regulator loses its supply rejection (102 dB at 3.0 V, 27 dB at 1.35 V) well before its output voltage fails; give it headroom for rejection.
- Stimulators must be charge-balanced: 1 % mismatch at 1 mA, 100 µs and 130 Hz is 130 nA of direct current, so short the electrode between pulses and add a blocking capacitor. The recording front-end must survive the artefact.

</div>
