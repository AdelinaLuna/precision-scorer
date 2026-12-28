# Existing systems that score precision paper targets from images or video

## Which open-source repos score bullet/pellet holes from camera images?

### Takeaway
Small hobby projects exist, mostly classical OpenCV (frame differencing plus ring-based calibration); YOLO projects exist but report little or no accuracy. None found handles a camera-on-CRT feed, and none shows accuracy validated against gauged real targets.

### Cited Findings
Classical CV
- **mikedao/spotter** (closest design): webcam on paper card, 10 m air pistol/rifle. Python + OpenCV engine, Rails 8.1 web app. Fits an ellipse to the black aiming mark, then fits all printed ring lines to solve perspective plus two lens-distortion terms per frame. Each new shot is compared with an earlier frame registered through target geometry. Optional microphone trigger, plus a check about once a second. — [README](https://github.com/mikedao/spotter)
- spotter licence PolyForm Noncommercial 1.0.0 (no commercial use). 170 commits, 1 star, no dates shown. — [README](https://github.com/mikedao/spotter)
- spotter self-reported accuracy: synthetic worst case 0.018 mm (budget 0.2 mm); geometry noise 0.003 mm with real cameras 30-37 deg off-axis; ring-fit residual on real cards 0.08-0.20 mm RMS; ring matched shooter's call on 9 of 10 shots on an unseen card. Real-shot decimal scores not verified against physical measurement; author calls it work in progress. — [README](https://github.com/mikedao/spotter)
- **NihalRoundhal/RIFLE-SCORE**: Python (FastAPI + OpenCV), 10 m air rifle, live webcam. Diff against reference frame captured at reset (threshold 30, min/max blob area); HoughCircles calibration. MIT. 10 commits, 0 stars. No accuracy figures, overlap not addressed. — [repo](https://github.com/NihalRoundhal/RIFLE-SCORE)
- **Tks-akiray/Skjutapp**: browser PWA, TypeScript (from file layout), OpenCV.js in Web Worker, post-shot photos; README search summary lists ISSF 25/50 m pistol and 50 m rifle targets with manual correction. Black-hat (dark holes on white) and top-hat (light holes in black), shape checks, rejects printed numbers, splits overlaps, homography correction. No licence file seen; 4 commits. Tuned on synthetic photos, not yet on real set; ring-line residual about 0.1-0.5 mm. — [repo](https://github.com/Tks-akiray/Skjutapp)
- **drcmda/lane_tracking**: uses existing 50 m range camera; author says it does not replace certified electronic scoring (search summary only, repo not opened). — [repo](https://github.com/drcmda/lane_tracking)
- **mikedao/target-scoring-spike**: photo-based spike, splits double holes when cores are far enough apart, no automatic calibre detection (search summary only; direct fetch returned 404). — [repo](https://github.com/mikedao/target-scoring-spike)
- **Nonkeydonk/splatt2**: not hole detection; tracks barrel aim with ArUco markers, detects shot by sound (search summary only). — [repo](https://github.com/Nonkeydonk/splatt2)

Learned
- **janmaciazek98-cell/target-ml**: OpenGL synthetic-data generator, YOLO training, real-time Android inference (NCNN). No accuracy reported, no licence file visible, 55 commits, 0 stars. — [repo](https://github.com/janmaciazek98-cell/target-ml)
- **newstonnate-png/bullet-hole-yolo-train**: single-class YOLO; phase 1 pretrain on public hole datasets, phase 2 fine-tune on 200-400 frames from own camera and target; ONNX export (search summary only; licence not checked). — [repo](https://github.com/newstonnate-png/bullet-hole-yolo-train)
- **keybug18/ml-target-recognition-and-scoring**: compares YOLOv9, AdaBoost, Mask R-CNN on scanned cards; README reports YOLOv9 91% precision, 89% recall (self-reported, search summary only). — [repo](https://github.com/keybug18/ml-target-recognition-and-scoring)
- Roboflow dataset "Kanat2.0 YoloV11": 556 annotated target/hole images, pre-trained model, listed Public Domain (search summary only). — [dataset](https://universe.roboflow.com/kanat-hefkh/kanat2.0-yolov11-bullets-targets-and-boards)

Academic
- Ali & Mansoor (UWA), computer-vision scoring: overlaps handled by pixel-area threshold; 98.3% bullet-count accuracy on 100 target images (from search summary). — [paper](https://www.researchgate.net/publication/238513937_Computer_Vision_based_Automatic_Scoring_of_shooting_targets)
- Porto (U.Porto) real-time image-based scoring: scores multiple holes only if not overlapping; a companion version proposes Hough Transform to separate overlaps and reports 99% detection, 92% after eliminating false positives (wording ambiguous; search summary only, full text not retrievable). — [paper](https://ijooes.fe.up.pt/index.php/upjeng/article/download/2183-6493_0011-002_002735/990), [thesis](https://repositorio-aberto.up.pt/bitstream/10216/160791/2/681549.pdf)

### Inferences
- The recurring classical pipeline is: rectify from ring geometry, difference against previous registered frame, morphology, fit known-diameter circle. It matches the "one shot from a clean target" constraint well.
- spotter is the best design reference; its noncommercial licence restricts code reuse.
- Sub-0.1 mm figures come from synthetic or geometry-only tests and will not transfer to a CRT feed, where TV line resolution and tube curvature dominate.
- A learned detector needs own-setup data; no public dataset found matches CRT-displayed targets.

### Gaps
- Last-commit dates were not visible on any fetched repo page, so maintenance status is unknown. GitHub API search was unavailable (auth error).
- Source code was not inspected; README claims only.
- freETarget (open-source, acoustic, not camera) details not verified: [TargetTalk thread](https://targettalk.org/viewtopic.php?f=6&amp=&t=62353).

## Which commercial camera-based or electronic scoring systems exist?

### Takeaway
Three classes: live cameras on paper (PulseAim, IllumiShot, SpotterCam, roughly hundreds to thousands), post-shot scanners/photo apps (Orion from $1230, TargetScan about USD 18), and electronic targets (ShotMarker, DISAG, SIUS, Megalink, thousands per lane). No product found that scores from a TV/monitor feed.

### Cited Findings
Live camera on paper
- **PulseAim Portable**: tripod camera on paper target plus phone app, works offline; only PulseAim/self-printed/B8c targets; guaranteed 7-20 yd, 25 yd with optimal lighting; no accuracy figures; price now "Contact for Pricing". — [vendor](https://www.pulseaim.com/portable). An earlier search summary showed $699, or $399 plus monthly service — [vendor home](https://www.pulseaim.com/) (conflicting/possibly outdated).
- **SpotterCam** (beta): camera marks and numbers each new hole; microphones cross-check ("the camera sees every hole; the microphones check the detection"); shot heard without new hole is flagged; user calibrates then arms; any call confirmable/correctable by one tap; old holes crossed out on new round; no internet needed. Reports distance from centre and clock position. CAD 3,990 to 12,765. — [vendor](https://spottercam.com/)
- **IllumiShot**: Android app on an HTTP camera image; user taps "Find New Shots"; user-defined score zones; "Flash New Shots" backup when auto marking fails; paper must be on rigid cardboard backer and not move. Price not on page. — [vendor](https://www.illumishot.com/)
- Long-range target cameras (LongShot LR-3, Bullseye) stream to an app; shot marking is largely user-triggered, not automatic. — [TFB review](https://www.thefirearmblog.com/blog/2019/12/19/tfb-review-longshot-lr-3-long-range-target-camera/), [LongRangeOnly review](https://www.longrangeonly.com/bullseye-camera-long-range-edition-review-justin-hyer/)

Post-shot scan or photo
- **Orion (Scopos)**: scans paper targets; measures bull centre to hole centre. Vendor claims accuracy better than 0.1 mm. Club bundle from $1230 depending on scanner. — [vendor](https://scopos.tech/pages/orion), [costs](https://www.scopos.tech/faq/orion/orion-costs/). Press write-up gives 0.04-0.10 mm single-shot — [AccurateShooter](https://bulletin.accurateshooter.com/?p=35245). Vendor support page addresses why rescanning the same target can give different scores — [support](https://support.scopos.tech/if-i-scan-and-score-the-same-t.html).
- **DISAG RM IV**: dedicated target scoring machine; no specs or price retrieved. — [reseller](https://www.gehmann.com/en/156-DISAG-RM-IV-target-scoring-machine/BFA4602962894ED783F8C7FCB00F580C)
- **TargetScan**: phone app scoring from a photo, supports ISSF 50 m smallbore rifle; about GBP 17.99 / USD 17.99 / EUR 20. — [App Store](https://apps.apple.com/gb/app/targetscan-pistol-rifle/id448045769), [comparison](https://targetshootingapp.com/wiki/Comparison_of_target_shooting_software/)
- TargetIQ and TargetLog: on-device photo scoring apps. — [TargetIQ](https://targetiq.app/), [TargetLog](https://target-log.net/)

Electronic targets
- **Athena NC100**: camera per target with local CPU; USD 1400 per firing point (article several years old). — [Hard Air Magazine](https://hardairmagazine.com/news/athena-a-line-of-affordable-electronic-scoring-targets-for-airgun-use/)
- **ShotMarker**: acoustic (not camera); ShotMarker One USD 799. — [vendor](https://autotrickler.com/products/shotmarker-one). A forum claim says it does not work with subsonic bullets (unverified). — [forum](https://www.m14forum.com/threads/shotmarker-e-target-review.475984/)
- **DISAG OpticScore** (optical) and **SIUS** 25/50 m electronic targets are sold for 50 m; no unit price found. — [DISAG listing](https://best-targets.com/overview/electronic-targets-disag-10m50m-opticscore), [SIUS listing](https://best-targets.com/overview/electronic-targets-sius-25m50m-ls-hs-s-2550)
- **Megalink**: old forum estimates about USD 1300 to 3500 (2011-era, anecdotal). — [TargetTalk](https://www.targettalk.org/viewtopic.php?t=29814)

### Inferences
- "Camera detects, audio confirms, human can override, unmatched shot flagged" (SpotterCam) is a useful pattern for unofficial live scoring.
- An offline laptop app scoring an existing target-monitor feed appears to be an unfilled niche, but the search was not exhaustive.

### Gaps
- No reliable current prices for SIUS, DISAG, Megalink scoring hardware.
- No vendor among live-camera products publishes accuracy or test method.
- Nothing found on scoring from CRT/analog video capture (interlace, scanlines, tube geometry).

## What did they find hard?

### Takeaway
Overlapping and torn holes, lighting/glare, perspective and card flatness, and printed numbers or holes in the black. Starting from a clean target with one shot removes most overlap problems.

### Cited Findings
- Torn paper: pellets tear holes 7-13 mm long, so the mark is sometimes a judgement call; near-line shots are flagged for the shooter. — [spotter](https://github.com/mikedao/spotter)
- Overlap: fitting a known-diameter circle to the round part of the edge cut synthetic error at 2 mm separation from 0.61 to 0.04 mm; unproven on real cards. — [spotter](https://github.com/mikedao/spotter)
- Ragged single-hole groups are only estimated (count capped at 8); split overlaps are marked "to check". — [Skjutapp](https://github.com/Tks-akiray/Skjutapp)
- Perspective: without correction, 10-ring centre was about 1.8 mm off at 37 deg; with ring-based solve tested to 45 deg. Card bow up to about 0.4 mm off-axis. — [spotter](https://github.com/mikedao/spotter)
- RIFLE-SCORE requires camera perpendicular to target and even light without reflections. — [repo](https://github.com/NihalRoundhal/RIFLE-SCORE)
- Lighting aid: white sheet 1-2 cm behind card, side-lit, makes holes bright, including in the black. — [spotter](https://github.com/mikedao/spotter)
- Hard sunlight on thin paper: about half of holes expected found; holes over a white backer mostly missed on white paper; hole on a printed number can be merged or missed. — [Skjutapp](https://github.com/Tks-akiray/Skjutapp)
- Target must be rigid and not move. — [IllumiShot](https://www.illumishot.com/), [spotter](https://github.com/mikedao/spotter)
- Camera exposure/controls settable only on Linux/Raspberry Pi in spotter (not macOS; Windows unsupported). — [spotter](https://github.com/mikedao/spotter)

### Inferences
- With a CRT source, lock capture exposure and integrate several frames to suppress scanlines/flicker (engineering judgement, not sourced).
- Lens/tube distortion can be solved from the printed rings, as spotter does for lenses; CRT geometry is not a pure lens model, so local residuals may remain.

### Gaps
- No source quantified error from scoring a video monitor image.

## ISSF rules for 50 m rifle geometry

### Takeaway
10 ring 10.4 mm, inner ten 5 mm, then +16 mm per ring to 154.4 mm; touching the outer edge of a ring scores the higher value; doubtful holes are gauged, overlapping/torn ones use a transparent overlay. Range-side scores of 50 m paper rifle events are officially "preliminary".

### Cited Findings
Rule 6.3.4.2, 50 m rifle target (German print of ISSF rules, edition 2013, 3rd printing 06/2016) — [PDF](https://www.zielsport.at/fileadmin/Sport/Sparten/Scheiben-KK.pdf)

| Ring | Diameter mm | Tolerance mm |
|---|---|---|
| Inner ten | 5.0 | ±0.1 |
| 10 | 10.4 | ±0.1 |
| 9 | 26.4 | ±0.1 |
| 8 | 42.4 | ±0.2 |
| 7 | 58.4 | ±0.5 |
| 6 | 74.4 | ±0.5 |
| 5 | 90.4 | ±0.5 |
| 4 | 106.4 | ±0.5 |
| 3 | 122.4 | ±0.5 |
| 2 | 138.4 | ±0.5 |
| 1 | 154.4 | ±0.5 |

- Black 112.4 mm (±0.5); ring line thickness 0.2-0.3 mm; minimum visible card 250 x 250 mm; values 1-8 printed horizontally and vertically, 9 and 10 unnumbered; 200 x 200 mm insert centres allowed. — [same PDF](https://www.zielsport.at/fileadmin/Sport/Sparten/Scheiben-KK.pdf)

Paper target scoring annex (edition 2022, first print 01/2023) — [ISSF Annex, EN/HU](https://old.hunshooting.hu/sites/default/files/2024-03/ISSF%202023%20Annex%20-%20Rules%20For%20Paper%20Target%20Scoring.pdf). All bullets below are from it.
- 1.1.2: ring dimensions are measured to the outside edge of the ring line.
- 5.2.1: hole is scored the highest value of any zone or ring it hits or touches; decided by whether the hole or an inserted plug gauge touches any part of the outside edge of the scoring ring. Only stated exception: air rifle inner tens.
- 5.2.2: disputed shots must be determined by gauge or other device, target horizontal. 5.2.5: gauge inserted only once, by a Jury member.
- 5.2.3: if a nearby hole, badly torn hole or overlap hampers the gauge, use a flat transparent overlay with an engraved ring of the appropriate size.
- 5.2.4: two scoring officials disagreeing go to the Jury. 5.1.4: a second official checks shot values and inner tens.
- 1.3.2: full ring values, or decimals only with approved electronic scoring.
- 1.4.3: smallbore gauge 5.60 mm (+0.05/-0). 1.4.4: 4.5 mm inward gauge 4.50 mm (+0.05/-0), listed for air rifle/pistol low rings only.
- 2.3.2: 50 m ranges must allow target change after every shot.
- 5.1: 50 m rifle paper targets are scored in the RTS office; all results scored at the range are preliminary. 3.2(c): register keeper records the preliminary value of every shot.

### Inferences
- Touch rule as maths: score ring N if centre distance d <= (ring diameter + pellet diameter)/2. For 4.5 mm on this target: inner ten d <= 4.75 mm; 10 d <= 7.45; 9 d <= 15.45; then +8.0 mm per ring (8: 23.45, 7: 31.45, 6: 39.45, 5: 47.45, 4: 55.45, 3: 63.45, 2: 71.45, 1: 79.45). For 5.6 mm: inner ten 5.3 mm, 10 8.0 mm; the 5.3 mm figure matches a forum calculation ([TargetTalk](https://targettalk.org/viewtopic.php?p=100362)).
- 4.5 mm pellets on 50 m rifle rings is not an ISSF event; the gauge diameter (4.5 vs 5.6) must be configurable and confirmed with the club.
- "Preliminary" labelling of live camera scores matches ISSF terminology; one shot per clean target matches 2.3.2 practice.
- Margin: an error of 1 mm in hole centre is 1/8 of a ring step; only shots within the system's measured error of a boundary need human review, so report that flag.

### Gaps
- Current (2025/2026) ISSF rulebook text for 6.3.4 and the annex was not verified; dimensions are from the 2013/2016 print and may have been reissued. An English 2023 rifle rules PDF ([link](https://www.swissshooting.ch/media/qtbpsjwk/20230619_issf_2023-rifle_rules.pdf)) was fetched but its text could not be extracted.
