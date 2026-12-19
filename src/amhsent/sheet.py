"""Build the (private) label sheet from raw collected comments, plus blind re-label samples."""
from __future__ import annotations

import pandas as pd

from .scrub import find_duplicates, letter_count, script_of, scrub_text

RAW_COLUMNS = ["video_id", "topic", "published_date", "text_raw"]
SHEET_COLUMNS = [
    "id", "batch", "video_id", "topic", "sensitivity", "script", "text",
    "label", "skip_reason", "name_replaced", "notes",
]


def clean_and_filter(raw: pd.DataFrame, min_letters: int = 2) -> tuple[pd.DataFrame, dict]:
    """Scrub, drop empty / letterless comments and duplicates. Returns (df, report)."""
    missing = [c for c in RAW_COLUMNS if c not in raw.columns]
    if missing:
        raise ValueError(f"raw data is missing columns: {missing}")
    report = {"raw": len(raw)}
    df = raw.copy()
    if "sensitivity" not in df.columns:
        df["sensitivity"] = "normal"
    df["text"] = df["text_raw"].fillna("").map(scrub_text)
    df = df[df["text"] != ""]
    report["non_empty"] = len(df)
    df = df[df["text"].map(letter_count) >= min_letters]
    report["with_letters"] = len(df)
    df = df.reset_index(drop=True)
    drop = find_duplicates(list(zip(df["video_id"], df["text"])))
    df = df.drop(index=sorted(drop)).reset_index(drop=True)
    report["after_dedup"] = len(df)
    report["duplicates_dropped"] = len(drop)
    df["script"] = df["text"].map(script_of)
    return df, report


def cap_and_shuffle(df: pd.DataFrame, cap_per_video: int = 70, seed: int = 42) -> pd.DataFrame:
    """Random cap per video, then a global shuffle so any prefix is a random sample."""
    parts = [g.sample(n=min(len(g), cap_per_video), random_state=seed) for _, g in df.groupby("video_id")]
    out = pd.concat(parts) if parts else df.iloc[0:0]
    return out.sample(frac=1.0, random_state=seed).reset_index(drop=True)


def build_label_sheet(raw: pd.DataFrame, cap_per_video: int = 70, seed: int = 42,
                      batch_size: int = 250) -> tuple[pd.DataFrame, dict]:
    df, report = clean_and_filter(raw)
    df = cap_and_shuffle(df, cap_per_video, seed)
    report["after_cap"] = len(df)
    df["id"] = [f"c{i + 1:05d}" for i in range(len(df))]
    df["batch"] = [i // batch_size + 1 for i in range(len(df))]
    for col in ["label", "skip_reason", "name_replaced", "notes"]:
        df[col] = ""
    return df[SHEET_COLUMNS], report


def blind_sample(df: pd.DataFrame, n: int, seed: int, keep: list[str]) -> pd.DataFrame:
    """Random sample with an empty `label` column and no gold labels (for re-labeling blind)."""
    s = df.sample(n=min(n, len(df)), random_state=seed)[keep].copy()
    s["label"] = ""
    return s.reset_index(drop=True)