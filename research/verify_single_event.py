#!/usr/bin/env python3
"""Verify one gold-market event against a long matched-time control sample.

Raw minute data is fetched from TqSdk at runtime and is not redistributed.
Only aggregate, reproducible statistics are written to the repository.
"""

from __future__ import annotations

import argparse
import json
import os
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
from tqsdk import TqApi, TqAuth, TqBacktest
from tqsdk.backtest.utils import TqBacktestContinuous
from tqsdk.exceptions import BacktestFinished


DEFAULT_SYMBOL = "KQ.m@SHFE.au"
DEFAULT_EVENT = "2026-08-28 22:00:00"
DEFAULT_BASELINE_START = "2016-01-01"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Long-window significance test for a single gold event."
    )
    parser.add_argument("--symbol", default=DEFAULT_SYMBOL)
    parser.add_argument("--event", default=DEFAULT_EVENT)
    parser.add_argument("--baseline-start", default=DEFAULT_BASELINE_START)
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("research/results/jackson-hole-2026.json"),
    )
    parser.add_argument("--bootstrap-draws", type=int, default=20_000)
    return parser.parse_args()


def add_times(frame: pd.DataFrame, minutes: int) -> pd.DataFrame:
    bars = frame.copy()
    bars = bars.loc[bars["close"].notna()].copy()
    bars["bar_start"] = pd.to_datetime(
        bars["datetime"], unit="ns", utc=True
    ).dt.tz_convert("Asia/Shanghai")
    bars["bar_end"] = bars["bar_start"] + pd.Timedelta(minutes=minutes)
    return bars.sort_values("bar_start").drop_duplicates("bar_start")


def patch_empty_continuous_table() -> None:
    def safe_history_quotes(self, trading_day: int) -> dict:
        frame = self._cont_calendar._get_cont_underlying_on_date(
            trading_day=trading_day
        )
        if frame.empty:
            return {}
        return {
            key: {"underlying_symbol": frame.iloc[0][key]}
            for key in frame.columns
            if key.startswith("KQ.m")
        }

    TqBacktestContinuous._get_history_cont_quotes = safe_history_quotes


def capture(frame: pd.DataFrame, rows: dict[int, dict]) -> None:
    valid = frame[(frame["id"] >= 0) & frame["close"].notna()]
    for row in valid.itertuples(index=False):
        rows[int(row.id)] = {
            "datetime": int(row.datetime),
            "open": float(row.open),
            "high": float(row.high),
            "low": float(row.low),
            "close": float(row.close),
            "volume": float(row.volume),
            "open_oi": float(row.open_oi),
            "close_oi": float(row.close_oi),
        }


def replay_segment(
    user: str,
    password: str,
    symbol: str,
    duration_seconds: int,
    start: datetime,
    end: datetime,
    path: Path,
) -> pd.DataFrame:
    if path.exists() and path.stat().st_size > 100:
        return pd.read_csv(path)

    api = TqApi(
        backtest=TqBacktest(start_dt=start, end_dt=end),
        auth=TqAuth(user, password),
        disable_print=True,
    )
    rows: dict[int, dict] = {}
    serial: pd.DataFrame | None = None
    try:
        serial = api.get_kline_serial(symbol, duration_seconds, data_length=1)
        while True:
            api.wait_update()
            capture(serial.tail(2), rows)
    except BacktestFinished:
        if serial is not None:
            capture(serial, rows)
    finally:
        api.close()

    if not rows:
        raise RuntimeError(f"No bars returned for {start:%Y-%m-%d} to {end:%Y-%m-%d}")
    result = pd.DataFrame(rows.values()).sort_values("datetime")
    result.to_csv(path, index=False)
    print(
        f"replayed={start:%Y-%m-%d}:{end:%Y-%m-%d} bars={len(result)}",
        flush=True,
    )
    return result


def download_history(
    user: str,
    password: str,
    symbol: str,
    baseline_start: datetime,
    baseline_end: datetime,
    event_start: datetime,
    event_end: datetime,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    cache_dir = Path("research/.cache")
    cache_dir.mkdir(parents=True, exist_ok=True)
    patch_empty_continuous_table()
    baseline_frames = []
    for year in range(baseline_start.year, baseline_end.year + 1):
        start = max(baseline_start, datetime(year, 1, 1))
        end = min(baseline_end, datetime(year + 1, 1, 1))
        if start >= end:
            continue
        path = cache_dir / f"gold_1800s_{year}.csv"
        baseline_frames.append(
            replay_segment(user, password, symbol, 1800, start, end, path)
        )

    event_path = cache_dir / (
        f"gold_60s_{event_start:%Y%m%d%H%M}_{event_end:%Y%m%d%H%M}.csv"
    )
    event_frame = replay_segment(
        user, password, symbol, 60, event_start, event_end, event_path
    )
    return pd.concat(baseline_frames, ignore_index=True), event_frame


def matched_time_ranges(
    bars: pd.DataFrame,
    event_time: pd.Timestamp,
    window_minutes: int = 30,
    bar_minutes: int = 30,
) -> pd.DataFrame:
    results: list[dict] = []
    event_clock = event_time.strftime("%H:%M:%S")
    for trade_day, day in bars.groupby(bars["bar_start"].dt.date):
        anchor = pd.Timestamp(f"{trade_day} {event_clock}", tz="Asia/Shanghai")
        pre = day.loc[day["bar_end"] <= anchor]
        window = day.loc[
            (day["bar_start"] >= anchor)
            & (day["bar_end"] <= anchor + pd.Timedelta(minutes=window_minutes))
        ]
        expected_bars = window_minutes // bar_minutes
        if pre.empty or len(window) < expected_bars:
            continue
        pre_close = float(pre.iloc[-1]["close"])
        close_end = float(window.iloc[-1]["close"])
        results.append(
            {
                "trade_day": pd.Timestamp(trade_day),
                "weekday": int(pd.Timestamp(trade_day).weekday()),
                "range_pct": (
                    float(window["high"].max()) - float(window["low"].min())
                )
                / pre_close
                * 100.0,
                "abs_return_pct": abs(close_end / pre_close - 1.0) * 100.0,
            }
        )
    return pd.DataFrame(results).sort_values("trade_day")


def bootstrap_median_ci(
    values: pd.Series, draws: int, seed: int = 20260829
) -> tuple[float, float]:
    array = values.to_numpy(dtype=float)
    rng = np.random.default_rng(seed)
    medians = np.empty(draws, dtype=float)
    chunk = 500
    for start in range(0, draws, chunk):
        size = min(chunk, draws - start)
        sampled = rng.choice(array, size=(size, len(array)), replace=True)
        medians[start : start + size] = np.median(sampled, axis=1)
    low, high = np.quantile(medians, [0.025, 0.975])
    return float(low), float(high)


def empirical_upper_tail_p(controls: pd.Series, observed: float) -> float:
    # The +1 correction prevents a zero p-value in a finite reference sample.
    return (1 + int(controls.ge(observed).sum())) / (len(controls) + 1)


def nearest_close(bars: pd.DataFrame, target: pd.Timestamp) -> tuple[str, float]:
    candidates = bars.loc[bars["bar_end"] >= target]
    if candidates.empty:
        raise RuntimeError(f"No close found at or after {target}")
    row = candidates.iloc[0]
    return row["bar_end"].isoformat(), float(row["close"])


def main() -> int:
    args = parse_args()
    user = os.environ.get("TQ_USER", "").strip()
    password = os.environ.get("TQ_PASSWORD", "").strip()
    if not user or not password:
        raise RuntimeError("TQ_USER and TQ_PASSWORD are required")

    event_time = pd.Timestamp(args.event, tz="Asia/Shanghai")
    baseline_start = pd.Timestamp(args.baseline_start).to_pydatetime()
    baseline_end = (
        event_time + pd.Timedelta(days=1)
    ).tz_localize(None).to_pydatetime()
    event_start = (
        event_time - pd.Timedelta(minutes=35)
    ).tz_localize(None).to_pydatetime()
    event_end = (
        event_time + pd.Timedelta(minutes=75)
    ).tz_localize(None).to_pydatetime()

    baseline_raw, event_raw = download_history(
        user,
        password,
        args.symbol,
        baseline_start,
        baseline_end,
        event_start,
        event_end,
    )

    baseline = add_times(baseline_raw, 30)
    event_bars = add_times(event_raw, 1)
    matched = matched_time_ranges(baseline, event_time)
    event_day = event_time.tz_localize(None).normalize()
    event_sample = matched.loc[matched["trade_day"] == event_day]
    controls = matched.loc[matched["trade_day"] < event_day].copy()
    if event_sample.empty or len(controls) < 250:
        raise RuntimeError(
            f"Insufficient matched-time observations: event={len(event_sample)}, controls={len(controls)}"
        )

    pre = event_bars.loc[event_bars["bar_end"] <= event_time]
    if pre.empty:
        raise RuntimeError("No completed pre-event minute bar")
    pre_row = pre.iloc[-1]
    pre_price = float(pre_row["close"])
    returns = {}
    for minutes in (5, 15, 30, 60):
        actual_time, price = nearest_close(
            event_bars, event_time + pd.Timedelta(minutes=minutes)
        )
        returns[f"after_{minutes}m"] = {
            "actual_time": actual_time,
            "close": price,
            "return_pct": (price / pre_price - 1.0) * 100.0,
        }

    event_range = float(event_sample.iloc[0]["range_pct"])
    event_abs_return = float(event_sample.iloc[0]["abs_return_pct"])
    median_range = float(controls["range_pct"].median())
    median_abs_return = float(controls["abs_return_pct"].median())
    range_ci = bootstrap_median_ci(controls["range_pct"], args.bootstrap_draws)
    abs_return_ci = bootstrap_median_ci(
        controls["abs_return_pct"], args.bootstrap_draws, seed=20260830
    )

    robustness_specs = [
        ("all_available", controls),
        (
            "same_weekday",
            controls.loc[controls["weekday"] == int(event_day.weekday())],
        ),
        (
            "last_5_years",
            controls.loc[
                controls["trade_day"] >= event_day - pd.DateOffset(years=5)
            ],
        ),
        (
            "last_3_years",
            controls.loc[
                controls["trade_day"] >= event_day - pd.DateOffset(years=3)
            ],
        ),
        (
            "last_1_year",
            controls.loc[
                controls["trade_day"] >= event_day - pd.DateOffset(years=1)
            ],
        ),
    ]
    robustness = [
        {
            "sample": label,
            "sessions": int(len(sample)),
            "start": sample["trade_day"].min().date().isoformat(),
            "end": sample["trade_day"].max().date().isoformat(),
            "range_median_pct": float(sample["range_pct"].median()),
            "range_p99_pct": float(sample["range_pct"].quantile(0.99)),
            "range_empirical_p_one_sided": empirical_upper_tail_p(
                sample["range_pct"], event_range
            ),
            "exceedances": int(sample["range_pct"].ge(event_range).sum()),
        }
        for label, sample in robustness_specs
    ]

    result = {
        "study": {
            "event": "2026 Jackson Hole Fed Chair keynote",
            "event_time_beijing": event_time.isoformat(),
            "instrument": args.symbol,
            "primary_metric": "30-minute high-low range divided by pre-event close",
            "test": "one-sided empirical upper-tail test with finite-sample +1 correction",
            "baseline_start": controls["trade_day"].min().date().isoformat(),
            "baseline_end": controls["trade_day"].max().date().isoformat(),
            "matched_window_beijing": "22:00-22:30",
            "matched_sessions": int(len(controls)),
            "bootstrap_draws": args.bootstrap_draws,
            "category_inference": "not_tested_single_event_only",
        },
        "event": {
            "pre_event_close": pre_price,
            "returns": returns,
            "range_30m_pct": event_range,
            "abs_return_30m_pct": event_abs_return,
        },
        "controls": {
            "range_median_pct": median_range,
            "range_median_ci95_pct": list(range_ci),
            "range_p90_pct": float(controls["range_pct"].quantile(0.90)),
            "range_p95_pct": float(controls["range_pct"].quantile(0.95)),
            "range_p99_pct": float(controls["range_pct"].quantile(0.99)),
            "abs_return_median_pct": median_abs_return,
            "abs_return_median_ci95_pct": list(abs_return_ci),
        },
        "significance": {
            "range_empirical_p_one_sided": empirical_upper_tail_p(
                controls["range_pct"], event_range
            ),
            "abs_return_empirical_p_one_sided": empirical_upper_tail_p(
                controls["abs_return_pct"], event_abs_return
            ),
            "range_percentile_pct": float(
                controls["range_pct"].le(event_range).mean() * 100.0
            ),
            "range_multiple_of_median": event_range / median_range,
            "robustness": robustness,
        },
        "limitations": [
            "This test validates one event-time shock, not the recurring event category.",
            "The continuous main-contract series may contain roll effects outside the event window.",
            "Event-category claims require multiple historical occurrences and out-of-sample validation.",
            "When screening many events or metrics, false-discovery-rate correction is required.",
        ],
    }

    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
