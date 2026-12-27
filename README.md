# StepTrace

Measure a control loop's recorded response to a step input. Use a CSV from a simulator or data logger. Python 3.11+ is the only requirement.

## Reproduce a measurement

```sh
python3 steptrace.py example.csv --initial 0 --target 1 --band 0.02
python3 -m unittest -v
```

The [sample](example.csv) reaches 10% at 0.2 s and 90% at 1.8 s. The [report](report.json) gives a rise time of 1.6 s and 12.5% overshoot. It first reaches the target at 2 s but leaves the tolerance band again. The final in-band run starts at 4 s.

## Measurement conventions

- Supply seconds since the step and measured output in strictly increasing order. Include a baseline sample at the step. Do not combine multiple steps in one file.
- Progress is (value − initial) / (target − initial), so a falling step works too. Rise time uses linear interpolation at the first upward crossings of 10% and 90% progress.
- Peak time uses the first sampled maximum progress. Overshoot is the positive excess above 100%. Final error is target minus the last reading in the original units.
- The default band is ±2% of step size. Settling time is the first sample of the last uninterrupted in-band run through the end of the capture. Even a single final sample may qualify. Inspect the observation horizon before interpreting it.
- Missing rise or settling times appear as null. Sparse sampling can miss peaks. The tool does no smoothing and cannot establish future stability.

Import `measure(iterable_of_pairs, initial, target, band=0.02)` from steptrace.py for in-memory use. Invalid CSV or settings exit with status 2.

## Contribute

A useful next feature is a minimum dwell time for settlement. Include a test for short captures. See [contributing](CONTRIBUTING.md). MIT license.


## Require a minimum settling interval

Use `python3 steptrace.py example.csv --dwell 2`. The final in-band run lasts just one second, so settling_seconds becomes null. The default of zero preserves the sampled result. This check uses elapsed time between samples, with no assumption of constant sampling rate.
