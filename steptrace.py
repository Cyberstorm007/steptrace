# Cyberstorm007 | github.com/Cyberstorm007
"""Compute sampled step response metrics relative to a specified target."""
import argparse
import csv
import json
import math


def measure(points, initial, target, band=0.02, dwell=0):
    if not math.isfinite(dwell) or dwell < 0:
        raise ValueError("dwell must be finite and nonnegative")
    if not all(map(math.isfinite, (initial, target, band))) or not 0 < band < 1:
        raise ValueError("use finite levels and a band fraction between 0 and 1")
    span = target - initial
    if not span or not math.isfinite(span):
        raise ValueError("specify distinct levels with finite span")
    previous = None
    crossings = {}
    peak = -math.inf
    settled = None
    count = 0
    for count, (t, value) in enumerate(points, 1):
        progress = (value - initial) / span
        if not math.isfinite(t) or t < 0 or not math.isfinite(progress):
            raise ValueError("expected finite samples with nonnegative times")
        if previous is not None:
            last_t, last = previous
            if t <= last_t:
                raise ValueError("times must increase strictly")
            for threshold in (0.1, 0.9):
                if last < threshold <= progress and threshold not in crossings:
                    fraction = (threshold - last) / (progress - last)
                    crossings[threshold] = last_t + fraction * (t - last_t)
        elif progress > 0.1:
            raise ValueError("capture the response from at or below 10% progress")
        elif progress == 0.1:
            crossings[0.1] = t
        if progress > peak:
            peak, peak_time = progress, t
        if not 1 - band <= progress <= 1 + band:
            settled = None
        elif settled is None:
            settled = t
        previous = (t, progress)
    if count < 2:
        raise ValueError("need at least two samples")
    rise = crossings[0.9] - crossings[0.1] if 0.9 in crossings else None
    if settled is not None and t - settled < dwell:
        settled = None
    return dict(rise_seconds=rise, peak_seconds=peak_time,
                overshoot_percent=max(0.0, peak - 1) * 100,
                settling_seconds=settled, observed_until_seconds=t,
                final_error=target - value)


def samples(stream):
    rows = csv.reader(stream, strict=True)
    if next(rows, []) != ["seconds", "value"]:
        raise ValueError("expected seconds,value header")
    for time, value in rows:
        yield float(time), float(value)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv")
    parser.add_argument("--initial", type=float, default=0)
    parser.add_argument("--target", type=float, default=1)
    parser.add_argument("--band", type=float, default=0.02)
    parser.add_argument("--dwell", type=float, default=0)
    args = parser.parse_args()
    try:
        with open(args.csv, encoding="utf-8-sig", newline="") as stream:
            result = measure(samples(stream), args.initial, args.target, args.band, args.dwell)
        print(json.dumps(result, indent=2, allow_nan=False))
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
