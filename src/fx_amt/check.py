"""Check that a local-currency amount equals the foreign amount times the rate."""
from __future__ import annotations

import csv
import io
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
from pathlib import Path

ALIASES = {
    "sku": ("sku", "item", "item_code", "id", "ref", "line"),
    "foreign": ("foreign", "amount", "fc_amount", "amount_fc", "source_amount", "ccy_amount"),
    "rate": ("rate", "fx_rate", "exchange_rate", "fx"),
    "local": ("local", "home", "lc_amount", "amount_lc", "base_amount", "booked"),
}


@dataclass(frozen=True)
class Finding:
    level: str
    code: str
    key: str
    message: str

    def line(self) -> str:
        who = self.key or "list"
        return f"{who}: {self.level}: {self.code}: {self.message}"


def _open(path: Path) -> io.StringIO:
    data = path.read_bytes()
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return io.StringIO(data.decode("utf-16"))
    return io.StringIO(data.decode("utf-8-sig"))


def _col(headers: list[str], aliases: tuple[str, ...], explicit: str | None = None) -> str | None:
    lower = {h.lower().strip().replace(" ", "_"): h for h in headers}
    if explicit:
        if explicit in headers:
            return explicit
        return lower.get(explicit.lower().replace(" ", "_"))
    for a in aliases:
        if a in lower:
            return lower[a]
    return None


def _dec(s: str | None) -> Decimal | None:
    if s is None:
        return None
    t = str(s).strip().replace(" ", "").replace(",", "")
    if t == "":
        return None
    try:
        return Decimal(t)
    except InvalidOperation:
        raise ValueError(f"not a number: {s!r}") from None


def audit(
    path: Path,
    *,
    foreign_col: str | None = None,
    rate_col: str | None = None,
    local_col: str | None = None,
    invert: bool = False,
    tolerance: Decimal = Decimal("0.01"),
) -> tuple[list[Finding], dict]:
    if tolerance < 0:
        raise ValueError("tolerance must be zero or positive")
    with _open(path) as fh:
        reader = csv.DictReader(fh)
        if not reader.fieldnames:
            raise ValueError(f"{path}: no header row")
        headers = list(reader.fieldnames)
        c_fc = _col(headers, ALIASES["foreign"], foreign_col)
        c_rate = _col(headers, ALIASES["rate"], rate_col)
        c_lc = _col(headers, ALIASES["local"], local_col)
        c_sku = _col(headers, ALIASES["sku"])
        if c_fc is None or c_rate is None or c_lc is None:
            raise ValueError(f"{path}: need foreign amount, rate and local amount columns")
        findings: list[Finding] = []
        rows = 0
        for i, rec in enumerate(reader, start=1):
            rows += 1
            sku = ((rec.get(c_sku) or "").strip() if c_sku else "") or f"row {i}"
            try:
                foreign = _dec(rec.get(c_fc))
                rate = _dec(rec.get(c_rate))
                local = _dec(rec.get(c_lc))
            except ValueError as e:
                findings.append(Finding("error", "bad-number", sku, f"{path.name} row {i}: {e}"))
                continue
            if foreign is None:
                findings.append(Finding("error", "missing-foreign", sku, f"{path.name} row {i}: foreign amount is empty"))
            if rate is None:
                findings.append(Finding("error", "missing-rate", sku, f"{path.name} row {i}: rate is empty"))
            elif rate <= 0:
                findings.append(Finding("error", "bad-rate", sku, f"{path.name} row {i}: rate must be positive"))
                rate = None
            if local is None:
                findings.append(Finding("error", "missing-local", sku, f"{path.name} row {i}: local amount is empty"))
                continue
            if foreign is None or rate is None:
                continue
            expected = (foreign / rate) if invert else (foreign * rate)
            if abs(expected - local) > tolerance:
                op = "/" if invert else "x"
                findings.append(
                    Finding(
                        "error",
                        "fx-mismatch",
                        sku,
                        f"{path.name} row {i}: {foreign} {op} {rate} = {expected}, local amount is {local}",
                    )
                )
        summary = {
            "rows": rows,
            "errors": sum(1 for f in findings if f.level == "error"),
            "warnings": sum(1 for f in findings if f.level == "warning"),
        }
        return findings, summary
