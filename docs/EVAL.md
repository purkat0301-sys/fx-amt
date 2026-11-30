# How fx-amt was checked

The arithmetic is ordinary multiplication (or division with `--invert`), recomputed with `Decimal`.

- 100.00 x 1.10 is 110.00, and 50.00 x 1.10 is 55.00. `examples/lines-clean.csv` uses those figures. CI requires a clean report.
- `examples/lines.csv` writes 100.00 where 110.00 is required, leaves a local amount empty, has a rate of 0, and leaves a foreign amount empty. The unit tests require those four codes, and CI diffs the full output.
- `--invert` on the clean file is expected to report mismatches, which a unit test requires.

This is not a test against a live rate feed.
