> **Need to check that the local-currency amount on a booking or invoice line still equals the foreign amount times the exchange rate, before you revalue the ledger? Start here.**
> fx-amt reads a foreign amount, a rate and a local amount, and recomputes `foreign x rate` with `Decimal`. It is an arithmetic check, not a rate source.

<div align="center">

# fx-amt

**Does the local amount still equal the foreign amount times the rate?**

[![CI](https://github.com/purkat0301-sys/fx-amt/actions/workflows/ci.yml/badge.svg)](https://github.com/purkat0301-sys/fx-amt/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](pyproject.toml)
[![Dependencies: 0](https://img.shields.io/badge/dependencies-0-brightgreen.svg)](pyproject.toml)

<img src="docs/messy.svg" alt="fx-amt reporting a local amount that does not match the foreign amount times the rate, a missing amount and a non-positive rate" width="900">

<sub>Real output on the fictional file in <a href="examples">examples/</a>. Made with <a href="https://github.com/purkat0301-sys/readme-shots">readme-shots</a>.</sub>

</div>

---

## Why

A line can still show 100.00 in the home currency when 100.00 foreign at 1.10 should be 110.00. fx-amt is a local check on that CSV.

## Quick start

```bash
pip install git+https://github.com/purkat0301-sys/fx-amt

fx-amt lines.csv
fx-amt lines.csv --tolerance 0.01
fx-amt lines.csv --invert
```

Default columns (with aliases): `foreign` / `amount` / `fc_amount`, `rate` / `fx_rate` / `exchange_rate`, `local` / `home` / `lc_amount`, optional `sku` / `id`. By default `local = foreign x rate`. `--invert` uses `local = foreign / rate` when the quote is the other way around.

## What it checks

| Code | Meaning |
|---|---|
| `fx-mismatch` | The recomputed local amount differs from the written one by more than `--tolerance` (default 0.01) |
| `missing-foreign`, `missing-rate`, `missing-local`, `bad-number` | A required cell is empty or not a number |
| `bad-rate` | The rate is zero or negative |

Exit codes: `0` clean, `1` errors (or warnings with `--strict`), `2` usage or read error.

## Use it in CI

```yaml
- run: pip install git+https://github.com/purkat0301-sys/fx-amt
- run: fx-amt lines.csv
```

## Limitations

- Thousands separators are stripped; a decimal comma is not treated as a decimal in 0.1.0.
- This tool does not look up a rate, and it does not check a rate table for consistency; see [fx-table-audit](https://github.com/purkat0301-sys/fx-table-audit).
- Currency-minor-unit rounding is not applied; see [ccy-decimals](https://github.com/purkat0301-sys/ccy-decimals).
- Tested on made-up files, not on a live treasury extract.

## Compared with other options

[fx-table-audit](https://github.com/purkat0301-sys/fx-table-audit) checks that a rate *table* is consistent with itself. fx-amt checks that a *transaction line* applied a rate correctly. A GitHub search on 2026-12-01 found no dedicated zero-dependency Python CLI for that line check. Related: [amt-csv](https://github.com/purkat0301-sys/amt-csv), [ccy-decimals](https://github.com/purkat0301-sys/ccy-decimals).

## Develop

```bash
python -m pip install -r requirements-dev.txt -e .
python -m pytest
```

Dependencies are pinned in `requirements-dev.txt`, and the workflow actions are pinned to commit SHAs. Plan: [ROADMAP.md](ROADMAP.md). Changes: [CHANGELOG.md](CHANGELOG.md). How it was checked: [docs/EVAL.md](docs/EVAL.md).

## License

MIT, see [LICENSE](LICENSE).
