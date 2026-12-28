> Raw research note. Correction: 154.4 mm is consistent with the ring step (10.4 + 9 x 16); any mention of 155.5 mm is an arithmetic error.

# Classical CV for detecting new pellet holes from CRT / composite video

## Rectification: rings, homography, CRT curvature, aspect stretch

### Takeaway
Calibrate once from the clean-target frame: find ring edges, seed from an ellipse fit, then solve for one mapping (homography plus radial terms) that sends all ring edges to circles of known radius. A single ellipse is not enough, and OpenCV has no one call that does this whole step.

### Cited Findings
- OpenCV `fitEllipse` (Fitzgibbon 1995), `fitEllipseAMS` (Taubin 1991) and `fitEllipseDirect` (Fitzgibbon 1999) fit ellipses to 2D point sets and return a RotatedRect; at least 5 points are needed; usual flow is findContours then fit per contour - [OpenCV fitellipse sample](https://docs.opencv.org/4.x/d9/d73/samples_2cpp_2fitellipse_8cpp-example.html)
- `findHomography` estimates the perspective transform between two planes (signature differs between releases) - [OpenCV calib3d](https://docs.opencv.org/3.4/d9/d0c/group__calib3d.html)
- Imgproc transforms include `warpPolar` (polar / semilog-polar remap) - [OpenCV imgproc transform](https://docs.opencv.org/4.1.0/da/d54/group__imgproc__transform.html)
- Concentric circles can be used to recover the projected centre (cross-ratio, radii not required) and the vanishing line - [VISAPP 2006](https://www.scitepress.org/Papers/2006/13625/13625.pdf) (search snippet only)
- Coplanar conic configurations, including concentric circles, have homography ambiguities that need extra constraints to pick the physical solution - [Cai & Wu 2018](https://link.springer.com/content/pdf/10.1186/s41074-018-0050-y.pdf) (search snippet only)
- A Brno 2021 bachelor thesis locates the black aiming disc, fits an ellipse, uses `findHomography` on ellipse points and warps the scoring circles; it stabilises with FFT cross-correlation - [Hole detection thesis, VUT](https://www.fit.vut.cz/study/thesis-file/23984/23984.pdf)
- Another pipeline uses ORB features plus homography to bring each target image into a common frame - [arXiv 2601.17062](https://arxiv.org/html/2601.17062v1)
- CRT raster geometry can show pincushion distortion (largest stretch in corners), usually only partly corrected, plus residual and yoke-alignment errors - [US patent 3962602 and related](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/3962602) (search summary across several patents), [US 6894731](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/6894731)

### Inferences
- Proposed steps: (1) clean frame = median of 30-60 frames; (2) `cvtColor` to luma, `adaptiveThreshold`/`Canny` + `findContours`, `fitEllipse` on the black-disc boundary and each visible ring; (3) initial affine from the outer ellipse; (4) nonlinear least squares (e.g. SciPy) over homography + k1,k2 radial term so sampled edge points land at known radii; (5) store one `remap` table and apply it to every frame.
- Aspect stretch (capture pixel aspect, TV width adjustment) is affine, so the homography absorbs it. No separate step.
- Curvature + lens + raster distortion need no separate physical models: fit them jointly on the rings, which cover the scoring area. Errors outside the outer visible ring are unconstrained.
- Concentric circles leave in-plane rotation free. Irrelevant for ring value; matters only for clock-direction reporting (assume upright, or click one mark).
- Do not take the ellipse centre as the target centre under strong perspective; the fit over several rings handles this.
- Manual fallback (click 4+ points on a ring) is cheap and worth keeping when auto-fit fails on a low-contrast feed.
- Calibration is invalidated if camera, TV controls or target-camera move. Re-check ring overlay each new clean target.

### Gaps
- No source found on rectifying a printed target shown on a CRT through a second camera (double projection).
- `createThinPlateSplineShapeTransformer` / `calibrateCamera` suitability for CRT curvature not verified.
- Full text of the two concentric-circle papers not read. docs.opencv.org refused direct fetch (403), so OpenCV claims rest on search result summaries.

## CRT artifacts: scan lines, moire, rolling band, tint, deinterlacing

### Takeaway
With the target static between shots, temporal median/mean over about 0.5-2 s plus an exposure locked to whole field periods removes most time-varying artifacts. FFT notching and deinterlacing are second-line fixes; direct capture avoids the screen artifacts altogether.

### Cited Findings
- PAL-M: 525 lines, field rate about 59.94 Hz, frame about 29.97 fps, 4.2 MHz video bandwidth, colour subcarrier 3.575611 MHz; not compatible with 625-line PAL - [Wikipedia PAL-M](https://en.wikipedia.org/wiki/PAL-M)
- Roll bars come from mismatch between camera exposure/frame timing and CRT refresh; tune shutter to about 1/60 s (one user settled on 60.1) - [Jeff Geerling 2025](https://www.jeffgeerling.com/blog/2025/recording-vintage-crts-modern-sony-mirrorless-camera/); [UCL Slade](https://www.ucl.ac.uk/slade/know/3751)
- V4L2: set exposure to manual before setting absolute exposure (changes under auto mode are undefined/ignored); exposure is limited by frame interval - [kernel V4L2 camera controls](https://docs.kernel.org/6.15/userspace-api/media/v4l/ext-ctrls-camera.html)
- OpenCV `CAP_PROP_AUTO_EXPOSURE` values are backend/camera specific; users report it failing to lock while `v4l2-ctl` worked - [TechOverflow](https://techoverflow.net/2022/11/01/how-to-set-v4l2-exposure-to-manual-mode-in-opencv-python/), [OpenCV Q&A](https://answers.opencv.org/questions/214930/revisions)
- OpenCV periodic-noise tutorial: find spikes in the power spectrum, apply notch-reject filters, inverse transform - [OpenCV tutorial](https://docs.opencv.org/4.x/d2/d0b/tutorial_periodic_noise_removing_filter.html)
- FFmpeg `bwdif` is a yadif-derived deinterlacer with field-parity options - [FFmpeg vf_bwdif source](https://ffmpeg.org/doxygen/7.1/libavfilter_2vf__bwdif_8c_source.html)

### Inferences
- Exposure: use 1/59.94 s (16.7 ms) or 2x (33.4 ms); V4L2 absolute exposure is in 100 us units, so about 167 or 334. The residual slow beat is removed by averaging. Brazil 60 Hz mains flicker from room light is near the same period.
- Lock exposure, gain, white balance and focus. Auto modes change the background and break differencing.
- Moire: first fix physically (slight defocus, change distance or a few degrees of rotation). Moire is static if the rig is static, so reference subtraction cancels much of it, whereas averaging alone does not.
- Scan lines: small vertical Gaussian blur after capture at higher than source resolution.
- Tint: work on luma only; the target is black/white. From composite capture, luma extraction also reduces chroma crosstalk (dot crawl), which averaging further suppresses.
- Deinterlacing: for a static scene, weave (full 480 lines) is best; combing appears only during motion, which settling detection discards. Do not use single-field or blending modes that halve vertical detail.
- Reflections and room lighting on the CRT glass are a real error source; hood or shade the TV.

### Gaps
- No source quantifying temporal-averaging gain on CRT footage, or on webcam rolling-shutter behaviour with CRTs specifically.
- No source on whether a given laptop webcam exposes manual exposure.
- If the upstream source is not a CRT-era camera (e.g. a modern camera converted to composite), field rate and interlace may differ; identify the actual chain on site.

## Shot detection: differencing, settling, jitter, hole through hole

### Takeaway
Use event-based differencing against the last accepted state (not a free-running background model): wait for motion to stop, register, subtract, threshold, filter blobs by pellet size. A pellet passing fully through an existing hole leaves no visible change and cannot be detected by vision.

### Cited Findings
- Brno thesis (25 m / 50 m pistol targets, live camera, OpenCV): KNN background subtraction alone gave 1,879 detections for 18 real hits (99.0% false positives); adding area limits, previous-frame persistence, cropping and stabilisation still left 868 detections for 15 hits (98.3%); IoU de-duplication cut it to 37 (59.5%); aspect-ratio filter to 18 (5.6%); fill-ratio filter gave 17 of 17 with 0 false positives on that one sample video - [VUT thesis, Table 3.1](https://www.fit.vut.cz/study/thesis-file/23984/23984.pdf)
- Same thesis: persistence check (object must appear in the previous frame) rejects transients at one frame delay; grouped hits are often detected as one; it was scoped to not handle grouped hits; camera must stay in place for a round - [VUT thesis](https://www.fit.vut.cz/study/thesis-file/23984/23984.pdf)
- `findTransformECC` does intensity-based alignment (translation, Euclidean, affine, homography), accepts a mask, refines an initial guess, throws if it does not converge - [OpenCV video docs](https://docs.opencv.org/3.4/dc/d6b/group__video__track.html), [image_alignment sample](https://docs.opencv.org/4.x/dd/d93/samples_2cpp_2image_alignment_8cpp-example.html)
- A YOLOv8 pipeline separates new from old holes by box IoU > 0.5 against the previous image; it has no dedicated handling for overlapping holes; end-to-end accuracy was 40.3% (detection mAP50 97.0%) - [arXiv 2601.17062](https://arxiv.org/html/2601.17062v1)
- A 2024 Porto master's dissertation reports a real-time ISSF air rifle scorer (perspective transform, ring detection, differencing), about 1 s shot-to-display and 98.3% "efficiency" (direct camera on target; search summary only, PDF exceeded fetch limit) - [U.Porto repository](https://repositorio-aberto.up.pt/bitstream/10216/160791/2/681549.pdf)

### Inferences
- State machine: IDLE -> motion (mean abs diff above noise) -> SETTLING (N consecutive quiet frames, about 0.5-1 s) -> median of quiet window -> register to reference (translation/Euclidean ECC on ring edges, masking holes) -> `absdiff` -> threshold at k x per-pixel noise sigma from the clean window -> morphology -> `findContours`/`connectedComponentsWithStats` -> accept blob with area near pellet area -> score -> new reference.
- Difference must be signed or two-sided: a hole is light-on-black or dark-on-white depending on backing and lighting.
- One shot from a clean target removes most of the thesis's problems: expect exactly one new compact blob; zero or several means ask the operator.
- Partial overlap: the new area is a crescent. Fit a circle of known pellet radius to the new boundary arcs (e.g. maximise match of "old union candidate disc" against the current mask); flag low confidence.
- Full overlap: no new pixels (or only slight tearing). Report "no visible new hole" after a confirmed shot and let the human decide; a trigger (sound/operator click) is needed to know a shot happened.
- Global differencing also fires on TV brightness drift and OSD; normalise mean/contrast on ring regions before subtracting.

### Gaps
- No source found giving measured accuracy for hole detection from TV/composite video.
- `phaseCorrelate` not verified in this research (thesis used its own FFT cross-correlation).
- Torn-paper appearance at 4.5 mm through this video chain is untested; needs on-site samples.

## Direct capture: composite-to-USB devices, Linux and Windows

### Takeaway
STK1160 and Fushicai (usbtv) dongles have mainline Linux drivers that take 525-line input at 720x480. PAL-M colour and Windows support are device-specific and must be tested; luma-only processing tolerates wrong colour decoding.

### Cited Findings
- `stk1160` has been in mainline Linux since 3.7 - [stk1160-standalone](https://github.com/pbertsch/stk1160-standalone); EasyCAP units with USB ID 05e1:0408 use it - [Ubuntu forums](https://ubuntuforums.org/archive/index.php/t-924504.html)
- stk1160 driver: 525/60 at 720x480, 625/50 at 720x576, UYVY, interlaced; default NTSC-M; no PAL-M-specific branch (norm is passed to the decoder chip) - [stk1160-v4l.c](https://raw.githubusercontent.com/torvalds/linux/master/drivers/media/usb/stk1160/stk1160-v4l.c)
- usbtv driver: 720x480 / 720x576, YUYV, interlaced weave; has a PAL-M colour register setting - [usbtv-video.c](https://raw.githubusercontent.com/torvalds/linux/master/drivers/media/usb/usbtv/usbtv-video.c)
- usbtv accepts `V4L2_STD_525_60 | PAL | PAL_Nc | SECAM` - [usbtv.h](https://raw.githubusercontent.com/torvalds/linux/master/drivers/media/usb/usbtv/usbtv.h); `V4L2_STD_525_60` includes PAL_M - [videodev2.h](https://raw.githubusercontent.com/torvalds/linux/master/include/uapi/linux/videodev2.h)
- Windows: analog standard is set via DirectShow `IAMAnalogVideoDecoder::put_TVFormat`; the enum includes PAL_M - [Microsoft docs](https://learn.microsoft.com/de-de/previous-versions/ms783797(v=vs.85)); a user got colour only after setting the standard on the filter directly - [VideoLAN forum](https://forum.videolan.org/viewtopic.php?p=97417)
- StarTech says its older SVID2USB2 is not supported on Windows 11 and points to SVID2USB232 - [StarTech community](https://community.startech.com/t/svid2usb2-old-version-win11-problams/712); one user needed driver-signature enforcement off for the TWAIN driver - [ElevenForum](https://www.elevenforum.com/t/usb-device-recognition-issues.31582)

### Inferences
- Prefer Linux for direct capture: `v4l2-ctl --set-standard=pal-m` (or ntsc), then read with OpenCV `VideoCapture(..., CAP_V4L2)`.
- On Windows, pick a device whose vendor driver lists PAL-M; OpenCV may not set the standard itself (not verified). Set it in the vendor tool or check it persists.
- Cheap "EasyCAP" clones ship different chipsets under the same name; buy and check the USB ID.
- Composite must be tapped in parallel with the TV (video distribution amp or looped output); a bare Y-split double-terminates and darkens the picture (general video practice, not sourced here).
- Direct capture removes moire, roll bar, screen curvature, perspective and reflections. It does not add resolution beyond the source signal.

### Gaps
- No current source confirming PAL-M colour working on any specific dongle, on either OS.
- No verified current Windows 11 list of cheap composite dongles; UVC-class status of the named devices unknown.
- Which connector/signal the site's system actually outputs is unknown (RF modulated output would need a different device).

## Achievable resolution vs a 154.4 mm target and 4.5 mm hole

### Takeaway
Hole detection is feasible if the target fills most of the picture (hole about 9 resolvable TV lines across, about 13 scan lines tall). Scoring shots near a ring line is not reliable: uncertainty is likely about +/-0.5 mm or worse.

### Cited Findings
- NTSC-class 4.2 MHz luma gives about 80 TVL per MHz, about 333-336 TVL per picture height horizontally; 525-line vertical is about 339 lines with Kell factor 0.7; 720-sample digitisation does not raise the analog limit - [TV Tech video resolution](https://tvtechnology.com/miscellaneous/video-resolution), [Cardinal Peak](https://www.cardinalpeak.com/the-math-behind-analog-video-resolution)
- PAL-M picture has 480 active lines, 4.2 MHz bandwidth - [Wikipedia PAL-M](https://en.wikipedia.org/wiki/PAL-M)
- ISSF 10 m air pistol: 17x17 cm card, 10 ring 11.5 mm, 9 ring 27.5, 8 ring 43.5, 7 ring 59.5, 6 ring 75.5 mm - [Wikipedia](https://en.wikipedia.org/wiki/ISSF_10_meter_air_pistol), [uploaded dimension table](https://www.scribd.com/doc/123969979/air-pistol-target-dimensions) (lower confidence)

### Inferences
- Those ring steps (16 mm in diameter) extrapolate to a ring-1 diameter of 155.5 mm, not 154.4 mm. **Confirm the 154.4 figure against the printed target or ISSF rules**; no source for either outer value was retrieved.
- Assume the 154.4 mm target spans fraction f of picture height. At f = 0.9: picture height = 171.6 mm; 480/171.6 = 2.8 lines/mm; 4.5 mm hole = about 12.6 lines; 336 TVL gives about 2.0 TVL/mm (0.51 mm each), so the hole is about 9 TVL; ring spacing 8 mm = about 22 lines.
- Horizontal sampling at f = 0.9: 4:3 width = 229 mm over about 720 samples = about 3.1 samples/mm (about 14 per hole), but optics of the analog signal limit real detail to the TVL figure.
- At f = 0.45, halve everything: hole about 4-6 elements, marginal once noise and overlap are included. Framing is the biggest lever; ask for the upstream camera to fill the frame.
- Centroid of a clean isolated hole can be sub-pixel (maybe 0.3-0.5 mm after calibration error), but whole ring values depend on whether the hole edge touches a line. Flag any shot with |distance to decision boundary| under about 1 mm as "preliminary / check by gauge".
- A webcam filming the TV adds no information beyond the source; it needs only to oversample it (TV picture >= about 700 px high in a 1080p frame is enough) and adds blur, moire and geometry error.

### Gaps
- Actual upstream camera resolution, framing (f), and whether any VCR/RF stage (much lower bandwidth) is in the chain are unknown.
- End-to-end measured accuracy does not exist in sources; measure with a test card: known holes, compare computed vs gauged values.
