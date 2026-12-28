# Throwaway test script

Answers one question before any app is built: can frame differencing score one shot at a time from a webcam on the TV? Delete or replace it once answered. It does not choose the app's language.

```bash
pip install -r requirements.txt
python test_score.py                      # synthetic self-check
python score.py recording.mp4 --manual 10,9,8,9
```

On the first picture (clean target), click the top, right, bottom and left edge of the black circle. The points are printed; pass them back with `--points` to repeat a run. Results go to `out/`: `shots.csv` and one rectified picture per shot, with the expected rings drawn in green. **If the green rings do not sit on the printed ones, the scores are not to be trusted.**

A source can also be a folder of pictures, one per state: clean, after shot 1, after shot 2, ...

Not handled: CRT tube curvature, a camera that is moved by more than a small shake, and a pellet passing cleanly through an existing hole (nothing to see). Confidence values are uncalibrated, and the thresholds at the top of `score.py` are untuned on real recordings.
