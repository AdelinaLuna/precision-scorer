# Design for a webcam pointed at the TV first

Accepted, 2026-12-28.

The app is designed around the worst likely input: a USB webcam pointed at the TV that shows the target. It is what can be set up at the range with the least change. A webcam pointed at the card itself is a welcome better case, still photos (of the card preferably, or of the TV) are also accepted, and direct video capture stays optional.

## Considered options

- **Direct capture of the TV's video signal** (recommended by the [research report](../research/live-target-scoring/report.md)): removes angle, screen curve and moire, but needs extra hardware, access to the cable, and is untested at the site.
- **Camera on the card**: best picture, but may not be possible at the range.

## Consequences

Angle, screen curve, scan lines and rolling bands must be handled in software, and more shots may need the operator's check. If recorded test shots show the webcam picture is not good enough, revisit this decision.
