"""Append successful stock-analysis results to the legacy daily CSV."""

import csv
import io
import os
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Iterable, TYPE_CHECKING

if TYPE_CHECKING:
    from src.analyzer import AnalysisResult


FIELDS = ("Date", "Stock_Name", "Stock_Code", "Price", "Score", "Action", "Trend")
BEIJING = timezone(timedelta(hours=8))


def append_daily_stock_records(
    path: Path, results: Iterable["AnalysisResult"], *, recorded_at: datetime,
) -> int:
    """Keep the first successful signal per Beijing date and stock code."""
    if recorded_at.utcoffset() is None:
        raise ValueError("recorded_at must be timezone-aware")
    record_date = recorded_at.astimezone(BEIJING).date().isoformat()

    try:
        existing = path.read_bytes()
    except FileNotFoundError:
        existing = b""

    seen = set()
    if existing:
        reader = csv.reader(io.StringIO(existing.decode("utf-8-sig"), newline=""), strict=True)
        if tuple(next(reader, ())) != FIELDS:
            raise ValueError(f"Unexpected daily CSV header in {path}")
        for row in reader:
            if not row:
                continue
            if len(row) != len(FIELDS):
                raise ValueError(f"Malformed daily CSV record at line {reader.line_num} in {path}")
            seen.add((row[0], row[2].strip().casefold()))

    pending = io.StringIO(newline="")
    writer = csv.writer(pending)
    if not existing:
        writer.writerow(FIELDS)

    added = 0
    for result in results:
        if not result.success:
            continue
        code = result.code.strip()
        if not code:
            continue
        key = (record_date, code.casefold())
        if key in seen:
            continue
        writer.writerow((
            record_date, result.name, code, result.current_price,
            result.sentiment_score, result.operation_advice, result.trend_prediction,
        ))
        seen.add(key)
        added += 1

    if not added:
        return 0

    encoding = "utf-8" if existing else "utf-8-sig"
    separator = b"\n" if existing and not existing.endswith((b"\n", b"\r")) else b""
    target = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    temp_path = Path(target.name)
    try:
        with target:
            target.write(existing)
            target.write(separator)
            target.write(pending.getvalue().encode(encoding))
        os.replace(temp_path, path)
    finally:
        temp_path.unlink(missing_ok=True)
    return added
