#!/usr/bin/env python3
"""Validate Fed Chair Jackson Hole keynote speeches as a recurring event category.

The event definition is deliberately narrow: only the sitting Federal Reserve Chair's
main speech at the Kansas City Fed's annual Jackson Hole symposium. Event windows
start at each speech's exact official release minute, including the 09:10 release in
2020 and the 10:05 release in 2023.
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd


NEW_YORK = ZoneInfo("America/New_York")
BEIJING = ZoneInfo("Asia/Shanghai")
CACHE_VERSION = 1


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Validate Jackson Hole Fed Chair keynotes with exact 30-minute windows."
    )
    parser.add_argument(
        "--events",
        type=Path,
        default=Path("research/data/jackson_hole_chair_speeches.json"),
    )
    parser.add_argument("--source-csv", type=Path, required=True)
    parser.add_argument(
        "--bar-cache",
        type=Path,
        default=Path("research/.cache/qgc_30m_jackson_hole.pkl"),
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("research/results/jackson-hole-chair-category.json"),
    )
    parser.add_argument(
        "--event-output",
        type=Path,
        default=Path("research/results/jackson-hole-chair-observations.csv"),
    )
    parser.add_argument("--controls-per-side", type=int, default=12)
    parser.add_argument("--min-minute-bars", type=int, default=25)
    parser.add_argument("--bootstrap-draws", type=int, default=20_000)
    return parser.parse_args()


def load_event_data(path: Path) -> tuple[dict, pd.DataFrame]:
    data = json.loads(path.read_text(encoding="utf-8"))
    rows = []
    for event in data["events"]:
        local = datetime.fromisoformat(event["release_datetime_ny"]).replace(
            tzinfo=NEW_YORK
        )
        rows.append(
            {
                **event,
                "event_time_ny": pd.Timestamp(local),
                "event_time_beijing": pd.Timestamp(local.astimezone(BEIJING)),
                "offset_minute": local.minute % 30,
            }
        )
    return data, pd.DataFrame(rows)


def aggregate_chunk(chunk: pd.DataFrame, offset: int) -> pd.DataFrame:
    return (
        chunk.set_index("ts_start")
        .resample(
            "30min",
            origin="start_day",
            offset=pd.Timedelta(minutes=offset),
            label="left",
            closed="left",
        )
        .agg(
            open=("Open", "first"),
            high=("High", "max"),
            low=("Low", "min"),
            close=("Close", "last"),
            volume=("Volume", "sum"),
            minute_count=("Close", "count"),
        )
        .dropna(subset=["close"])
        .reset_index()
        .assign(offset_minute=offset)
    )


def load_offset_bars(
    source_csv: Path, cache_path: Path, offsets: list[int]
) -> pd.DataFrame:
    source_stat = source_csv.stat()
    fingerprint = {
        "cache_version": CACHE_VERSION,
        "source_size": source_stat.st_size,
        "source_mtime_ns": source_stat.st_mtime_ns,
        "offsets": tuple(sorted(offsets)),
    }
    if cache_path.exists():
        cached = pd.read_pickle(cache_path)
        if all(cached.attrs.get(key) == value for key, value in fingerprint.items()):
            return cached

    partial: list[pd.DataFrame] = []
    usecols = ["DateTime", "Open", "High", "Low", "Close", "Volume"]
    for chunk_number, chunk in enumerate(
        pd.read_csv(source_csv, usecols=usecols, chunksize=750_000, low_memory=False)
    ):
        chunk["ts_start"] = (
            pd.to_datetime(chunk.pop("DateTime"), errors="coerce")
            - pd.Timedelta(minutes=1)
        )
        chunk = chunk.dropna(subset=["ts_start", "Close"])
        chunk = chunk.loc[chunk["ts_start"] >= pd.Timestamp("2015-01-01")]
        if chunk.empty:
            continue
        for column in ["Open", "High", "Low", "Close", "Volume"]:
            chunk[column] = pd.to_numeric(chunk[column], errors="coerce")
        for offset in offsets:
            aggregated = aggregate_chunk(chunk, offset)
            aggregated["chunk_number"] = chunk_number
            partial.append(aggregated)

    combined = pd.concat(partial, ignore_index=True)
    combined = combined.sort_values(
        ["offset_minute", "ts_start", "chunk_number"], kind="stable"
    )
    bars = (
        combined.groupby(["offset_minute", "ts_start"], as_index=False, sort=True)
        .agg(
            open=("open", "first"),
            high=("high", "max"),
            low=("low", "min"),
            close=("close", "last"),
            volume=("volume", "sum"),
            minute_count=("minute_count", "sum"),
        )
        .dropna(subset=["close"])
    )
    localized = bars["ts_start"].dt.tz_localize(
        NEW_YORK, ambiguous="NaT", nonexistent="shift_forward"
    )
    bars["bar_start_ny"] = localized
    bars = bars.dropna(subset=["bar_start_ny"])
    bars["bar_start_beijing"] = bars["bar_start_ny"].dt.tz_convert(BEIJING)
    bars["bar_end_ny"] = bars["bar_start_ny"] + pd.Timedelta(minutes=30)
    bars = bars.sort_values(["offset_minute", "bar_start_ny"]).reset_index(drop=True)
    bars.attrs.update(fingerprint)
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    bars.to_pickle(cache_path)
    return bars


def window_metric(
    offset_bars: pd.DataFrame, row_index: int, min_minute_bars: int
) -> dict[str, float] | None:
    if row_index <= 0:
        return None
    row = offset_bars.iloc[row_index]
    previous = offset_bars.iloc[row_index - 1]
    if int(row["minute_count"]) < min_minute_bars:
        return None
    if row["bar_start_ny"] - previous["bar_end_ny"] > pd.Timedelta(minutes=30):
        return None
    pre_close = float(previous["close"])
    if not math.isfinite(pre_close) or pre_close <= 0:
        return None
    range_pct = (float(row["high"]) - float(row["low"])) / pre_close * 100.0
    abs_return_pct = abs(float(row["close"]) / pre_close - 1.0) * 100.0
    return {
        "range_pct": range_pct,
        "abs_return_pct": abs_return_pct,
        "signed_return_pct": (float(row["close"]) / pre_close - 1.0) * 100.0,
        "minute_count": int(row["minute_count"]),
    }


def exact_sign_test(successes: int, trials: int) -> float:
    return min(
        1.0,
        sum(math.comb(trials, k) for k in range(successes, trials + 1))
        / (2**trials),
    )


def exact_sign_flip_p(log_effects: np.ndarray) -> float:
    observed = float(log_effects.mean())
    exceedances = 0
    total = 2 ** len(log_effects)
    for signs in itertools.product((-1.0, 1.0), repeat=len(log_effects)):
        null_mean = float(np.mean(np.asarray(signs) * log_effects))
        exceedances += int(null_mean >= observed - 1e-15)
    return exceedances / total


def bootstrap_median_ci(
    values: np.ndarray, draws: int, seed: int
) -> tuple[float, float]:
    rng = np.random.default_rng(seed)
    medians = np.empty(draws)
    for start in range(0, draws, 500):
        size = min(500, draws - start)
        samples = rng.choice(values, size=(size, len(values)), replace=True)
        medians[start : start + size] = np.median(samples, axis=1)
    return tuple(float(value) for value in np.quantile(medians, [0.025, 0.975]))


def summarize(frame: pd.DataFrame, draws: int, seed: int) -> dict:
    ratios = (
        frame["event_range_pct"].to_numpy(float)
        / frame["control_median_range_pct"].to_numpy(float)
    )
    log_effects = np.log(ratios)
    successes = int(np.count_nonzero(ratios > 1.0))
    ci = bootstrap_median_ci(ratios, draws, seed)
    median_multiple = float(np.median(ratios))
    return {
        "valid_events": int(len(frame)),
        "median_event_range_pct": float(frame["event_range_pct"].median()),
        "median_control_range_pct": float(frame["control_median_range_pct"].median()),
        "median_multiple": median_multiple,
        "median_multiple_ci95": list(ci),
        "events_above_control_median": successes,
        "events_above_control_median_pct": successes / len(frame) * 100.0,
        "exact_sign_test_p_one_sided": exact_sign_test(successes, len(frame)),
        "exact_sign_flip_p_one_sided": exact_sign_flip_p(log_effects),
        "passes_effect_and_significance_gate": (
            median_multiple >= 2.0
            and ci[0] > 1.0
            and exact_sign_flip_p(log_effects) < 0.05
        ),
    }


def main() -> int:
    args = parse_args()
    event_data, events = load_event_data(args.events)
    offsets = sorted(events["offset_minute"].unique().tolist())
    bars = load_offset_bars(args.source_csv, args.bar_cache, offsets)
    all_event_stamps = set(events["event_time_ny"])
    observations: list[dict] = []

    for _, event in events.iterrows():
        offset_bars = bars.loc[
            bars["offset_minute"] == event["offset_minute"]
        ].reset_index(drop=True)
        lookup = {stamp: index for index, stamp in enumerate(offset_bars["bar_start_ny"])}
        event_index = lookup.get(event["event_time_ny"])
        metric = (
            window_metric(offset_bars, event_index, args.min_minute_bars)
            if event_index is not None
            else None
        )
        if metric is None:
            observations.append(
                {
                    "release_datetime_ny": event["release_datetime_ny"],
                    "event_time_beijing": event["event_time_beijing"].isoformat(),
                    "speaker": event["speaker"],
                    "title": event["title"],
                    "status": "missing",
                }
            )
            continue

        same_slot = offset_bars.loc[
            (offset_bars["bar_start_ny"].dt.weekday == event["event_time_ny"].weekday())
            & (offset_bars["bar_start_ny"].dt.hour == event["event_time_ny"].hour)
            & (offset_bars["bar_start_ny"].dt.minute == event["event_time_ny"].minute)
            & (~offset_bars["bar_start_ny"].isin(all_event_stamps))
            & (offset_bars["minute_count"] >= args.min_minute_bars)
        ].copy()
        same_slot["distance"] = (
            same_slot["bar_start_ny"] - event["event_time_ny"]
        ).abs()
        before = same_slot.loc[
            same_slot["bar_start_ny"] < event["event_time_ny"]
        ].nsmallest(args.controls_per_side, "distance")
        after = same_slot.loc[
            same_slot["bar_start_ny"] > event["event_time_ny"]
        ].nsmallest(args.controls_per_side, "distance")
        controls = pd.concat([before, after])
        target = args.controls_per_side * 2
        if len(controls) < target:
            remaining = same_slot.loc[~same_slot.index.isin(controls.index)]
            controls = pd.concat(
                [controls, remaining.nsmallest(target - len(controls), "distance")]
            )
        control_metrics = []
        for control_index in controls.index:
            control_metric = window_metric(
                offset_bars, int(control_index), args.min_minute_bars
            )
            if control_metric is not None:
                control_metrics.append(control_metric)
        if len(control_metrics) < target:
            raise RuntimeError(
                f"Insufficient controls for {event['release_datetime_ny']}: "
                f"{len(control_metrics)}/{target}"
            )
        control_frame = pd.DataFrame(control_metrics)
        observations.append(
            {
                "release_datetime_ny": event["release_datetime_ny"],
                "event_time_beijing": event["event_time_beijing"].isoformat(),
                "speaker": event["speaker"],
                "title": event["title"],
                "status": "valid",
                "event_range_pct": metric["range_pct"],
                "event_abs_return_pct": metric["abs_return_pct"],
                "event_signed_return_pct": metric["signed_return_pct"],
                "event_minute_count": metric["minute_count"],
                "control_count": len(control_frame),
                "control_median_range_pct": float(control_frame["range_pct"].median()),
                "control_median_abs_return_pct": float(
                    control_frame["abs_return_pct"].median()
                ),
                "range_multiple": metric["range_pct"]
                / float(control_frame["range_pct"].median()),
            }
        )

    observation_frame = pd.DataFrame(observations)
    valid = observation_frame.loc[observation_frame["status"] == "valid"].copy()
    historical = valid.loc[
        ~valid["release_datetime_ny"].str.startswith("2026-")
    ].copy()
    current = valid.loc[
        valid["release_datetime_ny"].str.startswith("2026-")
    ].iloc[0]

    result = {
        "study": {
            "generated_at": datetime.now(BEIJING).isoformat(),
            "event_date_snapshot": event_data["snapshot_date"],
            "category": event_data["category"],
            "label": event_data["label"],
            "definition": event_data["definition"],
            "instrument": "QGC# non-adjusted continuous COMEX GC",
            "dataset": f"Local minute CSV: {args.source_csv.name}",
            "primary_metric": "exact release minute through +30 minutes high-low range divided by pre-event close",
            "control_design": "nearest 12 before and 12 after non-event windows at the same New York clock minute and weekday",
            "selection_warning": "The 2026 shock motivated this category test, so the primary historical assessment excludes 2026 and the 2026 observation is reported separately.",
            "official_event_count": len(events),
            "valid_event_count": len(valid),
        },
        "historical_2016_2025_primary": summarize(
            historical, args.bootstrap_draws, seed=20260829
        ),
        "full_sample_2016_2026_descriptive": summarize(
            valid, args.bootstrap_draws, seed=20260830
        ),
        "yesterday_2026": {
            "event_time_beijing": current["event_time_beijing"],
            "event_range_pct": float(current["event_range_pct"]),
            "control_median_range_pct": float(current["control_median_range_pct"]),
            "range_multiple": float(current["range_multiple"]),
            "signed_return_pct": float(current["event_signed_return_pct"]),
        },
        "limitations": [
            "Only ten pre-2026 annual observations are available, so confidence intervals are wide.",
            "The 2026 event cannot be treated as a clean out-of-sample test because its observed shock motivated the analysis.",
            "The test measures abnormal volatility, not return direction or the causal contribution of individual sentences.",
            "The non-adjusted continuous contract may be affected by contract-roll behavior; windows with fewer than 25 observed minutes are excluded.",
        ],
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    observation_frame.to_csv(args.event_output, index=False, encoding="utf-8-sig")
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
