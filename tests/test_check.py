from decimal import Decimal
from pathlib import Path
from fx_amt.check import audit

EX = Path(__file__).resolve().parents[1] / "examples"


def test_clean():
    findings, summary = audit(EX / "lines-clean.csv")
    assert findings == []
    assert summary["rows"] == 2


def test_messy():
    findings, _ = audit(EX / "lines.csv")
    codes = {f.code for f in findings}
    assert "fx-mismatch" in codes
    assert "missing-local" in codes
    assert "bad-rate" in codes
    assert "missing-foreign" in codes
    mismatch = [f for f in findings if f.code == "fx-mismatch"][0]
    assert mismatch.key == "WIDGET-A"
    assert "110.00" in mismatch.message


def test_invert():
    # 110 local / 1.10 = 100 foreign already booked as 100
    findings, _ = audit(EX / "lines-clean.csv", invert=True, tolerance=Decimal("0.01"))
    # clean file is foreign * rate = local, so invert should mismatch
    assert any(f.code == "fx-mismatch" for f in findings)
