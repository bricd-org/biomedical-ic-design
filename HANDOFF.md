# HANDOFF — Open-BioAFE Tutorial (pick up here)

Last updated: 24 November 2026. **Live and complete** (Pages redeploys on every push to `main`; last push 24 Nov, Part VI deepened):
https://www.thebricd.org/biomedical-ic-design/

**24 Nov 2026, end of the first release.** Part VI (Ch 31–33) was deepened to the Part I–IV standard (section 2h), the
site was checked and pushed, and the user then **deleted the local clone to save disk space**. The tag `v0.1`
already existed (annotated, 15 Nov, on `f750250`, the chapters 1–31 state) and was left as it is; the
finished state is tagged **`v0.2`** (on `2e99064`; the next commit changed the site's version labels to v0.2). To work on it
again: `git clone git@github.com:bricd-org/biomedical-ic-design.git` (SSH; HTTPS has no credentials), then rebuild
what is git-ignored as section 6 says (`.venv`, PhysioNet downloads in `data/`, ngspice working files in
`labs/spice/char/`, lab outputs). Nothing in those folders was unique: every result is in the chapters and in
`figsrc/data/`.

**Where things stand, in one paragraph.** Every page is written: preface, 33 chapters in six parts, the
Hands-On Labs section (15 labs with scripts plus a capstone), the Interactive Demos page (17 demos, each
with *Three things to try* and a *Check yourself* question), appendices A–E and 70 references, in the
Monitor colour theme with a cover on the home page. The last full-site crawl (19 Nov) found 66 pages, 1,658 links,
1,246 equations and 100 images, all clean. **What is left is polish, not writing:** the items in section 4
"Now". The demo/chapter mismatches of section 2f were fixed and pushed on 23 Nov (`abde58f`), and Ch 27's spike-snippet budget was aligned with Ch 26 on 24 Nov. Ch 30 was deepened on 24 Nov (section 2g); its
Monte Carlo found that the PDK's mismatch coefficients are per device, and Ch 5/9/16 were corrected. Read section 3 (decisions) and
section 5 (conventions) before editing anything.

History, newest first: 19 Nov Interactive Demos page, demo quizzes, `BD.eng` fix, `spikes()` noise fix,
"written" badges removed from the home page (section 2f); 18 Nov labs moved to their own section and
Part VI renumbered to Ch 31–33 (2e), Part IV deepened (2d), Ch 3 diagrams (2c); 16 Nov BLE section and
Part VI (2b); 14 Nov all chapters 1–30, appendices, 22 diagrams and all labs written; 12 Nov outline
review against lecture material (2a). On 10 November the tutorial was switched from a LaTeX book (with a
generated website) to **a website written directly in Markdown**. There is no LaTeX book and no PDF any
more; `book/` and `tools/build_site.py` were removed.

Section 2's table and sections 2a–2e are a dated record: chapter numbers there are the numbers *of that
day* (Part VI was Ch 32–34 and the labs were Ch 31 before 18 Nov).

## 1. The goal

Build a course website like the Open-SERDES tutorial (live at https://www.thebricd.org/serdes-tutorial/),
following the curriculum document *"Biomedical IC Design Tutorial — Curriculum & Labs"*
(10 Nov 2026). That PDF has since been moved; everything needed from it is captured in this file
(section 8) and in the outline chapters. Unlike Open-SERDES, **no LaTeX book or PDF**.

- Title: **Open-BioAFE: Designing a Biopotential Acquisition Chip from Scratch**
- 6 parts, 33 chapters, a Hands-On Labs section (15 labs + capstone), 17 interactive demos, appendices
  A–E (the curriculum had 5 parts and 31 chapters; Part VI was added 16 Nov and the labs chapter became
  a section 18 Nov). One reference chip: 8-channel ECG/EEG/EMG front-end + 12-bit async SAR +
  2nd-order incremental ΔΣ in IHP SG13G2.
- Formula per concept (same as SerDes): short derivation → worked example with the project's real
  numbers → *what this means for your design* box.
- Optional content source: https://www.skillsurf.org/art_of_aicd/ — cross-link its Part II
  (transistor, gm/ID) from Ch 5 rather than repeating it.

**Scope of the first release:** was "the full outline + Part I, then pause"; it grew into the whole
tutorial, which is now live. The user works directly on `main`.

## 2. Where we stopped

| Item | State |
|---|---|
| Site (Jekyll 4.4 + just-the-docs 0.10.1, BRICD theme, dark mode, KaTeX) | done; builds cleanly |
| Home page `index.md` (cover `assets/images/cover.svg`/`.png`, key numbers, signal chain, part cards) | done; the cards' "written" status badges were removed 19 Nov (user's request) |
| Interactive Demos `demos.md` (`/demos/`, nav 1.5) | **done** (19 Nov 2026): 17 demos with things to try and a quiz each; section 2f |
| Part VI · Wearable Systems, Ch 31–33 (`31_quality.md`, `32_ear.md`, `33_closedloop.md`) | **written** (16 Nov 2026, as Ch 32–34; renumbered 18 Nov); **deepened 24 Nov** (section 2h): 3–4 worked examples, 1–3 key equations and two figures each; no NeurEar details (user's rule) |
| Preface `preface.md` (incl. reading-paths figure `assets/figs/reading-paths.svg`) | **written** |
| Ch 1–4 (Part I) | **written** (11 Nov 2026): full text, 15 figures (incl. diagrams `ch03_electrode_model.svg`, `ch04_mains_coupling.svg`), 5 tables, worked examples; every number checked against `biosig.py` |
| Ch 13 | **written** (12 Nov 2026): aliasing of mains harmonics (250 Hz → 6 Hz at 256 S/s), anti-alias order (8th at 500 S/s vs 3rd at 2 kS/s), quantisation model and its failures, dither, oversampling, jitter, Table 13.1 (rate and bits per mode); 3 figures from `figsrc/ch13_figs.py` |
| Ch 14 | **written** (13 Nov 2026): spectral metrics, coherent sampling, DNL/INL by ramp histogram; behavioural 12-b SAR with 1 % unit mismatch (SNDR 69.5 dB, DNL −0.42…+1.45, σ_u < 0.26 % needed); Walden/Schreier FoM (SAR ≈ 41 nW/ch at 10 fJ/step; ΔΣ 3.0 µW/ch at 175 dB, 0.95 µW at 180 dB); kT/C (0.58 pF 12 b, 150 pF 16 b, 1.2 pF at OSR 128); thermal bound 8kT·SNR ≈ FoM_S 192 dB; Table 14.1 kept; 2 figures from `figsrc/ch14_figs.py` |
| Ch 19 | **written** (13 Nov 2026): NTF/STF, linear-model SQNR vs simulation (1-bit 2nd order at OSR 128: 100.2 dB formula FS, 84.9 dB simulated at −6 dBFS; effective quantiser gain ≈ 0.63), Table 19.1 (SQNR vs order 1–4 and OSR 16–256), Lee criterion and max stable amplitude, idle tones (DC 0.002 → lines at 38/77/115 Hz at 38.4 kHz), NTF synthesis (Legendre zeros, Butterworth poles, H∞ = 1.5), incremental: 2nd order M = 1024 → 16.5 b worst case (was 16.6; corrected 14 Nov, error 1.04e-5), 512 kHz at 500 S/s vs free-running 3rd order OSR 128 at 38.4 kHz; 3 figures from `figsrc/ch19_figs.py` (~70 s to run) |
| Ch 5 | **written** (13 Nov 2026, title kept "Devices for Microwatt Design"): IC/EKV, gm/ID from SG13G2 sims (n ≈ 1.22, ceiling 31.7 V⁻¹, I_spec ≈ 0.78 µA/□ NMOS, 0.20 µA/□ PMOS), thermal noise 18.5 nV/√Hz at 1 µA (PMOS floor ~40 % above 2nkT/gm in the models), flicker K = 1.6e-10 (NMOS) / 5.4e-10 (PMOS) V²µm² — **NMOS quieter in these models**; unchopped pair needs ~1800 µm²/device (NMOS) for 1 µVrms; HBT npn13G2 gm/IC 37.7, β ≈ 680, e_n 15.1 nV/√Hz flat, base shot noise beats MOS only below ~6 MΩ, r_π 18 MΩ; Pelgrom from PDK mismatch libs: **per device** σ(VT) 3.9/2.2 mV·µm, β 0.5/0.33 %·µm, so pair A_VT 5.5/3.1 mV·µm, A_β 0.71/0.47 %·µm (corrected 24 Nov, section 2g); MIM 1 %·µm per capacitor, HBT IS 3.8 %; 3 figures from `figsrc/ch05_figs.py` |
| Ch 6 | **written** (13 Nov 2026): noise sources (MOS weak-inversion channel noise = shot noise, 2nkT/gm), noise bandwidth (π/2, 1.11, ln fH/fL), chopped vs unchopped pair (0.26–0.33 vs ~1.0 µVrms), e_n/i_n with source; NEF/PEF with the **bandwidth convention made explicit** (brick-wall band: I_tot = NEF²·4kT·U_T·B_n/V², 4kTU_T·99.5 Hz = 4.26e-20 A·V²); limits: BJT pair √2, weak-inversion MOS pair √2·n = 1.73 (SG13G2 sim 1.72–2.05), current reuse → n; EEG target costs 60–840 nA; first stage 2 µA at NEF 3 → 0.44 µVrms; 2 figures from `figsrc/ch06_figs.py`. (The old outline's "single BJT NEF = 1" claim was dropped: with Steyaert's definition a single BJT gives 1/√2.) |
| Ch 7 | **written** (13 Nov 2026): 3-op-amp IA (first stage multiplies CMRR; 0.1 % resistors: worst 54 dB, MC median 67.7 dB; ±300 mV at 1.2 V limits DC-coupled G1 to 1.5), current-feedback IA (no resistor matching, tens-of-mV input range), CCIA (G = Cin/Cfb, offset blocked; **SG13G2 MIM = 1.5 fF/µm²**, 20 pF = 13 300 µm²; unchopped CMRR from MIM matching 78 dB 1σ / 69 dB 3σ → chopping needed), RC-mismatch CMRR falls 20 dB/dec, effective CMRR needs Zcm (Ch 4: ~1.9 GΩ) or RLD; choice: chopped CCIA, Cin 20 pF, Cfb 200 fF; 2 figures from `figsrc/ch07_figs.py` |
| Ch 8 | **written** (13 Nov 2026): Harrison LNA (A_M = 20 pF/200 fF = 40 dB; f_H = gm/(2πA_M C_L) = 24 kHz at 2 pF, 4.8 kHz at 10 pF); **pseudo-resistors simulated** (`labs/spice/sg13_lna.py`, gmin 1e-15 — default gmin caps at 2/gmin!): thin-oxide 1 pair 2e11 Ω (4.1 Hz), 4 pairs 7.6e11 (1.05 Hz), thick-oxide pair 5.6e13 Ω (0.014 Hz 27 °C, 0.032 Hz 37 °C, 1.0 Hz 85 °C); Cgg ≈ 2.2 fF/µm²; capacitive noise gain: unchopped optimum 6200 µm²/0.98 µVrms (C1 20 pF), chopped 0.27–0.29 µVrms with 100–1000 µm²; EMG mode C2 → 2 pF; LNA wideband noise ~5 µVrms must be filtered before sampling; 2 figures from `figsrc/ch08_figs.py` |
| Ch 9 | **written** (13 Nov 2026): chopping as modulation (baseband ≈ S_white(1 + 0.85 f_c/f_ch)); 1000 µm² NMOS pair corner 460 Hz → 0.273 µVrms at 4 kHz (100 µm²: corner 4.6 kHz, 0.367 µV at 4 kHz); ripple = offset × DC gain (±55 mV for 100 µm², 0.55 mV σ, at a DC gain of 100; about the offset itself in the Ch 10 circuit, whose 10 GΩ resistors hold the DC gain at one, as Lab 5 measures; corrected 22 Dec); residual offset 2·f_ch·Δq·R_s (1 fC, 4 kHz: 0.4 µV wet, 8 µV dry); RRL (senses after the output chopper; Yazicioglu 2007 is an AC-coupled chopped IA with a spike filter, not an RRL); auto-zero folding ~2f_n/f_s; Zin = 1/(2 f_ch C_in) = 6.25 MΩ at 4 kHz with 20 pF; **choice f_ch = 4 kHz, input devices 1000 µm²**; 2 figures from `figsrc/ch09_figs.py` |
| Ch 10 | **written** (13 Nov 2026): chopped Zin 1/(2 f_ch C_in) = 6.25 MΩ flat vs unchopped 2/(jωC_in); pads 5 pF = 640 MΩ@50 Hz/32 MΩ@1 kHz; PF boosting Z/ε (dry needs ε < 6 %; 3 % → 208 MΩ@10 Hz); **input chopper defeats CCIA DC blocking → DSL required**: C_DSL ≥ (V_off/V_DSL)·C_in → 12 pF (1.2 V, noise gain 1.72) or **4 pF with a 3.3 V integrator (noise gain 1.32, chosen)**; f_HP = (C_DSL/C_fb)/(2πτ) → τ = 6.4 s for 0.5 Hz; DSL integrator output sampled by SAR as electrode-offset monitor; chopped LNA noise ≈ 0.36 µVrms; 1 figure from `figsrc/ch10_figs.py` |
| Ch 11 | **written** (13 Nov 2026): Gm-C (100 Hz on 10 pF = 6.3 nS = 0.25 nA; 0.5 Hz = 1.3 pA ≈ leakage → sub-Hz corner by the DSL), Gm-C noise ξkT/C (41 µVrms on 10 pF → filters after gain), SC corner (C2/C1 = 6.4 for 100 Hz at 4 kHz); **gain plan Table 11.1** (ADC range ±0.5 V diff.: ECG 100×1, EEG 100×8, EMG 10×8, spikes 100×8); anti-alias: SAR EMG 2 kS/s → 4th-order Butterworth at 600 Hz (32 dB at 1.5 kHz), chopper ripple 4 kHz = 2·f_s aliases to DC (−66 dB); ΔΣ 512 kHz → one pole, 4 kHz in sinc notch (8 × 500 S/s); mains notch digital (Ch 23); 1 figure from `figsrc/ch11_figs.py` |
| Ch 12 | **written** (13 Nov 2026): RLD divides CM by 1+A → CMRR test needs Zcm 11.4 MΩ at A = 100 (vs 1.15 GΩ); boosted 200 MΩ front-end leaves 0.06 mVpp (24 dB margin); RLD stability with C_body 200 pF and safety resistor R_o (≥ 120 kΩ for 10 µA at 1.2 V; **150 kΩ → 53° PM at 5 kHz crossover**, 45° at 300 pF); CMFB; lead-off DC (nA) / AC (→ Ch 28); ESD (sg13g2_esd, series R noise 0.13 µV for 5 kΩ), RF filter matching; 12.5 shielding/guarding/active electrodes kept (`#shielding`); anchor `#lead-off-detection`; 1 figure `figsrc/ch12_figs.py` |
| Ch 15 | **written** (13 Nov 2026): SAR range ±0.5 V diff → LSB 244 µV; kT/C diff C ≥ 24kT/Δ² = 1.7 pF/side; settling trivial (boot NMOS 1.5–2 kΩ, τ 8 ns on 4 pF); **SG13G2 switch sims** (`labs/spice/sg13_switch.py`): NMOS 0.5/0.13 off above ~0.8 V, TG peak 11 kΩ, Cgg 0.98 fF → ~0.9 fC injection (1.8 LSB on 1 pF); off leakage 6.5/10.8/95 pA at 27/37/85 °C, 2 stacked 2.0/3.3/30 pA → **4 pF/side, stacked off devices** (0.17 LSB droop in 50 µs at 37 °C); 1 figure `figsrc/ch15_figs.py` |
| Ch 16 | **written** (13 Nov 2026): dynamic comparators chosen; SAR comparator offset = static converter offset (4 µm² NMOS pair 2.8 mV σ, corrected 24 Nov) → calibrate; **integrating-comparator noise σ = √2·nU_T√(q/Q_int)** (weak inversion; the factor was 2 until 22 Dec): LSB/4 at 12 b → 86 fC/device, C_L 171 fF, ~0.5 pJ/decision (0.57 pJ in Lab 7; 10 b: 31 fJ); low-noise mode only for last bits (~4.6 pJ/conversion); kickback 1 fF×1.2 V/4 pF = 0.3 mV; metastability negligible (3.7 ns for 1e-9 at τ 200 ps vs 4.8 µs per bit); 1 figure `figsrc/ch16_figs.py` |
| Ch 17 | **written** (13 Nov 2026): CDAC energy by charge conservation (`figsrc/ch17_figs.py` `energy()`): 10 b conventional 1193 / monotonic 256 (matches the quoted 255.5) / Vcm 213 C_uV²; 12 b 4777/1024/853 → 0.84 pJ per conversion with 0.98 fF units (Vcm); 12-b MIM matching needs 22 fF units = 91 pF/side vs kT/C 1.7–4 pF → small array (σ_DNL,mid 0.79 LSB) + redundancy/calibration (Ch 18); MIM vs MOM, common centroid; reference: on-chip 4 µA buffer would cost ~300 pJ/conversion → **off-chip 1 µF on a reference pin** (2 µV droop, 13 nA average buffer current); 1 figure |
| Ch 18 | **written** (13 Nov 2026): binary search, sync vs async (async chosen, burst + sleep), Verilog SAR core; behavioural MC (`figsrc/ch18_figs.py`) with 0.98 fF units σ_u 1.24 %: binary 11.3 b uncal / 11.5 cal, radix-1.8 14 cycles 11.2 uncal / 11.5 cal, at a true LSB/4 of comparator noise (redundancy: gap-free for every die + noisy early decisions); energy ≈ 7.4 pJ/conversion (comparator 4.55, logic 1.5 est., CDAC 0.84, sampler 0.5 est.) → 3.6 fJ/step, 0.12 µW for 8 ch at 16 kS/s; case study Verma 2010 (one EEG channel per chip, sends feature vectors); 1 figure |
| Ch 20 | **written** (13 Nov 2026): SC integrators; C_s ≥ 16kT/(3Mσ²) = 1.1 pF (CoI ramp averages noise by 3M/4); OTA settles only to 1 % (1-bit loop) → GBW 1.2 MHz, ~1 µA; integrator swings (a1 = a2 = 0.5, ±0.8): |x1| 1.7, |x2| 2.25 × ref → a2 = 0.25; CT vs DT, ELD; one modulator per channel; **CoI decimator has no exact notches: −28 dB at 4 kHz, 0.9 dB droop at 150 Hz** (Ch 11 corrected: ripple → DC via synchronous clocks + 28 dB); Table 20.1 ≈ 1.9 µW/ch; 1 figure `figsrc/ch20_figs.py` |
| Ch 21 | **written** (13 Nov 2026): direct digitisation (range vs noise), VCO ADCs, **level-crossing ECG sim** (`figsrc/ch21_figs.py`: δ 27 µV → 156 S/s, 9.5 µVrms ≈ 1 % of R; δ 7.6 µV → 562 S/s), compressive sensing, reading ISSCC designs with the tutorial's budgets; Open-BioAFE keeps the classic partition; 1 figure |
| Ch 22 | **written** (13 Nov 2026): coherent sampling and windows (leakage figure), processing gain (4096-pt 12-b floor ≈ −107 dBc/bin), aliased harmonics, sine-histogram DNL with arcsine correction (2^20 samples → 160 hits/code → 0.07–0.08 LSB error vs ramp), ~2.6 M samples for 0.05 LSB, models vs transistors, returned-die test plan; 1 figure `figsrc/ch22_figs.py` |
| Ch 23 | **written** (13 Nov 2026): sample rates per application; ST distortion (0.15 mV ST: causal 0.5 Hz HP → 0.107 mV, zero-phase 0.131, causal 0.05 Hz 0.146); baseline (spline/median), adaptive & comb notch; wavelets; **fixed point: 4th-order 0.5 Hz HP at 500 S/s — direct form unstable ≤ 30 bits, SOS 71 dB at 26 bits** → decimate first / leave sub-Hz HP to the analog DSL; 1 figure `figsrc/ch23_figs.py` |
| Ch 24 | **written** (13 Nov 2026): Pan–Tompkins (compact version in `figsrc/ch24_figs.py`), HRV, beat classification (patient-independent), NSTDB; **behavioural sweep on synthetic ECG: Se = PPV = 100 % with ≥ 5 bits over ±5 mV and ≤ 100 µVrms noise; 98.6–100 % at 200 µVrms; 4 bits 85–96 %** → spec set by EEG/morphology, monitoring mode could be far cheaper (Ch 29); 1 figure |
| Ch 25 | **written** (13 Nov 2026): band power & spectral features, artefacts (ICA offline, flag on chip), seizure detection on synthetic EEG (`figsrc/ch25_figs.py`, 3 rhythmic 60 µV discharges, 2 s windows, EEG range ±0.625 mV): **line length fails (= 75 % trivial), theta power 99 % at 6–7 bits even with 15 µVrms noise**; SSVEP & motor imagery; 1 figure |
| Ch 26 | **written** (13 Nov 2026): EMG envelope & MAV/WL/ZC/SSC; synthetic 8-ch 5-gesture LDA (`figsrc/ch26_figs.py`): 100 % with ≥ 5 bits over ±5 mV at 500–2000 S/s, 4 bits 98–99.5 %, 3 bits 57–66 % (synthetic = easy; NinaPro harder, depends on channels/placement); NEO spike detector; spike sorting off-implant, send spike times/snippets (3 Mb/s raw for 10 ch); 1 figure |
| Ch 27 | **written** (14 Nov 2026): data rates raw vs features (8 ch: ECG 64 vs 0.34 kb/s, EEG 33 vs 0.38, EMG 192 vs 2.6, 1 spike ch 360 vs 12.5 with 48 × 8-bit snippets → 29–190×; aligned with Ch 26 on 24 Nov); radio at ~5 nJ/b: raw EMG 960 µW (12× the 80 µW AFE), features 2–13 µW; Verma 2010 qualitative; compression; LDO/PSRR (80 dB: 30 µV → 3 nV); BLE/backscatter/inductive; stimulation & charge balance; spec: features out over SPI, raw on demand; 1 figure `figsrc/ch27_figs.py` (energy/bit values are order-of-magnitude assumptions) |
| Ch 28 | **written** (14 Nov 2026): applications; Cole model (example R0 60, R∞ 30, fc 30 kHz, α 0.7 → 42 Ω −12° at 50 kHz); bipolar adds 2Z_e (≈2 kΩ wet, 10 kΩ dry at 50 kHz) → tetrapolar; excitation options; CF limit 500 µA at 50 kHz; IQ demod, resolution 50 nV/√Hz·√10 Hz/I → 16 mΩ at 10 µA, 3.2 mΩ at 50 µA; square-wave demod odd harmonics; ECG+Z frequency separation; impedance-aware mode spec; 1 figure `figsrc/ch28_figs.py` |
| Ch 29 | **written** (14 Nov 2026): noise budget 0.51 µVrms wet / 1.26 dry (electrodes 91 % of dry noise power); CMRR test 0.06 mVpp (24 dB margin), Z_cm need ≈ 12 MΩ with RLD; power 6.8 µW/ch ECG/EEG, 4.9 EMG; ~1.7 mm² core; Table 29.1 spec vs designed; bioZ channel ~5 µW; floorplan; budgets live in `figsrc/ch29_figs.py` (NOISE/POWER tables). **Table 1.2 Z_cm row updated; Ch 3 and Ch 4 sentences aligned**. 14 Nov (user asked for diagrams like SerDes Ch 14): 7 figures now — 29.1 chip, **29.2 level diagram** (`level_diagram()` in `ch29_figs.py` → `ch29_levels.svg`: all modes ≈ 0.4 V at the converter, EEG 6 dB headroom, noise 39 dB above 16-b quantisation), 29.3 budgets, **29.4 clock plan + 2 ms timing** (`ch29_clocks.svg`, new section 29.6 One clock: 1.024 MHz ÷2 → 512 kHz ΔΣ, ÷1024 → 500 S/s, ÷256 → 4 kHz chopper, ÷64 → 16 kHz SAR, ÷5 ÷4 → 51.2 kHz bioZ I/Q), **29.5 floorplan** (core to scale 1.6 × 1.06 mm; `figsrc/ch29_floorplan_svg.py`), **29.6 test chip** (`ch29_testchip.svg`, new section 29.8 Test chip and package) and **29.7 QFN-40 pinout** (6 × 6 mm, inputs round the top-left corner, digital bottom-right; `figsrc/ch29_package_svg.py`). Sections now 29.1–29.8 |
| Ch 30 | **written** (14 Nov 2026): Table 30.1 tool set (Xschem, ngspice/Xyce, Python, Verilog/Icarus/Verilator, Yosys/OpenROAD, KLayout, JKU template); `.spiceinit` OSDI + corner lib + subcircuits; gmin/abstol/time-varying traps from this tutorial; XSPICE+Verilator co-sim; corners (tt/ss/ff/sf/fs, ±10 % supply, 0–45 °C use, −20–85 °C qual) + mismatch MC; DRC/LVS/PEX; tape-out checklist. **Deepened 24 Nov (section 2g):** WE 30.1 gmin sweep, WE 30.2 corners, WE 30.3 Monte Carlo, key equation (MC uncertainty), Fig 30.1 from `labs/spice/sg13_flow.py` + `figsrc/ch30_figs.py`. **All outline chapters 1–30 are now written. Next: Step 2 (Ch 31 labs), Step 3 (lab scripts), appendices** |
| Labs (was Ch 31 `chapters/31_labs.md`; since 18 Nov `labs.md` + `labs/labNN_*.md`, section 2e) | **written** (14 Nov 2026): set-up, all 15 labs with expected results (Labs 1, 11, 12 also on real PhysioNet data), capstone; anchors `#lab-1`…`#lab-15`, `#setup`, `#capstone` |
| Appendices | **written** (14 Nov 2026): `appendices/` A formula sheet (generated by `tools/build_formula_sheet.py` from the 42 key-equation boxes; rerun after changing one), B reference tables (signals, electrodes, SG13G2 data, IEC limits, design numbers, constants), C design-review checklists, D glossary, E further reading (`_includes/reflist.html` prints full entries); menu: Appendices nav 8, References 9 (see section 3) |
| `references.md` + `_data/references.yml` (68 entries; newest `hrvtaskforce1996`, `welch1967`, `hudgins1993`, `englehart2003`, `mukhopadhyay1998`, `choi2006`, `quiroga2004`) | done |
| `labs/python/biosig.py` (shared model) | done, tested; converter helpers added 12 Nov: `quantize`, `sqnr_ideal_db`, `enob`, `alias_freq`, `butter_atten_db`, `sqnr_os_db(N, osr, L)`, `jitter_snr_db`, `coherent_tone`, `tone_metrics` (SNDR/SNR/THD/SFDR, optional in-band limit); 13 Nov: `cdac_weights`, `sar_convert`, `code_to_volts`, `dnl_inl`, `ktc_cap`, `e_thermal_min`, `fom_walden`, `fom_schreier`; ΔΣ: `ntf_pure`, `synth_ntf(order, osr, h_inf, opt_zeros)`, `ntf_response`, `simulate_dsm(u, b, a, dither=)` (1-bit error-feedback loop, dither shaped), `dsm_sqnr` (Hann² window — plain Hann caps 3rd/4th order near 100 dB), `incremental2(u_dc, M)` |
| SG13G2 device data | `labs/spice/sg13_char.py` runs ngspice in `hpretl/iic-osic-tools:2026.10` (12 s; writes its own `.spiceinit` loading psp103/r3_cmc OSDI; models `cornerMOSlv.lib mos_tt`, `cornerHBT.lib hbt_typ`; devices `sg13_lv_nmos/pmos d g s b w= l=`, `npn13G2 c b e bn Nx=`) → `figsrc/data/sg13_gmid.csv`, `sg13_noise.csv`, `sg13_hbt.csv`, `sg13_hbt_noise.csv` (committed, so figures need no Docker). Working files in `labs/spice/char/` (git-ignored). Extend it for Ch 6–12 (e.g. OTA, pseudo-resistor, switch sims) |
| Lab scripts | **all written**: Python labs in `labs/python/` (1, 2, 6 via `adctest.py`, 9, 11, 12, 13, 15 part 1), SG13G2 labs in `labs/spice/` (3 via `sg13_char.py`, 4, 5, 7, 8, 10, 14, 15 part 2) |
| Figure scripts `figsrc/chNN_figs.py` → `assets/figs/*.svg` | done for every chapter, reviewed at page size; diagrams are hand-written SVG (Ch 29 floorplan and package from `figsrc/ch29_*_svg.py`) |
| Pages deploy | `.github/workflows/pages.yml` deploys on every push to `main` |
| Local preview | from a session in `~/BRICD`: `preview_start bioafe-jekyll` (Docker, port 4000; entry in `~/BRICD/.claude/launch.json`) → http://localhost:4000/biomedical-ic-design/. From `~/SkillSurf`: `preview_start bioafe` (port 4005). The preview tool reads the *session root's* launch.json |
| BRICD home page | Open-BioAFE is Project 01 (*to be commenced*) on www.thebricd.org (`bricd-org.github.io`, pushed 12 Nov, `a2cf7ac`), linking this tutorial; keep its numbers in step with `SPEC`. Preview: `preview_start bricd-site` (port 4006) |

## 2a. Outline review against lecture material (12 Nov 2026)

The user asked whether the course material in `~/Downloads/Courses/Biomedical IC Design` could
improve the outline, "only if required". That folder holds university lecture slides
(biopotential electrodes, operational amplifiers, biopotential amplifiers, signal conditioning,
built on Webster). Most of it was already covered by Ch 2–4 and the outlines. The gaps found and
filled:

- **Ch 4 (written):** new pitfall box at the end of 4.1, *The body is not the only antenna*:
  magnetic loop pickup (1 µT, 50 Hz, 100 cm² → about 3 µV, already differential; twist the
  leads), capacitive pickup on the leads and the grounded shield's ~100 pF/m that drops Z_cm to
  ~30 MΩ at 50 Hz for a one-metre lead (hence driven shields), and RF rectification in the
  input pair. Links to `ch12/#shielding`.
- **Ch 12 (outline):** 12.1 adds RLD saturation safety (series resistor limits patient current;
  loop gain keeps the effective resistance low); 12.4 is now *Input protection, ESD and RF
  filtering* (RC mismatch between inputs costs CMRR); new **12.5 Shielding, guarding and active
  electrodes** `{#shielding}`; two new objectives; reading list adds Rich and Ott.
- **Ch 7 (outline):** 7.1 adds why first-stage gain multiplies the second stage's CMRR (0.1 %
  resistors: 54 dB at unity gain, 94 dB behind a gain of 100); 7.4 adds the worst-case
  (1+G)/(4t) resistor-mismatch CMRR, op-amp CMRR in combination, and CMRR versus frequency.
- **Ch 6 (outline):** 6.2 adds noise with a source, e_n² + i_n²|Z_e|² + 4kT Re{Z_e}, and the
  e_n/i_n crossover (ties to the HBT base-current point in 5.4 and to dry electrodes).
- **Ch 9 (outline):** 9.2 adds residual offset ∝ f_ch (so f_ch just above the 1/f corner),
  duty-cycle and non-overlap errors, and syncing the chopper clock with the ADC.

Not used (already covered, or op-amp basics that *The Art of Analog IC Design* covers): ideal
op-amp circuits, slew rate, offset trimming, electrode chemistry details, electrode catalogue.

## 2b. BLE section and Part VI (16 Nov 2026)

- **Ch 27 · 27.6 Getting the data out over BLE** (Stimulation is now 27.7): throughput from the link-layer timing
  (key equation; WE 27.2: 780 kb/s at 1M, 1.4 Mb/s at 2M, 21 kb/s with 20-byte payloads and 4 packets per 30 ms),
  a BLE setting per Open-BioAFE stream, power model P ≈ E_b·R + E_ev/T_CI (5 or 3 nJ/b, 10 µJ per event, flagged
  as order-of-magnitude), FIFO sizing, framing (sequence number + sample counter, 232-byte ECG notification,
  3.4 % overhead), two-device sync. Demo `_includes/demos/ble.html`. Refs `btcore`, `gomez2012`.
- **Part VI · Wearable Systems** (`parts/part-6.md`, nav 7; Appendices now 8, References 9): user asked for it
  *without any NeurEar details*; written from general principles and published work only.
  - Ch 32 Signal Quality and Motion Artefacts (`chapters/32_quality.md`, Fig 32.1 from `figsrc/ch32_figs.py`:
    regularised NLMS on a synthetic walking artefact, 7.5 / 5.7 / 12.2 dB with accelerometer / impedance / both,
    LS ceiling 18 dB; δ must be ~ the references' power or bursty references blow the filter up).
  - Ch 33 Ear-EEG and Multimodal Sensing at the Ear (`33_ear.md`, Fig 33.1 from `ch33_figs.py`: ear-EEG noise
    0.32 µV wet / 0.79 µV dry over 1–40 Hz; SpO2 ≈ 110 − 25R).
  - Ch 34 Closed-Loop Systems (`34_closedloop.md`, Fig 34.1 from `ch34_figs.py`: phase error 360·f·τ; ASSR
    epochs 2 / 15 / 58 for 0.3 / 0.1 / 0.05 µV at dry ear-EEG noise).
  - Home card, preface (six parts, v0.1 state rewritten), formula sheet (45 key equations; builder knows Part VI).
  - Demos (16 Nov, user asked): Ch 32 `_includes/demos/nlms.html` (JS NLMS on a synthetic walking artefact;
    references, μ, taps, impedance share, regularisation toggle: both 9.6 dB, unregularised −1.9 dB), Ch 33
    `eareeg.html` (electrode, reference, band, LNA current, scalp alpha → stacked noise, SNR, trace; dry same-ear
    alpha 18.9 dB; reference amplitude factors ¼, ½, 0.8 flagged illustrative), Ch 34 `phase.html` (causal
    band-pass + zero-crossing event detection, latency, jitter, noise, compensation that stays causal; truth by
    forward-backward band-pass + FFT Hilbert; SO 60 ms +17° ±16°, alpha −143° uncompensated).
  - demos.css: `.bd-row` columns are `minmax(0,1fr)` (a canvas's pixel buffer otherwise sets the column's
    min-content width and can squeeze its neighbour to zero).
  - New refs: widrow1975, haykin2014, looney2012, mikkelsen2015, kappel2019, debener2015, kidmose2013, allen2007,
    ngo2013, zrenner2018, picton2003.

## 2c. Chapter 3 figures (18 Nov 2026)

Three new figures, drawn by scripts and placed in `chapters/03_electrodes.md` (Ch 3 now has eight, renumbered with
`tools/renumber_figs.py 3`): **3.1** six electrode types in cross-section (`ch03_types.svg` from
`figsrc/ch03_types_svg.py`, §3.1); **3.2** electrode chemistry (`ch03_chemistry.svg` from `chemistry()` in
`figsrc/ch03_figs.py`: Nernst 61 mV/decade at 37 °C, Butler–Volmer overpotential with illustrative i0 of
10 µA/cm² and 1 nA/cm², a 6 nA lead-off over 1 cm² → 16 µV vs 97 mV, §3.2); **3.4** a gelled Ag/AgCl electrode in
cross-section mapped to the circuit elements (`ch03_interface.svg` from `figsrc/ch03_interface_svg.py`, §3.3,
before the model figure 3.5). Old 3.1–3.5 are now 3.3 and 3.5–3.8. No other page links to Ch 3 figures.
`tools/check_arrows.py` passes on the new SVGs. Preview from the BRICD session: `preview_start bioafe-jekyll`
(port 4000, `~/BRICD/.claude/launch.json`).

## 2d. Part IV deepened: Chapters 23–26 (18 Nov 2026)

The user asked to "continue writing the remaining chapters"; none were unwritten, so the four thinnest (Ch 23–26,
1,300–1,600 words) were brought to Part I depth by four parallel agents (shared files edited only by the coordinator).
All numbers are printed by `python figsrc/chNN_figs.py` (Ch 25: `... welch ssvep numbers`; Ch 26: `... numbers`).
- **Ch 23** (3,325 words, 3 figs, 6 WE, 3 keyeq): new 23.6 *What the filters cost on chip*; FIR vs IIR delay
  (`ch23_fir_iir.svg`: 0.5–40 Hz FIR 2,235 taps / 2.23 s at 500 S/s; causal IIR reads ST 0.082 vs 0.151 mV);
  50 Hz notch (`ch23_notch.svg`: r = 0.99 → 1.60 Hz wide, τ 200 ms, 105 dB at 24 bits); cost per channel IIR chain
  0.1 µW vs full-rate FIR 5.6 µW at an *assumed* 10 pJ/MAC. **Correction:** a median baseline filter can remove
  most of the ST elevation and needs no beat detection (old text said otherwise).
- **Ch 24** (3,389 words, 4 figs, 4 WE, 3 keyeq): new 24.6 *Detection on the chip*; Pan–Tompkins stages
  (`ch24_ptstages.svg`, 188 ms delay at 200 S/s), HRV (`ch24_hrv.svg`: SDNN 45.2 / RMSSD 46.9 ms, LF/HF 0.32 over 5 min;
  one missed beat → RMSSD 73.5 ms); RR intervals 20 b/s vs 64 kb/s raw. Old WE 24.1 is now **WE 24.3** (Ch 31 Lab 11
  link updated). New ref `hrvtaskforce1996`.
- **Ch 25** (3,394 words, 3 figs, 5 WE, 3 keyeq): new 25.4 *How precise is a band power?* `{#band-power-precision}`,
  25.6 *Features instead of samples* `{#features-out}`; Welch scatter (`ch25_welch.svg`: ±1 dB needs 20 segments,
  21 s), SSVEP (`ch25_ssvep.svg`: 1 µVrms line at 15 Hz detected at 6.7 s mean); band powers 384 b/s vs 64 kb/s.
  Specnote now says 500 S/s decimated to 250 S/s (not 256). New ref `welch1967`. WE 25.1 kept (Lab 12 cites it).
- **Ch 26** (3,934 words, 3 figs, 5 WE, 3 keyeq): new 26.3 *Windows, latency and the feature engine*
  `{#feature-engine}`; features (`ch26_features.svg`), spike detection (`ch26_spikes.svg`). **Corrections:** plain
  lag-1 NEO is far worse than an amplitude threshold on `biosig.spikes()` (10 % vs 96 % of small spikes at 1 false
  alarm/s; lag-5 NEO 98 %), so the specnote's detector is now an amplitude threshold at −4.5σ̂ (median estimate)
  with NEO optional; features reduce data 19–75×, not "hundreds". WE 26.1 kept (Lab 13 cites it). New refs
  `hudgins1993`, `englehart2003`, `mukhopadhyay1998`, `choi2006`, `quiroga2004` (all checked on Crossref).
- Appendix A regenerated (55 key equations). Site check: 49 pages, 1,566 links, 1,246 equations, 100 images, clean.

## 2e. Labs as their own section; Part VI renumbered (18 Nov 2026)

The user asked for the labs to be a top-level section like the photonics tutorial's.
- `chapters/31_labs.md` is gone. Hub `labs.md` (title "Hands-On Labs", nav 7.5 between Part VI and the
  Appendices, `/labs/`): part-style header, lab-status specnote, track intro, **Table L.1** `#tab-l-1` with each lab
  linked, and the set-up section `{#setup}`. One page per lab, `labs/labNN_slug.md` (slugs explorer, interference,
  devices, lna, chopper, adctest, comparator, sar, deltasigma, scdeltasigma, ecg, seizure, gestures, layout, bioz),
  `parent: Hands-On Labs`, `nav_order: N`, `/labs/lab-NN/`, heading `Lab N · Python|SG13G2|Systems`; `labs/capstone.md`
  (`/labs/capstone/`, nav 16). Each page ends with All labs / Previous / Next links (labs have no `chapter:` number).
- Figures: Lab 14 `#fig-l14-1` "Figure L14.1"; capstone `#fig-lc-1` "Figure LC.1" from `figsrc/labs_figs.py` →
  `assets/figs/lab_capstone.svg` (was `ch31_figs.py` / `ch31_capstone.svg`).
- `_config.yml`: excludes only `labs/python/` and `labs/spice/`; defaults give `labs.md` and `labs/` the default layout.
- Old URL `/part-5/ch31/` (and its `#lab-N`, `#setup`, `#capstone` anchors) redirects by JavaScript from
  `redirects/part5-ch31.html` (layout null, not in the menu, search or sitemap).
- Every link to `chapters/31_labs.md#lab-N` now points to `labs/labNN_slug.md`; home page (button, cards: Part V
  Ch 29–30, new Labs card, Part VI Ch 31–33), Part V page, preface (six parts *and a labs section*; thirty-three
  chapters), reading-paths figure (Part V Ch 29–30).
- **Part VI renumbered:** 32 → 31 `31_quality.md`, 33 → 32 `32_ear.md`, 34 → 33 `33_closedloop.md` (permalinks
  `/part-6/ch31/`… now; figure scripts `ch31/32/33_figs.py` → `ch31_nlms.svg`, `ch32_ear.svg`, `ch33_loop.svg`;
  `build_formula_sheet.py` ranges (29, 30) and (31, 33)). The history in sections 2–2d still uses the old numbers.
- Old URLs: `redirects/part5-ch31.html` keeps `/part-5/ch31/` working (maps `#lab-N`, `#setup`, `#capstone`, `#tab-31-1`, `#fig-31-x` to the new pages; checked: `/part-5/ch31/#lab-11` → `/labs/lab-11/`); `redirects/part6-ch34.html` sends `/part-6/ch34/` to `/part-6/ch33/`. `/part-6/ch32/` and `/part-6/ch33/` are reused by the renumbered chapters. Site check after the move: 65 pages, 1,606 links, 1,246 equations, 100 images, clean.

## 2f. Interactive Demos page and demo quizzes (19 Nov 2026)

- `demos.md` → `/demos/`, "Interactive Demos", nav 1.5 (after the Preface, like Open-SERDES): all 17 demos by part,
  each linking to `chapter#<demo root id>`. Add a line there for every new demo.
- Every demo ends with **Three things to try** (`.bd-try`, 3 items, each verified in the running demo by four
  agents driving the built pages) and **Check yourself** (`.bd-check`: 3 buttons, exactly one `data-correct`,
  each with a one-sentence `data-why`), copied from the photonics tutorial. CSS at the end of
  `assets/css/demos.css` (scoped to `.main-content`, so it also styles the SAR demo's `.sard`); one page-wide click
  handler at the end of `assets/js/demos.js`. `data-why` is inserted as **text**: no markup inside it. The SAR demo
  now includes `demos/assets.html`.
- **Fixed:** `BD.eng()` in `demos.js` turned values from 9.95 to 9.999 of a unit into "1" (toPrecision → "10", then
  the trailing-zero regex stripped the 0); it now strips zeros only after a decimal point.
- Same commit (`777b68f`): the `biosig.spikes()` noise bug fixed (section 7; Ch 2 Fig 2.4, Fig 26.3 and the
  Ch 26 numbers redrawn) and the "written" badges removed from the home-page cards. All 17 quizzes were
  clicked through in the built site; full-site crawl 66 pages, 1,658 links, 1,246 equations, 100 images, clean;
  deploy run 44627675872 succeeded and the live pages were checked (`/demos/` 200, 17 demo links, quizzes
  present, 0 badges, `eng` fix served).
- **Demo/chapter mismatches: ALL FIXED 23 Nov 2026** (local commit after `3999863`; every demo's numbers, *Three things
  to try* and *Check yourself* re-measured in the built pages; crawl 66 pages, 99 images, no broken links or
  anchors; all 17 quizzes click through; no console or KaTeX errors). What each was and how it was settled:
  - **Ch 19 DSM:** the demo used 8192 points with the tone in bin 23, which lies above the OSR-256 band edge
    (bin 16), hence "-Infinity"; first order is also record-sensitive. The demo now runs Table 19.1's own
    record (2^17 cycles, tone in bin 13, −6 dBFS = amplitude 0.5) and `dsm_sqnr`'s bins, so it reproduces both
    rows exactly (55.5/84.9 dB at OSR 128). Spectrum drawn as log-bucket averages; gold line corrected to the
    linear model (σ² = 1/3, 4σ²·ENBW/N; it was 3 dB low). 2nd order's flat 84.9 dB from −1 to −6 dBFS is real
    (Fig 19.3b shows it). Chapter's demo intro updated.
  - **Ch 33 phase:** slider now log with 0.75 Hz and 10 Hz on exact steps; demo runs at 500 S/s (the chip's EEG
    rate, was 128), interpolates the zero crossing and reads the true phase between samples, so the latency is
    the only delay: 0.75 Hz/60 ms → +12° (16° from the rule, −4° filter baseline); 10 Hz/5 ms → +14°, inside the
    chapter's 18°. Chapter intro says so.
  - **Ch 31 NLMS:** defaults now Figure 31.1's (256 S/s, μ = 0.01 exact, 8 taps, δ one per tap): 6.1/5.1/8.7 dB,
    same order as the figure's 7.5/5.7/12.2; caption names whichever reference set removes most (impedance
    alone beats both at 100 % share). Chapter says the browser recording differs a little from the figure.
  - **Ch 29 budget:** caption names the larger of LNA and electrodes, computes the leftover power for the
    selected mode (3.2 µW ECG/EEG, 5.1 µW EMG), and judges targets on the displayed values (EMG 6.25 µA = 10.0 µW meets).
  - **Ch 9:** sliders anchored on 4 kHz and 460 Hz (f_ch now goes down to 100 Hz, below the corner); white-noise
    slider is per device (18.5 nV/√Hz); offset default 0.12 mV (1000 µm²). **Chapter error fixed:** the
    unchopped 1000 µm² pair is 1.32 µVrms over 0.5–100 Hz, not 1.29 (1.29 is the flicker part alone, Ch 5).
  - **Ch 11 aafilter:** caption now says more order flattens the band edge at a fixed corner; an alias at exactly
    DC reads "(DC: an offset)" with the chapter's locked-clock explanation.
  - **Ch 18 SAR:** remaining-steps sum printed as 255.5 (was rounded to 256); after a flip the caption gives the
    least error that must remain, and says the code may still be right when that is under 1 LSB. Try text: flip
    in ~3 runs in 10; noise-free radix 1.8 is 0.36 vs 0.29 LSB rms (rounding a non-binary sum), stated.
  - **Ch 22 fftleak:** floor line now −107.1 dBFS (rect), as the chapter says. Hann: both numbers are right for
    their settings (40.0 dB at 0.05 bin off with 3 signal bins, the chapter's figure; 36.3 dB at 0.3 bin off
    with 5); chapter sentence rewritten to say it depends on the offset.
  - **Ch 24:** kept both; the chapter's demo intro and the try item now say the integer 200 S/s demo fails at
    4 bits by false beats and the compact 500 S/s detector of WE 24.3 by missed beats, both needing 5 bits.
  - **Ch 27:** chapter now says 5 kb/s of features at 500 ms costs ~46 µW (26 bits + 20 events), about half the
    80 µW front-end; the BLE caption no longer suggests 2M when packets per event bind. **Ch 20:** multiplexing
    needs *eight* times the OTA bandwidth and current (4.1 MHz clock).
  - **Ch 28 Cole:** frequency sliders step through round values (1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 8 per decade),
    so 30/50 kHz are exact; caption: Q peaks at f_c, phase at f_c(R0/R∞)^(1/2α) = 49.2 kHz here.
  - **Small:** "1 bit"; Ch 4 mains defaults exactly 40.7 kΩ, 200 MΩ, RLD loop gain 100 (reads 60 µVpp, 6.04 mVpp
    without RLD); Ch 6 NEF current anchored on 2 µA in 2^0.1 steps (0.44 µVrms, quarter = 500 nA exactly).

## 2g. Ch 30 deepened; Pelgrom per-device fix (24 Nov 2026)

- **Ch 30** now has three worked examples, a key equation and Fig 30.1 (`ch30_checks.svg`), all from real
  ngspice runs in `labs/spice/sg13_flow.py` (data: `figsrc/data/sg13_flow_{gmin,corners,mc,gmgds}.csv`;
  plot: `figsrc/ch30_figs.py`, which also prints every number the text quotes):
  - WE 30.1, gmin sweep of the thick-oxide pseudo-resistor (tt, 27 °C): R_sim = (1/R + gmin/2)⁻¹ exactly;
    default 1.93e12 Ω (0.41 Hz with C₂ = 200 fF, *inside* the 0.5 Hz spec), 1e-15 S 5.59e13 (3 % low; this is
    Ch 8's setting and value), settled 5.75e13 Ω (0.014 Hz) from 1e-16 S. abstol 1e-12…1e-18 A changes nothing.
  - WE 30.2, five MOS corners × −20, 0, 27, 37, 45, 85 °C: f_L 0.013–0.083 Hz at 37 °C (6.5×), 0.0004–0.15 Hz
    over 0–45 °C, 0.5–2.2 Hz at 85 °C; 0.05 Hz (diagnostic ECG) missed at sf/ff 37 °C and tt 45 °C; RC₂ = 400 s at
    ss/0 °C → reset switch. See the open question in section 9.
  - WE 30.3, 4000-run Monte Carlo (seed 11) of two diode-connected 4/1 µm NMOS at 1 µA: σ = 2.60 mV (95 %:
    2.54–2.66); prediction √2 × 3.9/√4 × gm/(gm+gds) (0.959, gm/gds 23) = 2.64 mV; 9 of 4000 beyond 3σ.
  - Key equation: δσ/σ ≈ z/√(2(N−1)), δp/p ≈ z/√(Np): 193 runs for ±10 %, ~36 000 to count 0.27 % to ±20 %.
  - Also corrected in Ch 30: abstol bullet (no effect found), time-varying bullet (ngspice adds no device noise
    to a transient and has no periodic noise analysis: `trnoise` sources as in Lab 5, or a key equation as in Lab 7).
- **Pelgrom correction (√2).** `sg13g2_moslv_mismatch.lib` draws `delvto = agauss(0, 3.9 mV/√(WL), 1)` *per
  instance*, so a pair's difference is √2 wider: A_VT 5.5 (NMOS) / 3.1 (PMOS) mV·µm, A_β 0.71 / 0.47 %·µm.
  Verified by Monte Carlo twice (pair 2.70 mV at seed 23, PMOS pair 1.52 vs 1.56, single device 1.85 vs 1.87).
  Updated: Ch 5 (coefficient paragraph, WE 5.4: 0.13 mV, 3σ 0.39 mV ≈ 260× the noise; mirror 2.9 % / 0.5 %;
  takeaways), Ch 9 (100 µm²: 0.55 mV, ±55 mV, 0.14 mV after the filter; 1000 µm²: 0.17 mV, ±17 mV; Fig 9.2
  redrawn, y-range ±70 mV; specnote; takeaways), Ch 16 (2.8 / 1.6 mV, eleven and six LSBs; Fig 16.2b
  redrawn), Appendix B, Lab 3 and Lab 7 pages, `lab7_comparator.py` printout, the chopper demo (default offset
  0.17 mV, try item and quiz). MIM capacitors are also per device, which is what Ch 7 (√2 for a pair) and
  Ch 17/18 (per unit) already assumed: no change there.
- **Smaller corrections found on the way:** Ch 15 pitfall (default abstol does not hide the leakage; gmin moves
  it 1 % because its current goes drain→bulk outside the measured path), Ch 16 lab box and pitfall and Ch 9
  pitfall (no device transient noise in ngspice), Ch 8 pitfall (points to WE 30.1), Ch 10 (pseudo-resistor
  integrator spread; recommends a bias-controlled one).
- Appendix A regenerated (56 key equations).
- **Specs added (user's decision, 24 Nov):** Ch 8 specnote: thick-oxide NMOS reset switch (0.5/0.5 µm, gate 0 V
  off) across each C₂ of the unchopped LNA; `sg13_flow.py --reset` (check 4, `sg13_flow_reset.csv`): junction
  leakage 0.06/0.23/0.31/1.6 fA at 0/37/45/85 °C, DC shift across the pseudo-resistor 2–15 mV at 37 °C, at most
  0.12 V (ss, 0 °C); a thick-oxide PMOS switch leaks 19–500 fA (shift 0.34–4 V), so NMOS only. Ch 8 §8.5
  voltage-dependence bullet points to it. Ch 10: bias-controlled thick-oxide pseudo-resistor in the servo
  integrator with a programmable replica current (sets 0.5/0.05 Hz, holds it over process and 0–45 °C) and a
  fast-settle mode (current ×100, corner ≈ 50 Hz, settles in ~16 ms vs 1.6 s / 16 s; spec says ~20 ms), in the
  WE 10.2 text and the specnote. Ch 29: new Table 29.1 row "High-pass corner" and the specnote. Ch 30 WE 30.2
  says the specs took both lessons. Not done: no simulation of the bias-controlled pseudo-resistor itself (its
  femtoampere replica currents are a real design task for Lab 5 or a later revision).

## 2h. Part VI deepened; v0.2 (24 Nov 2026)

User's request: finish Part VI, push, finalise, then delete the local clone. Ch 31 written here; Ch 32 and Ch 33 by
two subagents with the same brief (only their chapter, `figsrc/chNN_figs.py` and new SVGs), then reviewed. Every
new number is printed by the chapter's script (`python figsrc/ch31_figs.py`; `python figsrc/ch32_figs.py report`;
`python figsrc/ch33_figs.py report`). Appendix A regenerated: 60 key equations.

- **Ch 31** (3,300 words): key equation *How fast NLMS learns* (τ ≈ L/2μ_eff samples, M ≈ μ_eff/(2−μ_eff),
  μ_eff = μ·x'x/(δ+x'x); checked on white references: 899 vs 800 samples). WE 31.2 step size on Fig 31.1's scene
  (x'x ≈ 34 while walking, μ_eff = 0.68μ, τ 4.6 s at μ = 0.01; minute 10.3/12.2/10.5/7.2/5.0 dB for μ =
  0.003/0.01/0.03/0.1/0.3; first walk worst for every μ). WE 31.3 line the references up (impedance trace through
  a 10 Hz output filter is 23 ms late: 12.2 → 10.6 dB; 2 Hz/123 ms: 7.6 dB; aligning recording *and* accelerometer
  restores 12.2 (13.0); delaying only the recording gives 9.4). Fig 31.2 `ch31_learning.svg`. WE 31.4 quality
  record 352 b/s (1.1 % of raw EEG, 1.8 µW at 5 nJ/b, 92 % of band powers; 64 b/s class-only). New specnote
  (quality record per 250 ms window, impedance once a second, DC lead-off off while recording, NLMS off chip in
  rev 1); Ch 27 specnote mentions the record. §31.2 impedance bullet now says the tone sees a dry contact only
  through its capacitance (Ch 32's finding). §31.5 arithmetic fixed (64 000 MAC/s per pass, 128 000 in all).
  Least-squares ceiling 18.1 dB confirmed.
- **Ch 32** (subagent; ~3,600 words): new §32.4 "What dry contacts ask of the input" (old 32.4/32.5 → 32.5/32.6).
  WE 32.2 dry ear contacts (564 kΩ imbalance, 51 dB effective CMRR, 3.4 µVrms of 50 Hz at 200 MΩ, 1.40 GΩ for
  0.5 µV; RLD phase margin 54°); 51.2 kHz tone reads 5.04 kΩ at −7.5°, track the quadrature part (×848 → 50 Hz
  interface impedance while R_pC_p = 4.7 ms). Key equation ratio of ratios + LED power; WE 32.3 SpO2 (±1 point
  needs 2.8e-4 of DC; ambient 10 % makes 85 % read 86.1 %; LEDs 330 µW or 41 µW at 25 S/s, 25 µs). WE 32.4 data
  and power (raw 25.2 kb/s, 226 µW radio; features 187 b/s, 5.9 µW; earpiece 583/282/74 µW = 10.6/22/83 days on
  40 mAh). Fig 32.2 `ch32_system.svg`. New refs `mendelson1992`, `budidha2014` (70 references now).
  Assumptions stated in the text: contact B at twice A's impedance, pulse 1 %/0.5 %, LEDs 10 mA/50 µs/3.3 V,
  four channels at 250 S/s, accelerometer and radio processor left out of the power budget.
- **Ch 33** (subagent; ~4,200 words): WE 33.1 on chip (2.9 ms: 0.8° / 10.6°) or through a phone (33–63 ms:
  13° ± 4° / 174° ± 54°; scheduled on the sample counter, 5 % frequency error leaves 0.9° / 11.5°; radio 375 µW
  vs 0.05 µW to decide on chip); §33.3 detuning 360°·τ_g·(f − f₀) (±8 % → +14°/−13°). Key equation *Recovery
  after a step* and WE 33.2 (4.5 mV step: 0.63 s / 2.5 s at 0.5 Hz, 6.3 / 25 ms fast-settle; 50 mV slews for ten
  τ: 38 / 58 ms fast; 1 stimulus/s loses 2.6 %); Fig 33.2 `ch33_recovery.svg` (loop simulation matches the
  equation to 0.6 %). Key equation *Averaging gain* and WE 33.3 ASSR (2/15/58 epochs on the contacts' 0.75 µV;
  whole dry channel 2/17/65; F-test 7.0 s; 50 ppm stimulus clock −0.8 dB). Decimator called
  cascade-of-integrators as in Ch 20; ABR text: SAR one channel at 25 kS/s in spike mode (Ch 18 spec).
- **Fast-settle spec changed (follows WE 33.2):** 20 ms leaves 8.4 µV of a 4.5 mV step, 26 ms (8τ) leaves 1.3 µV,
  and a clipping step first slews. Ch 10 specnote and Table 29.1 now say *fast-settle while the LNA output is
  clipped and 26 ms after* (was "about 20 ms"). WE 10.2's 16 ms (five τ) is unchanged. Ch 33 notes that its
  recovery model takes the integrator resistor as linear, the pessimistic case: a pseudo-resistor with ~0.45 V
  across it conducts tens of times more (Ch 8), so real slewing ends sooner.
- Final check 24 Nov: crawl 66 pages, 6,490 links, 103 images, 0 problems; 1,387 equations on 66 pages, no KaTeX
  errors; Part VI checked in dark mode at phone width (no horizontal scroll) and in light mode at desktop width.

## 2i. Error check and corrections (22 Dec 2026)

The whole site was read and every worked example, figure script and Python lab was recomputed. Corrected:

- **Comparator noise** (Ch 16, Lab 7, Lab 8, Appendix A): √2·nU_T√(q/Q), not 2nU_T√(q/Q). Low-noise mode is now 171 fF and
  0.57 pJ (ngspice), fast mode 0.42 mV. SAR: 7.4 pJ, 3.6 fJ/step, 11.2 bits with seven low-noise decisions.
- **`ch18_figs.py`** applied LSB/8 of noise where the text said LSB/4; the reference charge was counted twice in the energy.
- **ΔΣ formula** (Ch 19, `biosig.sqnr_os_db()`): the first term is 20·log10(2^N − 1), which is 0 for a 1-bit quantiser.
  The second-order loop is 3 dB short of the model, explained by the effective gain of 0.63.
- **Ripple** (Ch 9, Lab 5): offset × DC gain. **RRL**, **Verma 2010** and **Yazicioglu 2007** descriptions corrected.
- **Spike mode** is 32 kS/s (1.024 MHz / 32), not 25. **EMG range** is ±6.25 mV (gain 80); Ch 26 and Lab 13 rerun with it.
- **Choppers are held still in spike mode** (Ch 9, 11, 26, 29, 33): 4 kHz lies in the 0.3–7 kHz band and leaves a 14 % image;
  numbers from `spike_mode()` in `figsrc/ch09_figs.py` (behavioural, not a transistor-level simulation).
- **Impedance demo** uses the full electrode model of Ch 3. Appendix E now lists all 70 references.

Open: the single-fault d.c. patient-current limit in Table B.4 is still blank (believed to be 50 µA; check the standard).

## 2j. Five expansions (23 Dec 2026)

- **Support circuits, simulated in SG13G2** (`labs/spice/sg13_support.py`, data in `figsrc/data/sg13_support_*.csv`,
  plots `figsrc/support_figs.py`, schematics `figsrc/support_svg.py`): constant-gm bias (Section 5.6), current-mode
  bandgap (17.6), regulator (27.4), RC oscillator (29.6). Design parameters are at the top of the script. Two traps:
  a thin-oxide start-up device leaked enough to bend the bandgap by 14 mV, and time steps above about 1 ns make the
  oscillator's latch sit on its metastable point, so it seems to stop. The regulator and the oscillator use ideal
  reference and bias currents. They need 1.4 µW per channel, more than the 0.6 µW that
  the budget first gave to them and the right-leg drive together. On 24 Dec 2026 the budget was changed to 1.39 µW plus
  0.19 µW for the right-leg drive: 7.8 µW per channel in ECG/EEG mode, 5.9 µW in EMG mode, 62 µW for eight channels
  (first 6.8, 4.9 and 54). Ch 25, 32, 33, Table B.5, the budget demo and `ch29_chip.svg` follow it.
- **Right-leg drive, simulated in SG13G2** (`sg13_support.py --only rld`, about 5–10 minutes; Ch 12, Fig 12.3): 1.27 µA, loop
  gain 100 at 50 Hz, 51° at 200 pF. The mains current returns through the 150 kΩ safety resistor, so 0.53 mVrms stays on
  the body, not 9 mV/100. `biosig.rld_cm_voltage()` holds the
  corrected formula (electrode + 150 kΩ + 60 kΩ of output resistance, over 1 + A); Ch 4, Ch 32 (Fig 32.2a) and Lab 2 use
  it. The CMRR-test numbers (Ch 12 WE 12.1, Ch 29, the mains demo) divide an imposed 10 V by 1 + A, which is cautious.
- **Chapter 21**: worked designs for direct digitisation and VCO-based ADCs, new Section 21.3 on noise-shaping SAR and
  zoom converters (old 21.3-21.5 are now 21.4-21.6), models in `figsrc/ch21_designs_figs.py`.
- **Chapter 28**: source sizing, phase calibration, baseline cancellation, duty cycling (`figsrc/ch28_design_figs.py`).
- **Section 27.7**: stimulation with charge balance, supply voltage and charge limits (`figsrc/ch27_stim_figs.py`).
- **Chapter 16**: transient-noise simulation (`labs/spice/sg13_compnoise.py`, plot `figsrc/ch16_noise_figs.py`).
- **Errors found on the way and corrected:**
  - Lab 7's low-noise mode was credited with 61 µVrms from the weak-inversion formula, but its wide tail switch puts
    the input pair at IC = 21. Simulated: 145 +- 8 µVrms; with a 0.3/18 µm tail 69 +- 4. The key equation now has an
    inversion factor. Lab 8 still uses 61 µV / 0.42 mV as its design values; 69 µV / 0.48 mV gives 11.1 bits, Lab 7's
    tail 10.1.
  - Lab 15, part 1: every second harmonic counts negatively in the Q output of a square-wave demodulator. The reading
    is 40.5 ohm, -9.5 deg (was 40.8 ohm, -11.4 deg); part 2 always had it right.
  - ngspice's `setseed` does not affect `trnoise`: parallel runs repeat the same noise. Add a different number of idle
    trnoise sources to each run and check the correlation.
- New references: vittoz1977, banba1999, straayer2008, fredenburg2012, chae2013, merrill2005, shannon1992,
  rose1990, cogan2016. The charge limits in Section 27.7 were checked against the abstracts of the last three.

## 3. Decisions already made (do not re-litigate)

- **No LaTeX book, no PDF.** The Markdown pages are the source; edit them directly.
- **Permalinks follow the curriculum's site map:** chapters `/part-N/chNN/`, parts `/part-N/`,
  plus `/preface/` and `/references/`; labs `/labs/`, `/labs/lab-NN/`, `/labs/capstone/` (since 18 Nov).
  Moved pages keep their old URL through a stub in `redirects/`. Appendices: `/appendix/a/`…`/e/` and an
  index at `/appendix/` (parent "Appendices"). Demos: `/demos/`.
- **Demos** (19 Nov 2026): each lives in `_includes/demos/NAME.html`, starts with `{% include demos/assets.html %}`,
  reproduces its chapter's numbers at its default settings, and ends with a `.bd-try` (three items, each with
  the result to expect) and a `.bd-check` (three options, one `data-correct`, a plain-text `data-why` on each).
  Every demo gets a line on `demos.md` linking `chapter#rootid`.
- **Menu order** (`nav_order`): Home 0, Preface 1, Interactive Demos 1.5, Parts I–VI 2–7, Hands-On Labs 7.5, Appendices 8,
  References 9; chapters sit under their part (`parent: "Part I · Foundations"` etc.) with `nav_order` =
  chapter number, labs under "Hands-On Labs" with `nav_order` = lab number (capstone 16).
- **Labs are their own section** (18 Nov 2026, user's request; replaces "Chapter 31 is the lab hub"): `labs.md` is
  the hub, one page per lab in `labs/`; the home page's "Go to the labs" button links to the hub and every `tryit`
  box to its lab's page, e.g. `[Lab 6]({% link labs/lab06_adctest.md %})`. Chapters 1–33 have no gap.
- **Repository layout from the curriculum:** labs in `labs/python/` (later `labs/xschem/`,
  `labs/verilog/`, `labs/layout/`), `data/` holds download scripts only. Figure scripts live in
  `figsrc/`, import `labs/python/biosig.py`, and write SVGs to `assets/figs/`.
- **Outline chapters** carry a `specnote` box titled *Chapter status: outline* naming their
  build stage.
- **Branch:** work on `main` (user's choice). Remote uses SSH (HTTPS had no credentials).
- **Honesty line:** AI-assistance disclaimer says the draft *may contain mistakes*; it does not
  claim human review. Standards are summarised, never reproduced.
- **Lecture slides are a private checklist only.** The slides in
  `~/Downloads/Courses/Biomedical IC Design` are never cited, linked, named or copied on the
  public site. Cite the public sources they build on instead (Webster, Pallàs-Areny and Webster,
  Winter and Webster, Rich, Chi et al.).

## 4. Next steps, in order

### Now (23 Nov 2026) — what is left

All writing is done; these are polish items. Do them in this order, one commit each, and ask before
pushing (the user says "Commit and push" when they want it).

1. ~~Fix the demo/chapter mismatches listed in section 2f.~~ **DONE 23 Nov** (section 2f; pushed as `abde58f`). Method, for any future demo change: decide from the chapter's worked numbers
   and `figsrc/` scripts which side is wrong, fix it, then re-measure the demo in the built page (drive the
   sliders from `javascript_tool`) and update its *Three things to try* and *Check yourself* numbers.
2. ~~Align Ch 27's spike-snippet budget with the Ch 26 specnote.~~ **DONE 24 Nov**: Ch 27 now budgets spike times
   plus 48 × 8-bit snippets (12.5 kb/s at 30 spikes/s, 29× less than raw; 62 µW at 5 nJ/b), Fig 27.2 redrawn,
   the BLE table splits ECG/EEG/EMG features (0.35–2.7 kb/s) from spike snippets (13 kb/s, 1M, 244 B, 100 ms,
   1 packet), and the feature range is 0.3–12.5 kb/s in Ch 27, Ch 29 and the `ch27_system`/`ch29_chip` diagrams.
   WE 26.5 keeps 16 × 12-bit as the cheaper option and says why the full snippet is the one to send.
3. **Deepen the thinner chapters** to the Part I–IV standard (worked examples with project numbers,
   a figure from `figsrc/`, key-equation box, takeaways): ~~Ch 30~~ **done 24 Nov** (section 2g); ~~Part VI
   Ch 31–33~~ **done 24 Nov** (section 2h). Part VI stays free of NeurEar details. Rerun
   `tools/build_formula_sheet.py` if a key-equation box changes.
4. **Check and tag (Step 5):** preview, check light/dark and phone width, crawl the site (links,
   anchors, `.katex-error`, images, unknown citations), then tag `v0.1` when the user agrees.
   **Checked 24 Nov** (section 2h). `v0.1` turned out to exist already (15 Nov, `f750250`, chapters 1–31) and was
   not moved; the finished state is tagged `v0.2` (`2e99064`, user's request), and the home page, preface and
   README say v0.2.
5. Optional extras from Step 1c: SAR async timing waveform (Ch 18), level-crossing sampler (Ch 21),
   lead-off detection diagram (Ch 12).

Everything below in this section (Steps 1c, 1, 1b, 2, 3, 4) is **done** and kept as a record of how
it was built; Step 5 is item 4 above.

### Step 1c — Architecture and circuit diagrams (user's request, 14 Nov 2026)

The user asked for more figures that explain the chapters, "a lot of architecture diagrams are missing in
the data converter section". Every Part III figure so far is a data plot. Draw diagrams as **hand-written
SVG** in `assets/figs/` like `ch04_mains_coupling.svg` (viewBox 720 wide, Libre Franklin, palette from
`figsrc/bricdstyle.py`: strokes #1D2A30, analog boxes #E4EEF8, digital boxes #FBF1DF, clocks #9A6212,
secondary text #56656B). Insert with the placeholder number NEW (id fig-N-NEW, "Figure N.NEW") and run
`python tools/renumber_figs.py N`, which renumbers ids, captions and cross-links in all chapters. Planned, in order of value:
- Ch 18: SAR architecture (S/H, differential CDAC, comparator, async logic, self-timed clock, output) — **DONE** (Fig 18.1, `ch18_sar_arch.svg`; old 18.1 → 18.2)
- Ch 20: incremental ΔΣ with reset and CoI decimator — **DONE** (Fig 20.1, `ch20_incr_arch.svg`; old 20.1 → 20.2);
  SC integrator — **DONE** (Fig 20.2, `ch20_scint.svg`)
- Ch 19: ΔΣ loop and its linear model — **DONE** (Fig 19.1, `ch19_loop.svg`)
- Ch 17: binary vs split CDAC — **DONE** (Fig 17.1, `ch17_arrays.svg`)
- Ch 16: StrongARM latch schematic with its phases — **DONE** (Fig 16.1, `ch16_strongarm.svg`)
- Ch 15: sampling switch + bootstrapped switch — **DONE** (Fig 15.1, `ch15_switches.svg`)
- Ch 13: sampling chain — **DONE** (Fig 13.1, `ch13_chain.svg`)
- Ch 21: direct digitisation, VCO ADC — **DONE** (Fig 21.1, `ch21_arch.svg`); Ch 22: test bench — **DONE** (Fig 22.2, `ch22_bench.svg`)
- Part II (all current figures are data plots): Ch 8 Harrison LNA — **DONE** (Fig 8.1); Ch 9 chopper
  amplifier with spectra — **DONE** (Fig 9.1);
  Ch 10 CCIA with DC-servo and impedance-boosting loops — **DONE** (Fig 10.1); Ch 12 RLD loop — **DONE**
  (Fig 12.1); Ch 7 IA topologies — **DONE** (Fig 7.1); Ch 11 gain plan and two paths — **DONE** (Fig 11.1)
- Ch 29 full-chip block diagram (Fig 29.1), Ch 28 tetrapolar + IQ readout (Fig 28.2), Ch 24 Pan–Tompkins
  pipeline (Fig 24.1), Ch 27 system partition (Fig 27.1) — **DONE**; Ch 14 architecture map (Fig 14.3, matplotlib in `figsrc/ch14_figs.py`) — **DONE**.
  **All planned diagrams are drawn (22 new figures, 14 Nov 2026)**, plus 5 more in Ch 29 (level diagram,
  clock plan, floorplan, test chip, package; see the Ch 29 row). Possible extras: SAR async timing waveform
  (Ch 18), level-crossing sampler (Ch 21), lead-off detection (Ch 12), electrode circuit models (Ch 3 has one)

### Step 1 — Chapters 1–4: DONE (11 Nov 2026)

Written from the plan that was here (the numbers are also in section 8 and in `biosig.py`). Use
them as the style model for later chapters: lead, objectives, design question, numbered sections,
key equations, worked examples with the project's numbers, insight/pitfall/specnote/tryit boxes,
"Read with this chapter", closing takeaways. Figure ids are `fig-N-M` in reading order; table
captions use `{: .tabcaption #tab-N-M }`. Maths inside a `<figure>` caption or a box title must be
written `\( ... \)`, not `$$...$$` (kramdown does not convert maths inside raw HTML).

### Step 1b — Write the outline chapters: DONE (12–14 Nov 2026)

The user asked to "continue writing the empty chapters". Order: the curriculum's build stages
(section 8), because stage 2 needs only Python: **Ch 13 (done) → Ch 14 → Ch 19**, then Part II
(Ch 5–12, which needs SG13G2 device numbers from simulation), then the rest of Part III, Part IV,
Part V. For each chapter: follow the Ch 2–4 / Ch 13 style, put every number through `biosig.py`
(add helpers there), draw figures with `figsrc/chNN_figs.py`, remove the *Chapter status: outline*
box, keep the outline's objectives/design question/section titles unless there is a reason, build
and check the page (no `.katex-error`, images load), then update this file.

Notes for the next chapters:
- **Ch 14:** SNDR/SFDR/THD from `tone_metrics`; histogram DNL/INL with capacitor mismatch
  (Pelgrom); Walden and Schreier FoM worked with the Ch 13 numbers (12-b SAR at 2 kS/s, 16-b ΔΣ
  at 500 S/s); kT/C sizing (×4 per bit) vs CV² (×2 per bit); Murmann survey (cite, do not copy
  data); keep Table 14.1.
- **Ch 19:** NTF/STF of 1st/2nd order, `sqnr_os_db(N, osr, L)` already gives the key equation
  (1-bit, L = 2, OSR 128 → 100.2 dB, quoted in Ch 13); simulate a 1st/2nd-order loop in plain
  numpy (python-deltasigma is not installed; install in a venv or write a small `simulate_dsm`
  in `biosig.py`); Lee criterion; idle tones with a DC input (ECG baseline); answer "order and OSR
  for 16 b" at the lowest clock.
- Ch 13 figure 13.3a: plain-oversampling simulation falls ~3 dB under the line at high OSR
  (pure-sine quantisation error is not white); the text says so — keep it if redrawing.

### Step 2 — Chapter 31 `chapters/31_labs.md` — Hands-on Labs: ALL DONE (14 Nov 2026; moved to `labs.md` + `labs/` on 18 Nov, section 2e)
Done: set-up (venv + `labs/python/requirements.txt`, container pull), Lab 1 and Lab 2 in full with
expected-results tables (synthetic numbers for Lab 1; Lab 2 matches WE 4.1–4.4 and Ch 12 exactly),
questions and deliverables; "Lab status" box replaces the outline box.
**Lab 6** (`labs/python/adctest.py`, module + lab: sine_test with rect/hann/bh4 and `half` lobe width,
ramp and sine histograms with amplitude/offset estimated from end codes; reproduces WE 14.1 exactly)
and **Lab 9** (`labs/python/lab9_deltasigma.py`: NTFs, SQNR vs OSR formula vs sim, incremental with
a2 = 0.25, bit-true CoI, −28 dB at 4 kHz) also DONE. Side fixes: Ch 22 now warns that Hann's near
skirt (−41 dBc) caps SNDR at ~41 dB unless ~30 bins are excluded; the incremental converter is
**16.5 bits** worst case (error 1.04e-5), corrected from 16.6 in Ch 19, 20, 29.
**Lab 11** (`lab11_ecg_chain.py`: Pan–Tompkins, Se/PPV vs bits × noise matches WE 24.1; NSTDB em
noise stress, SNR from QRS p-p²/8) and **Lab 15 Python part** (`lab15_bioz.py`: Cole, bipolar vs
tetrapolar, time-domain digital IQ confirms WE 28.1 16/3.2/0.32 mΩ with rms currents; square-wave
excitation+demod reads 3.6 % low) also DONE (14 Nov).
**Lab 12** (`lab12_eeg_seizure.py`: theta threshold vs LDA on log band powers, bits × decimation,
latency, false detections/h, power proxy (fs/256)·2^(N-12); theta 99.6 % down to 6 b and 64 S/s;
line length 75 %, as WE 25.1) DONE (14 Nov).
**Lab 13** (`lab13_emg_gestures.py`, ~1 min: integer-code features, LDA on standardised features,
channels × fs × bits; fixed point with Mitchell log2 keeps 100 % at 6-b weights (standardising is
essential, else 8-b weights fall to chance); electrode shift 0.4 → 84.5 %) DONE (14 Nov).
All Python labs are now written (1, 2, 6, 9, 11, 12, 13, 15 part 1).
**Real data (14 Nov):** `.venv` (git-ignored; anaconda 3.9 base, wfdb 4.3.1, numpy 2.0.2, scipy 1.13.1,
matplotlib 3.9.4) and local copies in `data/physionet/` (git-ignored: mitdb 100/105/119, nstdb em/ma/bw,
chbmit chb01_03.edf + chb01-summary.txt; the curl commands are in the Ch 31 set-up, **curl needs -L**
because PhysioNet redirects to S3, and PhysioNet gave 502s, hence the local copies). `biosig.py` gained
`DATA_DIR`, `physionet_source(db, record)` (local copy first, else stream) and `read_edf_record()`
(**`wfdb.rdrecord` cannot read a local .edf; use `wfdb.io.convert.edf.read_edf`**). Results are in
Ch 31: Lab 1 ECG 100 1.41 mVpp / 180 µVrms / 1–37 Hz, EEG chb01_03 FP1-F7 149 µVpp / 26 µVrms /
0.5–18 Hz; Lab 11 record 100 survives 3 bits and em at 6 dB, record 105 saturates near 99 %
(`--noise em|ma|bw` added); Lab 12 on chb01_03: theta 92.2 % / 101 FD/h, LDA 95.6 % / 58 FD/h,
**line length best at 98.2 % / 12 FD/h** (the opposite of the synthetic result). **Lab 13 real data is
still untested**: NinaPro needs registration, so the user must download a `.mat` file.
**Lab 3** written from the existing `labs/spice/sg13_char.py` and its CSVs (expected numbers = Ch 5);
watch out: a literal `|` in a list item (|V<sub>DS</sub>|) makes kramdown build a table, use `&#124;`.
**Lab 4** written (14 Nov): Part 1 = `sg13_lna.py` pseudo-resistor table (Ch 8 numbers), Part 2 =
student-built LNA with Ch 8 targets (C1 20 pF, C2 200 fF, 40 dB, f_H ≈ 24 kHz at 2 pF, 6200 µm²
unchopped optimum, NEF limit 1.73). **Now complete** with `labs/spice/lab4_lna.py` (folded-cascode OTA, 250/4 µm **thick-oxide** input pair,
hv pseudo-resistor; 39.4 dB, f_L 0.014 Hz, f_H 5–32 kHz, EEG-band noise 2.8–4.4 µVrms, NEF ≈ 4.1).
**Finding (Ch 5, 8, 10, B.3 updated):** thin-oxide 250/4 µm NMOS gate leakage is 3–25 pA, more than the
thick-oxide pseudo-resistor carries (0.35 pA at 0.6 V), so an unchopped teraohm-biased LNA needs thick-oxide
inputs (leak ~1e-20 A, ~2.7× flicker power); chopped designs bias the input node through ~10 GΩ instead.
A telescopic OTA cannot hold its output at the input CM in the Harrison loop (weak-inversion pair, V_GS ~ 50 mV).
**SG13G2 labs (14 Nov 2026):** scripts in `labs/spice/` for Labs 5, 7, 8, 10, 14, 15b.
- **Lab 8** (`lab8_sar.py`): Part A ngspice sampler, plain NMOS SFDR 50 dB vs bootstrapped >100 dB (idealised
  steering); Part B behavioural radix-1.8 SAR with integer weights 1,2,3,5,9,17,30,… (redundancy 0–4 LSB in the
  low decisions). **Finding:** fast comparator mode noise 0.6 mV (2.5 LSB) exceeds that redundancy → ENOB 10.0 /
  10.5 / 11.0 / 11.4 with 3 / 5 / 7 / 14 low-noise decisions; design point = 7 → **11.7 pJ/conversion, 5.7 fJ/step**
  (Ch 16, 18, 29, B.5, Fig 18.2 updated from 7.6 pJ / 3.7 fJ).
- **Lab 14** (`lab14_layout.py`): KLayout places 36 `cmim` PCells (pass w, l AND Calculate="C", else default 6.99 µm),
  PDK DRC (`--min_drc --no_density`) clean, PDK LVS: 36/36 devices, nets ambiguous until routed (runner says fail).
  **Finding:** smallest MIM cell 1.14×1.14 µm = 1.95 fF > Ch 17's 0.98 fF unit → Ch 17 now says MOM (or 8 pF MIM).
- **Lab 15b** (`lab15_bioz_sg13.py`): single PMOS source + TG H-bridge returning to VCM, 150 kΩ in the reference
  electrode, .ic balanced blocking caps; reads 37.2 Ω −17.0° vs ideal square/square 38.0 Ω −15.7° (−2.1 %).
- **Lab 7** (\`lab7_comparator.py\`, MC ~15–60 min): StrongARM 4/1 µm pair; delay 0.38–0.66 ns fast / 4.1–5.4 ns
  low-noise (τ ≈ 40 ps); 0.08 / 1.06 pJ; σ_v 61 µV from Q_int; offset MC (triangle ramp, buffered NOR latch, 0.1 ns
  steps, 50 MHz MC clock — 1 ns steps gave wrong decisions) σ = 4.5 mV over 29 samples (latch mismatch; Ch 16 note
  added), thresholds 2 mV apart leaning away from previous decisions; \`--parse-only\`.
- **Lab 10** (\`lab10_scds.py\`, ~40 min, 3 cases in parallel): single-ended SC CIFB loop, TG switches, behavioural OTA,
  VREF 0.25 V (stands for ±0.5 V diff); SQNR at OSR 128: ideal 92.4, A0 60 dB/5 MHz 88.3, 40 dB 83.3, 0.5 MHz 84.5;
  swings match ideal after start-up (clip only in the first 9/3/123 cycles); \`--parse-only\`.
- **Lab 5** (\`lab5_chopper.py\`, ~40 min, 2 cases in parallel): TG choppers 4 kHz, 10 GΩ across C_fb (10 TΩ
  unchopped), behavioural amp (GBW 10 MHz, 1 mV offset, trnoise 30 nV/√Hz + 1/f amplitude 0.5u ≈ 200 Hz corner),
  servo 4 pF; gain 91.7/94.5; noise 4–100 Hz 0.35 vs 1.17 µVrms (fit out the tone AND the servo's settling
  exponential, else ~1.6 µV); ripple 1.2 mV; servo −1.500 V; Z_in 6.5 MΩ (time-weighted current!); \`--parse-only\`.
**All 15 labs are now complete.** Labs 1, 11, 12 run on real data (above). Possible next steps: Lab 13 on a
NinaPro file once the user has one; a transistor-level OTA for Labs 5/10; routing the Lab 14 array; the capstone.
**In progress (15 Nov; user asked for the fixes, the release steps and all optional extras; paused at the
5-hour usage limit).** Done and pushed: stale Ch 31 note removed; Fig 18.2 SAR async timing
(`figsrc/ch18_timing_svg.py`); **arrows**: user said arrows in big block figures were too compressed →
`tools/check_arrows.py` (flags marker-end shafts < 24 px; run it on every new diagram), all heads 7 px,
Fig 29.6 redrawn from `figsrc/ch29_testchip_svg.py`, and Ch 7, 11, 13, 19, 21, 22, 24, 27, 28, 29 diagrams
re-spaced (only the current-source symbols in ch28_readout/ch12_leadoff are short, by design);
**interactive SAR demo** in Ch 18 18.4 (`_includes/demos/sar.html`, included inside `{::nomarkdown}`;
binary vs radix 1.8, noisy fast decisions σ 4 LSB, 1000-input stats: binary rms 1.16 LSB worst 12,
radix 1.8 rms 0.45 worst 1.6); new Fig 21.2 level-crossing ADC (`figsrc/ch21_lc_arch_svg.py`, old
21.2 → 21.3) and Fig 12.3 DC/AC lead-off (`figsrc/ch12_leadoff_svg.py`).
**OTA (in progress):** `labs/spice/sg13_ota.py` = single-ended SG13G2 folded cascode (PMOS input,
bias network inside the subckt with ideal IB and B-source cascode gates), presets FAST (Lab 10) and
LOWNOISE (Lab 5). Results at IB = 1 µA, CL = 1 pF: FAST core 1.97 µA, A0 57.9 dB, UGF 1.96 MHz,
PM 78°, swing 0.37–0.86 V, white 106 nV/√Hz, 1/f corner 12.5 kHz; LOWNOISE (input 100/10, sinks and
mirror 2/20) A0 43.1 dB, UGF 1.24 MHz, PM 32° (irrelevant in Lab 5: β < 0.01, loop crossover
~10 kHz), white 82 nV/√Hz, corner 1.6 kHz, 1.06 µV/√Hz at 10 Hz, swing 0.46–0.76 V — the folding
sinks and mirror dominate the noise. Next: (1) Lab 10 `--ota transistor` using FAST (inp at VCM);
(2) Lab 5 `--ota transistor`: two LOWNOISE OTAs as a pseudo-differential pair, trnoise set from the
.noise fit (white + 1/f), report gain/ripple/Zin/noise against the behavioural run; (3) Ch 31 Lab 5
and Lab 10 text + numbers. Then: route the Lab 14 array, a capstone reference run with expected
numbers, the full-site check (light, dark, phone width), push and tag v0.1.
**Progress 15 Nov (second window):** Lab 10 `--ota sg13` done (85.3 dB SQNR, x1 squeezed to 0.27 V by the
OTA's 0.37–0.86 V swing; Ch 31 table + text updated). LOWNOISE OTA re-sized for gain (input 100/10, sinks
8/20, mirror 8/20, cascodes 16/4 and 32/4, dvn 0.1, dvp 0.15): A0 62.4 dB, UGF 0.99 MHz, white 93 nV/√Hz,
corner ~0.9 kHz, swing 0.44–0.83 V. Lab 5 `--ota sg13` = two OTAs pseudo-differential, trnoise from .noise;
first run gave gain 0.4 because the 1 MΩ/318 pF measurement filter loaded the OTAs → test-bench E-buffers
added (sg13 case only); rerun pending, then update Ch 31 Lab 5. Lab 14 `--route` reference solution DONE
(DRC 0, LVS 6/6 nets exact, Fig 31.1 `assets/figs/lab14_routed.png`). `labs/spice/capstone_chain.py`
(corners tt/ss/ff + real ECG 3 s / EEG 2 s as PWL through the Lab 5 LNA; run with `.venv/bin/python`)
running; then write its results into the Ch 31 capstone section (and maybe a figure from out/capstone.npz).
Demos DONE (shared `assets/css/demos.css`, `assets/js/demos.js`, `_includes/demos/assets.html`; BD.observe
draws synchronously first): Ch 4 mains (58 µVpp at the design point), Ch 6 NEF (0.43 µV at 2 µA), Ch 8 LNA,
Ch 9 chopper (0.272 vs 1.31 µVrms), Ch 11 anti-alias (31.9 dB), Ch 13 sampling, Ch 19 ΔΣ (84.3 dB 2nd
order), Ch 20 incremental (16.5 b at M = 1024, 8001-point sweep ±0.8), Ch 22 FFT leakage, Ch 24 Pan–Tompkins (100 %/100 % at 100 µVrms, fails at 3 bits or 400 µVrms), Ch 28 Cole/IQ
(42.3 Ω −12.0° at 50 kHz), Ch 29 budget playground (0.51 µVrms, 6.8 µW). All 13 demos (with Ch 18 SAR) done.
**Site check 15 Nov:** all 45 pages at 375 px in iframes: no broken images, no KaTeX errors, no raw Liquid or
maths, no horizontal overflow; 504 internal links/anchors resolve; light and dark mode checked on a demo page.
**Lab 5 + SG13G2 finding:** the OTA outputs sat at the rail because the 1000 µm² thin-oxide PMOS input gates leak
~60 pA, i.e. 0.6 V across 10 GΩ (the behavioural amp had no gate current; Ch 8 met the same leakage).
`--ota sg13` now uses Rfb = 1 GΩ (60 mV shift, corner 800 Hz < 4 kHz) and runs the chopped case only: no
resistor both passes 37 Hz unchopped and survives the leakage. Capstone: corners tt/ss/ff gain 91.7/91.7/91.8,
offset 2.7/2.9/2.4 mV, ripple 1.2 mV, Zin 6.5 MΩ, noise 0.35 µV; EEG (seizure onset, 2 s) SNR 31.1 dB, error
1.06 µVrms on 37.8 µVrms, gain 772, compared over 3–40 Hz against the designed 2 Hz servo high-pass.
**15 Nov (third window):** Ch 11 demo: fold shown as an arrowed arc to a hollow alias marker, band above fs/2 tinted;
Ch 13 demo: sample-rate slider (100 S/s–4 kS/s) and a "held output vs tone" rms readout. Lab 5 `--ota sg13`
result written into Ch 31 (gain 82.0, noise 1.82 µVrms, ripple 2.2 mV, Zin 6.4 MΩ; gate-leakage lesson).
Ch 3 gained, from a second pass over the course material as a checklist only (never cited or named): electrode
catalogue (floating, suction, flexible, dry pins, ear, needle, helical, subcutaneous, micro), Nernst for Ag/AgCl
(61 mV per decade of chloride at 37 °C), overpotential and polarisable vs non-polarisable materials, stratum
corneum and skin preparation, same-metal and lead strain-relief rules; all cited to Webster. Still open: the
capstone reference write-up in Ch 31 (EEG done; ECG run `cap_ecg` was restarted after Docker crashed). The
op-amp, biopotential-amplifier and signal-conditioning decks were not re-read in this pass (weekly limit).
**Second pass DONE (15 Nov, user asked):** op-amp deck (62 slides), biopotential-amplifier deck (52) and the
signal-conditioning PDF (50 pages; text via Ghostscript txtwrite in the EDA container, scratch copy deleted).
Everything substantive was already covered (Ch 4 interference and magnetic pickup, Ch 7 CMRR and resistor
mismatch, Ch 9 chopper duty cycle and residual offset, Ch 12 shielding, guarding, RLD, active electrodes, Ch 3
non-contact electrodes; input bias current in seven chapters); op-amp basics stay out by design. Added: Ch 4
opening paragraph on transmitted, interference and inherent noise (cited Webster).
Docker has 7.75 GiB: at most ~3 long ngspice runs at once (7 at once → exit 137, OOM); lab5 netlist now saves
only the vectors it needs.
**Interactive demos (user asked for many more, 15 Nov):** same pattern as `_includes/demos/sar.html`
(navy panel like the www.thebricd.org hero, scoped CSS, one IIFE, included inside `{::nomarkdown}`);
first move the shared CSS into `_includes/demos/base.html`. Planned: Ch 4 mains interference vs
imbalance/CMRR/RLD gain; Ch 6 noise and NEF calculator; Ch 8 Harrison LNA Bode plot; Ch 9 chopper
spectra (f_ch, 1/f corner, ripple); Ch 11 anti-alias order vs aliasing; Ch 13 aliasing and
quantisation; Ch 19 live ΔΣ noise shaping (order, OSR, SQNR); Ch 20 incremental ΔΣ (M, CI vs CoI);
Ch 22 coherent sampling and window leakage; Ch 24 Pan–Tompkins step-through with noise and bits;
Ch 28 Cole plot and IQ demodulation; Ch 29 noise/power budget playground. Check each at phone width
and in dark mode; no external libraries.
Original plan:
The outline has the lab table and a short section per lab. Write the set-up section, Lab 1 and
Lab 2 in full (goal, code, expected figure and numbers, questions); keep the anchors
(`{#lab-1}` … `{#lab-15}`, `{#setup}`, `{#capstone}`) because other pages link to them.

### Step 3 — Lab scripts in `labs/python/` and `labs/spice/`: ALL DONE (14 Nov 2026)
`lab1_biosignal_explorer.py` (wfdb optional, falls back to synthetic; CHB-MIT via `wfdb.rdrecord`
on the EDF — not tested here because wfdb is not installed in the anaconda env and nothing was
downloaded) and `lab2_electrodes_interference.py` (verified). Original plan:
- `lab1_biosignal_explorer.py`: load MIT-BIH record 100 (`wfdb.rdrecord('100', pn_dir='mitdb')`),
  a CHB-MIT EDF (e.g. `chb01/chb01_03.edf`, ~40 MB) and NinaPro (needs a manual download → accept
  a local `.mat` path); **fall back to `biosig.py` synthetic signals** if offline; plot traces and
  Welch PSDs; measure amplitude (`amplitude_stats`) and bandwidth (`band_edges`); write the
  student's version of the Ch 2 table to `labs/python/out/` (git-ignored).
- `lab2_electrodes_interference.py`: phasor model of body + electrodes + amplifier
  (`body_cm_voltage`, `cm_to_dm`, `required_cmrr_db`); inject 10 Vrms CM; sweep CMRR, Zcm and
  imbalance; add a behavioural right-leg drive (Vcm reduced by 1 + loop gain); plot interference vs
  CMRR and imbalance; print the required CMRR. Include a grounded-shield case in the Z_cm sweep
  (~100 pF/m of lead, about 30 MΩ at 50 Hz) against a driven shield, to match the Ch 4 pitfall
  box. Optional: `labs/spice/lab2_body.cir` for ngspice
  (ngspice-47 is installed via Homebrew).
- `data/fetch_data.py`: download helpers only.

### Step 4 — Appendices: DONE (14 Nov 2026)
Each page `parent: "Appendices"`; the index `has_children: true`, permalink `/appendix/`, and a
`nav_order` between the parts and References (move References to 8). Content:
A Formula sheet (NEF/PEF, kT/C, CMRR with imbalance, SQNR/ENOB, Walden/Schreier FoM, ΔΣ SQNR,
IQ |Z| and φ — the equations are already in the outline chapters); B Biosignal reference tables
(`SIGNALS` + electrode impedances); C Design-review checklists (AFE: noise incl. current noise × electrode impedance, CMRR incl. vs
frequency, offset, Zin, protection, RF-filter matching, RLD current limit, shield drive; ADC:
kT/C, matching, comparator noise, reference; layout: common centroid, guard rings, shielding of
high-impedance nodes); D Glossary (ExG, NEF, DRL, DSL, CCIA, NTF, OSR, ENOB, driven shield,
guard, active electrode, RF rectification…);
E Further reading (section 2 of the curriculum + AI-assistance disclaimer and corrections contact).
Add `appendices` to the `defaults` layout scope in `_config.yml`, and an Appendices card on the
home page.

### Step 5 — Check and publish (publishing done; checking and the tag are item 4 of "Now")
1. Preview (section 6), check every page in light and dark mode and at phone width.
2. Push to `main`; the Pages workflow deploys (Pages → Source is **GitHub Actions**; working since
   10 Nov). `v0.1` was tagged on 15 Nov 2026 at `f750250` (chapters 1–31); `v0.2` on 24 Nov at `2e99064` (all 33 chapters to the full standard).

## 5. Conventions and gotchas

- **Maths:** `$$...$$` (kramdown) inline or as its own paragraph; KaTeX renders the `\( \)` /
  `\[ \]` that kramdown writes. In tables, avoid `|` inside maths (use `\lvert \rvert`). Write
  ΔΣ, µV, Ω as Unicode in text and in front-matter titles (the menu cannot render maths).
- **Units:** plain text with a space: `1.5 µVrms`, `±300 mV`, `0.5–100 Hz`.
- **Boxes:** `<div class="tbox tbox-NAME" markdown="1">`, then `<div class="tbox-title">Title</div>`,
  a blank line, the Markdown content, a blank line, `</div>`. Names: keyeq, example, insight,
  pitfall, tryit, derivation, specnote, objectives, takeaways. Default titles: keyeq "Key
  equation · …", insight "What this means for your design", pitfall "Common pitfall", tryit "Try
  it in Python", specnote "Open-BioAFE target", objectives "In this chapter you will learn",
  takeaways "Key takeaways". Box titles are raw HTML: use `\(...\)` there for maths.
- **Links:** `[Chapter 6]({% link chapters/06_noise.md %})`, with `#anchor` after the tag for a
  section; the build fails on a missing file. Headings get automatic ids; add `{#id}` at the end
  of a heading for a stable one.
- **Citations:** `Name {% include cite.html keys="key1,key2" %}`. New references go at the **end**
  of `_data/references.yml` (numbers are positions in that file); the text field is Markdown.
- **Prev/next links** come from the `chapter:` number in each page's front matter (preface 0).
- **Figures:** draw with `figsrc/bricdstyle.py` (`FULL`, `FULL2`, `HALF`…); redraw with
  `cd figsrc && python chNN_figs.py`. Diagrams are hand-written SVG in `assets/figs/`.
- **Python:** use `~/opt/anaconda3/bin/python` (3.9, numpy 1.22, scipy 1.7, matplotlib 3.5).
  Homebrew pythons have no numpy. For the real-data labs use `.venv/bin/python` (wfdb 4.3.1,
  git-ignored; recreate from the anaconda python with `pip install wfdb matplotlib`).

## 6. Environment status (this Mac)

- **The local clone was deleted on 24 Nov 2026** (user's request, to save 3.4 GB). Clone again over SSH. The
  git-ignored folders were all regenerable: `.venv` (recreate as section 5 says), `data/physionet/` (the
  download commands are in the labs set-up), `labs/spice/char/` (3 GB of ngspice working files from
  `sg13_char.py`), `labs/spice/out/`, `labs/python/out/` (lab outputs). The preview entry `bioafe-jekyll` in
  `/Users/kithminrw/BRICD/.claude/launch.json` still points at `/Users/kithminrw/BRICD/biomedical-ic-design`,
  so clone back to that path to reuse it.

- No Ruby ≥ 3.1 on the Mac (system Ruby is 2.6), so preview in Docker (the `ruby:3.3` image is
  pulled; gems are cached in the `bioafe-gems` volume):
  `docker run --rm -p 4000:4000 -v "$PWD":/site -v bioafe-gems:/usr/local/bundle -w /site ruby:3.3 bash -c "bundle install && bundle exec jekyll serve --host 0.0.0.0 --force_polling"`
  → http://localhost:4000/biomedical-ic-design/. In an arm64 container bundler adds an
  `aarch64-linux` platform to `Gemfile.lock`; revert that (`git checkout Gemfile.lock`) before
  committing unless it is wanted.
- `gh` (GitHub CLI) is not installed. To watch a deploy, poll the public API:
  `curl -s https://api.github.com/repos/bricd-org/biomedical-ic-design/actions/runs?per_page=1`, then curl
  the live page to confirm the change is served.
- Headless Chrome (`/Applications/Google Chrome.app/…/Google Chrome --headless --screenshot`) works for
  page renders; its window is at least ~500 px wide and it does not scroll to `#anchors`, so crop a tall
  screenshot with PIL instead.
- ngspice-47 installed (Homebrew).

## 7. Known issues to clean up

- **Open:** no errors known (the section 2f demo mismatches were fixed 23 Nov, the Ch 27 snippet size and the Pelgrom √2 24 Nov). Everything
  marked RESOLVED or FIXED here is kept only as a record. Design work not simulated, and said so in the text: the
  bias-controlled pseudo-resistor (Ch 10, femtoampere replica currents) and its large-signal behaviour during
  fast-settle (Ch 33's recovery model is the linear, pessimistic case).
- **RESOLVED in Ch 12 (keep Table 1.2 in step in Ch 29):** the RLD (loop gain 100) cuts the Z_cm need to 11.4 MΩ. Original note — **Open design point from Ch 4:** with the standards' 40.7 kΩ imbalance and a 100 dB amplifier,
  90 dB effective CMRR needs Z_cm ≈ 1.9 GΩ at 50 Hz, about twice the "> 1 GΩ" goal in Table 1.2
  (Ch 1) and `SPEC`. Ch 4 says so in its specnote; settle it in the Ch 29 budgets and then update
  Table 1.2.
- Figure scripts find TeX Gyre Heros through `kpsewhich`; `bricdstyle.py` now also looks in
  `/Library/TeX/texbin`, because a non-login shell may not have it on PATH (plots otherwise fall
  back to DejaVu Sans).
- Some references in `_data/references.yml` are still uncited (they belong to later chapters);
  search `chapters/` for a key before assuming it is used.
- Outline polish (remaining outlines): key equations are placed after each outline chapter's first section (Ch 6 fixed when written; NEF
  box sits under "Noise sources" and repeats the formula in section 6.3); Ch 6 reading list says
  "Razavi (Chapter on noise)".
- `figsrc/bricdstyle.py` still carries SerDes eye-diagram helpers (harmless).
- **FIXED 19 Nov — bug, `biosig.spikes()` noise (found 18 Nov):** `spikes()` now scales the filtered noise by its measured std, so `noise_rms` is exact at any fs; `ch26_figs.py` no longer compensates; Ch 2 Fig 2.4 and Fig 26.3 redrawn; Ch 26 text updated (median estimate 8.20 µV, false alarms 0.88/0.12/0.013 and 0.66/0.069/0.004 per s, 77.2 %, 91.2 %, ψ noise 1.06σ²). Original note: it divides the filtered noise by 0.37, but the filter's rms gain
  is 0.614 at 30 kS/s (0.48 at 20 kS/s), so `noise_rms=8e-6` gives 13.3 µVrms (16.7 at 20 kS/s). Ch 2 Fig 2.4's
  "8 µVrms" caption inherits it. `figsrc/ch26_figs.py` compensates with `_noise_gain()`; if `biosig.py` is fixed
  (normalise by the measured std), remove that compensation and redraw Ch 2 Fig 2.4.
- **FIXED 24 Nov — mismatch:** Ch 27 budgeted spike snippets of 16 × 12-bit samples (0.53 ms at 30 kS/s); the Ch 26 specnote says
  48 × 8-bit (1.6 ms). Ch 27 now uses 48 × 8-bit; WE 26.5 still gives both (section 4 item 2).
- **Environment:** `~/opt/anaconda3` lacks `libmkl_core.1.dylib`, so scipy routines that call LAPACK
  (`CubicSpline`, `make_interp_spline`, `interp1d(kind="cubic")`, `welch(detrend="linear")`) abort. Use `splrep`,
  `PchipInterpolator`, constant detrending.

## 8. Reference data from the curriculum (the PDF is gone — this is the record)

**Hero:** kicker *OPEN-BIOAFE · IHP SG13G2 · 8-CHANNEL ExG FRONT-END*; title *Designing a
Biopotential Acquisition Chip from Scratch*; subtitle *A design tutorial for undergraduate and
early-graduate engineers building an open-source biomedical analog front-end and data converters
in 130 nm SiGe BiCMOS. Bioelectric signals, electrodes and safety, low-noise amplifiers, chopping,
SAR and ΔΣ ADCs, bioimpedance sensing, biosignal processing, the open-source flow, and hands-on
labs.*

**Key numbers (targets, to be confirmed by the Part II/III budgets):** 8 channels (ECG, EEG or
EMG, selectable bandwidth) · 0.5 Hz–1 kHz ExG band (spike mode to 7 kHz optional) · < 1.5 µVrms
input-referred noise, 0.5–100 Hz (EEG mode) · > 90 dB CMRR (above the ~89 dB the IEC ECG CMRR
test implies) · ±300 mV electrode DC offset tolerated · 12 b SAR / 16 b ΔΣ · < 10 µW/ch front-end
power. (`SPEC` in `biosig.py` holds the same numbers.)

**Spec sheet (Table 1.1)** (parameter · target · chapter): channels 8 selectable (1);
band 0.5 Hz–1 kHz, spikes to 7 kHz optional (2); noise < 1.5 µVrms 0.5–100 Hz EEG mode (2, 3, 6);
CMRR > 90 dB at 50/60 Hz (4); offset ±300 mV (3, 10); input impedance ≥ 2.5 MΩ per input,
common-mode goal > 1 GΩ at 50 Hz (3, 4); converters 12-b SAR for EMG/spikes and 16-b incremental
ΔΣ for ECG/EEG (13–20); front-end power < 10 µW/ch (6, 29); supply 1.2 V (5); process IHP SG13G2
130 nm SiGe BiCMOS (5, 30); optional bioimpedance (respiration) channel (28); data out SPI (27).

**Signal chain (Figure 1.1, 9 blocks):** Electrodes, body (Ch 2–4) → ESD + lead-off
(Ch 12) → Chopper LNA + DSL (Ch 5–10) → PGA + anti-alias (Ch 11) → splits to **12-bit SAR ADC**
(Ch 15–18 · EMG, spikes) and **Incremental ΔΣ ADC** (Ch 19–20 · ECG, EEG) → Decimation + feature
DSP (Ch 20, 23–27) → Data out (SPI/BLE · Ch 27). Right-leg drive (Ch 12 · CM feedback) loops from
the LNA back to the electrodes. Highlight the two converters (Part III). Drawn as
`assets/figs/signal-chain.svg` (Figure 1.1, also on the home page).

**Reading paths:** circuit = Part I → II → III → V; signal = Part I → IV → Ch 13–14 → V;
converter-only = Ch 13–22 + Labs 6–10 (already in the Preface figure).

**Labs (15, three tracks + capstone):**

| Lab | Track | Chapters | What you do | Deliverable |
|---|---|---|---|---|
| 1 Biosignal explorer | A Python | 2 | Load MIT-BIH, CHB-MIT, NinaPro with wfdb/MNE; plot traces and PSDs; measure amplitude and bandwidth | Your version of the Ch 2 amplitude-vs-bandwidth table |
| 2 Electrodes and interference | A | 3–4, 12 | Netlist body, Randles electrodes, 51 kΩ‖47 nF imbalance; inject 10 Vrms mains CM; sweep CMRR and Zin; add right-leg drive | Interference vs CMRR and imbalance; required CMRR |
| 6 Ideal ADC and spectral testing | A | 13–14, 22 | Quantise sines; coherent sampling, windows; SNDR, SFDR, ENOB; histogram DNL/INL with cap mismatch | Reusable `adctest.py` |
| 9 ΔΣ by design | A | 19–20 | 1st/2nd/3rd-order NTFs with python-deltasigma; SQNR vs OSR; incremental mode; fixed-point CIC | NTF, coefficients and decimator for the ECG/EEG channel |
| 3 Devices in weak inversion | B SG13G2 | 5–6 | gm/ID, flicker noise vs W·L, HBT vs MOS input noise | Lookup tables and noise plots (reused in 4–5) |
| 4 The Harrison LNA | B | 6, 8 | Capacitive-feedback OTA amp with pseudo-resistors; AC, noise, transient; NEF | LNA meeting spec; NEF vs bias current |
| 5 Chopper amplifier | B | 9–10 | Input/output choppers + DC servo loop; 1/f removal, ripple, Zin loss; ±300 mV offset | Before/after noise PSD, ripple, Zin plots |
| 7 StrongARM comparator | B | 16 | Design; Monte Carlo offset; transient-noise input noise; energy/decision | Comparator with offset and noise numbers |
| 8 SAR ADC | B | 15, 17–18 | Bootstrapped S/H, monotonic CDAC, Verilog SAR logic; mixed-signal sim; `adctest.py` | 10–12-b SAR with ENOB and FoM |
| 10 Switched-capacitor ΔΣ | B | 20 | Lab 9 loop with SC integrators and 1-bit quantiser vs ideal | Transistor-level spectrum and SQNR |
| 15 Bioimpedance IQ readout | B | 28 | Python: Cole tissue, tetrapolar, digital IQ, |Z|/φ vs f, respiration ΔZ on ECG; then SG13G2 OTA current source + square-wave IQ demodulator | Cole plot, ΔZ resolution vs current, analog vs digital IQ error |
| 11 ECG chain end-to-end | C Python | 24, 29 | MIT-BIH + Noise Stress Test through behavioural AFE+ADC; Pan–Tompkins | QRS sensitivity/PPV vs ADC bits and input noise |
| 12 EEG seizure detection | C | 25, 27 | Band-power features on CHB-MIT; simple classifier; reduced word length and rate | Latency/accuracy vs bits and power proxy |
| 13 EMG gesture recognition | C | 26 | MAV/WL/ZC/SSC on NinaPro; LDA/SVM; fixed point | Accuracy vs channels, rate, resolution |
| 14 Layout to GDS | C* | 30 | Comparator and CDAC in KLayout; DRC/LVS/PEX with JKU template; post-layout sim | Clean DRC/LVS, post-layout vs schematic |

(*The curriculum lists Lab 14 under Track C; it is a layout lab.) **Capstone — one Open-BioAFE
channel:** Lab 5 + PGA + Lab 8 (SAR) or Lab 10 (ΔΣ), optionally Lab 15; verify across corners;
feed real ECG/EEG through the transistor-level chain via ngspice PWL sources; report against the
key numbers. Best designs → IHP OpenMPW submission.

**Build order (stages; stage 1 is the current release):**
1. Home, Preface, Part I with Labs 1–2. 2. Ch 13–14, 19 with Labs 6, 9. 3. Part II with Labs 3–5.
4. Rest of Part III with Labs 7, 8, 10. 5. Part IV incl. bioimpedance with Labs 11–13, 15.
6. Part V, Lab 14, capstone, appendices; tag v0.1.

**Resource URLs (verified):** IHP-Open-PDK github.com/IHP-GmbH/IHP-Open-PDK · JKU template
github.com/iic-jku/ihp-sg13g2-ams-chip-template · IHP Analog Academy
github.com/IHP-GmbH/IHP-AnalogAcademy (8-bit synchronous SAR, starts from a dynamic comparator) ·
JKU SKY130 12-b SAR github.com/iic-jku/SKY130_SAR-ADC1 · TWEPP 2024 talk
indico.cern.ch/event/1381495/contributions/5988502/ · MEDTEQ CMRR and Zin articles (in
`core.bib`). Datasets: physionet.org/content/mitdb, /nstdb, /chbmit; ninapro.hevs.ch.

## 9. Open questions for the user

- ~~Keep Lab 14 in Track C or move it to Track B?~~ **Decided 16 Nov: keep it in Track C.**
- NinaPro downloads may need registration: is a "bring your own file + synthetic fallback"
  approach acceptable for Lab 1/13? (That is how Labs 1 and 13 work now; no answer yet.)
- ~~Section 2f mismatches: decide case by case?~~ Done case by case on 23 Nov; chapter text changed in
  Ch 9 (1.29 → 1.32 µVrms unchopped), Ch 20 (four → eight times), Ch 22 (Hann sentence), Ch 27 (30 → 46 µW)
  and the demo intros of Ch 19, 24, 31 and 33. The user may want to skim those before pushing.
- ~~Tagging?~~ **Done 24 Nov:** `v0.1` (15 Nov, `f750250`, chapters 1–31) and `v0.2` (24 Nov, `2e99064`, the
  finished release; user's request). The labels on the site say v0.2.
- ~~Reset switch and bias-controlled servo pseudo-resistor: specs or advice?~~ **Decided 24 Nov: in the specs**
  (Ch 8, Ch 10, Ch 29 specnote and Table 29.1; section 2g). Fig 29.1 is block-level and unchanged.
