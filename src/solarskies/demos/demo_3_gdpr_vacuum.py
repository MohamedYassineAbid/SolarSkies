"""Demo 3: GDPR erasure + VACUUM.

The indoor sensor sits in an occupied office: its readings reveal when someone is present.
An erasure request covers one day. DELETE removes it from the current version, but the old
files still exist (time travel can read them). VACUUM with zero retention removes them for good.
"""

from __future__ import annotations

from datetime import date

import pyarrow.compute as pc
from deltalake import CommitProperties, write_deltalake

from solarskies.demos.common import DemoContext, say

MONTH = "2026-05"
DAY = date(2026, 5, 12)


def _rows_for_day(t) -> int:
    return t.filter(pc.equal(pc.cast(t.column("ts_local"), "date32"), DAY)).num_rows


def run(ctx: DemoContext | None = None) -> dict:
    ctx = ctx or DemoContext()
    uri = ctx.fresh("gdpr_vacuum")
    write_deltalake(uri, ctx.silver_month(MONTH), storage_options=ctx.opts)

    dt = ctx.table(uri)
    before = _rows_for_day(dt.to_pyarrow_table())
    dt.delete(f"CAST(ts_local AS DATE) = '{DAY}'",
              commit_properties=CommitProperties(custom_metadata={"reason": "GDPR erasure request", "ticket": "DEMO-3"}))
    dt = ctx.table(uri)
    after = _rows_for_day(dt.to_pyarrow_table())
    still_in_v0 = _rows_for_day(ctx.table(uri, 0).to_pyarrow_table())

    removed = dt.vacuum(retention_hours=0, enforce_retention_duration=False, dry_run=False)

    v0_error = None
    try:
        ctx.table(uri, 0).to_pyarrow_table()
    except Exception as e:  # noqa: BLE001 - shown in the demo output
        v0_error = type(e).__name__

    return {
        "day": str(DAY), "before": before, "after": after, "still_in_v0": still_in_v0,
        "files_removed": len(removed), "v0_readable_after_vacuum": v0_error is None, "v0_error": v0_error,
        "current_rows_for_day": _rows_for_day(ctx.table(uri).to_pyarrow_table()),
    }


def main() -> None:
    print("Demo 3: GDPR erasure + VACUUM")
    r = run()
    say(f"erase {r['day']}: {r['before']} rows -> {r['after']} in the current version")
    say(f"but version 0 still holds {r['still_in_v0']} rows for that day (time travel)")
    say(f"VACUUM (retention 0 h) removed {r['files_removed']} file(s); version 0 readable: "
        f"{r['v0_readable_after_vacuum']} ({r['v0_error']})")


if __name__ == "__main__":
    main()
