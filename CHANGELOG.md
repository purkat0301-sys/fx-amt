# Changelog

## 0.1.0 - 2026-12-01

- Check that a local-currency amount equals the foreign amount times the exchange rate, within `--tolerance` (default 0.01).
- `--invert` uses foreign / rate when the quote is the other way around. `--format json`.
- Zero runtime dependencies. Tests and example outputs are checked on Python 3.10-3.13.
