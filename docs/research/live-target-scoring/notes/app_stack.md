# Application stacks for an offline camera-scoring laptop app (Windows + Linux)

## Python vs Rust vs browser vs mobile: camera reliability, packaging, licences, volunteer maintainability

### Takeaway
Python + OpenCV + PySide6 is the lowest-risk option (inference): mature capture, per-OS backend switch, LGPL UI. A localhost web app is workable but adds browser storage and offline-bundling issues; Rust has younger camera and GUI crates; mobile is out of scope for reliable external-camera input (iPhone has no UVC support).

### Cited Findings

Python UI licences
- PyQt6 is dual-licensed GPL v3 or Riverbank commercial; unlike Qt it is not offered under LGPL; GPL wheels bundle the LGPL build of Qt — [Riverbank](https://riverbankcomputing.com/software/pyqt/intro)
- PySide6 is LGPLv3 (vs PyQt6 GPLv3); LGPL generally does not force releasing your own source — [PythonGUIs (third party)](https://www.pythonguis.com/faq/licensing-differences-between-pyqt6-and-pyside6/)
- Some Qt modules (e.g. Qt Charts, Data Visualization) are GPL-licensed, not LGPL — [PythonGUIs forum (third party)](https://forum.pythonguis.com/t/pyqt6-licensing/1384)
- LGPL obligations are described by Qt — [Qt](https://www.qt.io/licensing/open-source-lgpl-obligations)

OpenCV (Python)
- Packaging scripts MIT, OpenCV Apache 2; all wheels ship FFmpeg under LGPLv2.1; non-headless Linux wheels ship Qt 5 under LGPLv3 — [opencv-python](https://github.com/opencv/opencv-python)
- Four variants share the `cv2` namespace, install only one; headless is recommended if the GUI comes from another toolkit such as PyQt — [opencv-python](https://github.com/opencv/opencv-python)
- Windows MSMF: reports of read errors fixed by switching to `CAP_DSHOW` — [OpenCV forum](https://forum.opencv.org/t/opencv-webcam-error/12248); slow MSMF first-frame acquisition — [OpenCV forum](https://forum.opencv.org/t/the-msmf-backend-is-slow-to-acquire-the-initial-frame/24121)
- DirectShow has trade-offs too: one user ran six cameras on MSMF but hit USB bandwidth limits on DSHOW unless FOURCC was set — [OpenCV forum](https://forum.opencv.org/t/error-when-opening-two-cameras-in-fullhd-using-msmf-backend/11098)
- Third-party camera guide: prefer DSHOW on Windows, fall back to MSMF/ANY; set the backend explicitly; common failure is another app holding the camera — [DeepLabCut docs](https://deeplabcut.github.io/DeepLabCut/docs/dlc-live/dlc-live-gui/user_guide/cameras_backends/opencv_backend.html)

Python packaging
- PyInstaller does not cross-compile; build on each OS (VMs OK) — [PyInstaller](https://pyinstaller.org/en/stable/usage.html)
- On Linux, glibc is not bundled: build on the oldest distro you intend to support — [PyInstaller](https://pyinstaller.org/en/stable/usage.html)
- `pyside6-deploy` is Qt's deployment tool, a wrapper around Nuitka; outputs `.exe` on Windows, `.bin` on Linux — [Qt for Python](https://doc.qt.io/qtforpython-6/deployment/deployment-pyside6-deploy.html)

Rust
- egui/eframe: MIT OR Apache-2.0; supports Web, Linux, Mac, Windows, Android; README says interfaces are unstable and "New releases will have breaking changes"; Linux needs extra system dev packages for the demo build — [egui](https://github.com/emilk/egui)
- nokhwa (camera capture): Apache-2.0/MIT; native V4L2 (Linux) and MSMF (Windows) backends marked working; OpenCV backend marked possibly buggy; 58 open issues, 11 open PRs at fetch time — [nokhwa](https://github.com/l1npengtul/nokhwa)
- nokhwa latest seen on docs.rs is 0.10.11 — [docs.rs](https://docs.rs/crate/nokhwa); historical compile failure on Windows/Linux HEAD (2023, resolution not checked) — [issues](https://github.com/l1npengtul/nokhwa/issues)
- `egui-cameras` offers egui integration over a `cameras` library (young, 0.x; 0.1.0 failed to build on docs.rs) — [docs.rs](https://docs.rs/crate/egui-cameras/latest)
- The `opencv` Rust crate requires a separately installed OpenCV located via env vars (e.g. `OPENCV_LINK_PATHS`); Windows install via Chocolatey/vcpkg — [opencv crate README](https://docs.rs/crate/opencv/0.99.1/source/README.md)

Browser / local web app
- `getUserMedia` requires a secure context; HTTPS, `file:///` and localhost qualify per MDN; user permission always required — [MDN](https://developer.mozilla.org/en-US/docs/Web/API/MediaDevices/getUserMedia)
- `file://` camera access has been inconsistent across browsers (WebKit bug) — [WebKit 173457](https://bugs.webkit.org/show_bug.cgi?id=173457); Firefox keeps camera on `http://localhost` — [Mozilla](https://blog.mozilla.org/webrtc/camera-microphone-require-https-in-firefox-68/)
- ONNX Runtime Web: serve only needed WASM binaries, point `ort.env.wasm.wasmPaths` at them; WebGPU is a separate import (`onnxruntime-web/webgpu`) marked experimental — [ORT deploy docs](https://onnxruntime.ai/docs/tutorials/web/deploy.html)
- One report of failure when self-hosting ORT runtime `.mjs` files via `wasmPaths` — [AWS Builder article (third party)](https://builder.aws.com/content/3Im8yuwQ2lAbiH0j9TwzCSB1Qu0/in-browser-object-detection-with-rf-detr-on-aws-amplify)
- OpenCV.js + ONNX Runtime Web combination demonstrated — [PyImageSearch](https://pyimagesearch.com/2025/07/28/run-yolo-model-in-the-browser-with-onnx-webassembly-and-next-js/)
- Browser storage is "best-effort" by default and may be evicted (e.g. low disk); `persist()` can be requested and may be refused — [MDN](https://developer.mozilla.org/docs/Web/API/Storage_API/Storage_quotas_and_eviction_criteria)
- OPFS is not user-visible; writing to user files needs `showSaveFilePicker()`/`showDirectoryPicker()` with user selection — [MDN File System API](https://developer.mozilla.org/en-US/docs/Web/API/File_System_API)

Mobile
- Android supports USB webcams via Camera2 (External level, API 28+), needs USB host and kernel UVC; aimed at lightweight use — [AOSP](https://source.android.com/docs/core/camera/external-usb-cameras)
- iPadOS 17+ exposes UVC cameras as `AVCaptureDevice` on USB-C iPads — [Apple WWDC23](https://developer.apple.com/videos/play/wwdc2023/10106)
- iPhone does not support external cameras (Apple DTS reply) — [Apple forums](https://developer.apple.com/forums/thread/775883)

### Inferences
- Comparison (author judgement, not sourced):

| Option | Camera reliability | Packaging | Licence load | Volunteer upkeep | Main risk |
|---|---|---|---|---|---|
| Python + PySide6 + OpenCV | Good; try DSHOW/MSMF, V4L2 | Per-OS builds, large bundle | LGPL Qt/FFmpeg notices | Best: widely known, CV in same language | Freezing/bundle quirks |
| Python + PyQt6 | Same | Same | App must be GPLv3 or paid | Good | Licence; no gain over PySide6 |
| Rust + egui + nokhwa | Unproven | Single small binary, easiest install | Permissive | Smallest contributor pool; breaking GUI releases | Camera crate maturity; CV ecosystem thinner or needs system OpenCV |
| Local web app (localhost) | Good via browser; browser owns device/format choice | No installer if a tiny local server, but needs a launcher | Permissive (ORT MIT, OpenCV Apache) | Good for JS devs | Data eviction, file-save prompts, browser drift |
| Python backend + browser UI | As Python | As Python plus web assets | No Qt | Two languages | Added IPC complexity, no clear gain |
| Mobile | Android variable by device; iPhone none | App stores/sideload | — | Separate codebase | Out of scope |

- With PySide6, use `opencv-python-headless` to avoid the second bundled Qt (non-headless Linux wheels carry Qt 5); this follows from the opencv-python guidance.
- Build with CI matrix (Windows + oldest supported Linux) since no cross-compile.
- PyInstaller one-folder is the simplest volunteer path; `pyside6-deploy`/Nuitka is the alternative with longer builds.
- A composite-video feed (TV/CRT) captured by a USB dongle would appear as a UVC camera if the dongle is UVC-class, so the same capture code covers webcam and capture device; test the actual dongle on both OSes early. Non-UVC dongles may lack Linux drivers.
- Capture backend should be a user-selectable setting, with device index and resolution, saved in config.

### Gaps
- PySide6 official licence page was not retrievable in full (only navigation returned); LGPL detail rests on third-party and Qt general pages.
- No official OpenCV doc on MSMF/DSHOW reliability; evidence is forum anecdotes, mostly 2021-2023.
- No current maintainer status statement or release date for nokhwa.
- Qt Multimedia camera API, Tauri, Electron, BeeWare were not researched.
- Windows code signing / SmartScreen behaviour for unsigned installers and AppImage/Flatpak camera permissions not researched.
- No measured bundle sizes or comparative capture reliability data found.

## Video pipeline frameworks (GStreamer etc.): needed?

### Takeaway
Not needed for one camera at low frame rate (inference); plain `VideoCapture` suffices. GStreamer on Windows with Python generally means building OpenCV yourself.

### Cited Findings
- Stock opencv-python wheels do not bundle GStreamer; needs a build with `WITH_GSTREAMER=ON`; check `cv2.getBuildInformation()` — [OpenCV forum](https://forum.opencv.org/t/gstreamer-backend/6190)
- Users report having to build OpenCV themselves for GStreamer on Windows — [Blue Robotics forum](https://discuss.bluerobotics.com/t/cant-run-gstreamer-commands-with-opencv-windows/13142)
- GStreamer is LGPL; codec patents and proprietary/GPL plugin combinations complicate app licensing; distributor must decide on plugin policy — [GStreamer licensing FAQ](https://gstreamer.freedesktop.org/documentation/frequently-asked-questions/licensing.html)
- Patent-encumbered plugins are placed in gst-plugins-ugly — [GStreamer licensing FAQ](https://gstreamer.freedesktop.org/documentation/frequently-asked-questions/licensing.html)

### Inferences
- Pipeline frameworks pay off for multiple streams, network sources, hardware codecs, or complex branching; none are in scope.
- Sufficient design: capture thread reading `VideoCapture` into a latest-frame-only slot (drop stale frames), processing on demand or at a few fps, UI thread drawing frame + overlay. Handle read failure/unplug with reopen.
- Same applies to FFmpeg bindings directly: not needed beyond what OpenCV ships.

### Gaps
- GStreamer licensing with bundled Windows installers beyond the FAQ not researched.

## Persistence and replay design

### Takeaway
Store each series as a folder of lossless still frames plus one SQLite database (or per-series JSON) holding detections, scores and append-only corrections; make the frame source an interface so recorded frames/video replace the camera in tests.

### Cited Findings
- SQLite's authors recommend it as an application file format: single file, atomic transactions, no custom read/write code — [SQLite](https://sqlite.org/appfileformat.html) (advocacy by the project itself)
- SQLite transactions are all-or-nothing even across OS crash or power failure; a transient journal file may appear beside the database during writes — [SQLite atomic commit](https://www.sqlite.org/atomiccommit.html)
- opencv-python wheels include FFmpeg (LGPLv2.1), which provides video file decode support in the wheel — [opencv-python](https://github.com/opencv/opencv-python)

### Inferences
- Layout: `data/scores.db` + `data/series/<id>/shot-NN.png` (PNG, lossless, so re-scoring sees identical pixels; low frame rate makes size trivial).
- Tables: `series(id, started_at, app_version, algorithm_version, camera_settings, calibration_json)`; `frame(id, series_id, captured_at, path, sha256)`; `detection(id, frame_id, x, y, score, confidence)`; `correction(id, detection_id NULL, action add|move|rescore|delete, old, new, comment TEXT NOT NULL CHECK(length(trim(comment))>0), operator, created_at)`.
- Corrections are append-only; effective score = detection overlaid with latest correction. Never overwrite the machine result. This preserves audit trail, supports "preliminary" marking, and yields labelled data for later algorithm evaluation.
- Mandatory comment enforced in both UI and DB constraint.
- Replay: `FrameSource` with two implementations (live camera; folder of PNGs or a video file). Prefer saved PNG sequences as regression fixtures: deterministic, unlike decoder-dependent lossy video. Keep a few raw videos for end-to-end tests of shot-change detection. Golden test: run detector on a recorded series, compare to corrected scores.
- Export CSV for the operator's manual cross-check.
- In a browser app, the equivalent would be IndexedDB/OPFS plus explicit export, exposed to eviction unless persistence is granted; this is the strongest argument for a native/desktop process here.

### Gaps
- OpenCV `VideoCapture`/`VideoWriter` official docs returned HTTP 403, so file-input API details and lossless codec (e.g. FFV1) availability per OS are unverified.
- SQLite WAL mode and network/removable-drive caveats not researched.
