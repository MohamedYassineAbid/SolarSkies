"""Demo 2: MERGE correction with audit. The meter re-sends one hour with a corrected value."""

from __future__ import annotations

import pyarrow as pa
import pyarrow.compute as pc
from deltalake import CommitProperties, write_deltalake

from solarskies.demos.common import DemoContext, say

MONTH = "2026-04"
REASON = "meter re-sent the hour: corrected PV total"
TICKET = "DEMO-2"


def run(ctx: DemoContext | None = None) -> dict:
    ctx = ctx or DemoContext()
    uri = ctx.fresh("merge_correction")
    april = ctx.silver_month(MONTH)
    write_deltalake(uri, april, storage_options=ctx.opts)

    measured = april.filter(pc.and_(pc.equal(april.column("pv_fill"), "measured"),
                                    pc.greater(april.column("pv_total_w"), 300)))
    target = measured.slice(0, 1).to_pylist()[0]
    old_value = target["pv_total_w"]
    new_value = round(old_value * 0.9, 1)
    correction = pa.Table.from_pylist([{
        "site_id": target["site_id"], "ts_utc": target["ts_utc"], "pv_total_w": new_value,
    }], schema=pa.schema([april.schema.field("site_id"), april.schema.field("ts_utc"),
                          april.schema.field("pv_total_w")]))

    dt = ctx.table(uri)
    metrics = (
        dt.merge(source=correction, predicate="t.site_id = s.site_id AND t.ts_utc = s.ts_utc",
                 source_alias="s", target_alias="t",
                 commit_properties=CommitProperties(custom_metadata={"reason": REASON, "ticket": TICKET}))
        .when_matched_update(updates={"pv_total_w": "s.pv_total_w"})
        .execute()
    )

    def value_at(version: int | None) -> float:
        t = ctx.table(uri, version).to_pyarrow_table()
        return t.filter(pc.equal(t.column("ts_utc"), target["ts_utc"])).column("pv_total_w")[0].as_py()

    last = ctx.table(uri).history(1)[0]
    return {
        "ts_local": str(target["ts_local"]),
        "old_value": old_value,
        "new_value": new_value,
        "rows_updated": metrics.get("num_target_rows_updated"),
        "value_now": value_at(None),
        "value_v0": value_at(0),
        "operation": last.get("operation"),
        "reason": last.get("reason"),
        "ticket": last.get("ticket"),
        "rows": ctx.table(uri).to_pyarrow_table().num_rows,
        "rows_before": april.num_rows,
    }


def main() -> None:
    print("Demo 2: MERGE correction + audit")
    r = run()
    say(f"hour {r['ts_local']}: pv_total_w {r['old_value']} -> {r['new_value']} ({r['rows_updated']} row updated)")
    say(f"history: {r['operation']} | reason='{r['reason']}' | ticket={r['ticket']}")
    say(f"audit by time travel: v0 = {r['value_v0']}, now = {r['value_now']}; rows {r['rows_before']} -> {r['rows']}")


if __name__ == "__main__":
    main()
