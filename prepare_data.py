"""Turn Netflix's "What We Watched" Excel reports into one tidy CSV.

Usage: python prepare_data.py <folder containing the .xlsx reports>

To add a new half-year, put its report in the same folder and run this again.
"""
import re
import sys
from pathlib import Path

import pandas as pd

OTHER = {"Other Movies", "Other Shows"}
COLUMNS = {"Title": "title", "Available Globally?": "global", "Release Date": "release_date",
           "Hours Viewed": "hours", "Runtime": "runtime", "Views": "views"}


def period_of(path):
    """'...2025Jul-Dec__6_.xlsx' -> '2025 H2'."""
    match = re.search(r"(20\d\d)(Jan-Jun|Jul-Dec)", path.name)
    if not match:
        raise ValueError(f"Cannot tell which half-year {path.name} covers")
    return f"{match[1]} {'H1' if match[2] == 'Jan-Jun' else 'H2'}"


def read_report(path):
    frames = []
    for sheet, kind in [("Shows", "TV Show"), ("Movies", "Movie")]:
        raw = pd.read_excel(path, sheet_name=sheet, header=5)
        frame = raw[list(COLUMNS)].rename(columns=COLUMNS)
        # Footnotes and blank lines have no hours figure
        frame["hours"] = pd.to_numeric(frame["hours"], errors="coerce")
        frame = frame.dropna(subset=["title", "hours"])
        frame.insert(0, "type", kind)
        frames.append(frame)
    out = pd.concat(frames, ignore_index=True)
    out.insert(0, "period", period_of(path))
    return out


def main(folder):
    reports = sorted(Path(folder).glob("*.xlsx"), key=period_of)
    if not reports:
        raise SystemExit(f"No .xlsx reports found in {folder}")
    data = pd.concat([read_report(p) for p in reports], ignore_index=True)
    data["title"] = data["title"].astype(str).str.strip()
    data["other"] = data["title"].isin(OTHER)  # one-row totals for titles under 50k views
    data["release_date"] = pd.to_datetime(data["release_date"], errors="coerce").dt.strftime("%Y-%m-%d")
    data["views"] = pd.to_numeric(data["views"], errors="coerce")
    data = data.drop(columns="runtime")
    data.to_csv("netflix_engagement.csv", index=False)
    summary = data.groupby("period").agg(rows=("title", "size"), hours_bn=("hours", "sum"))
    summary["hours_bn"] = (summary["hours_bn"] / 1e9).round(2)
    print(summary)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "reports")
