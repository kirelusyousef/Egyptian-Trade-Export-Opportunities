"""utils.py - small helpers shared by every module."""
from __future__ import annotations

import base64
from pathlib import Path

import pandas as pd


def load_image_uri(path: Path) -> str | None:
    if not path.exists():
        return None
    mime = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
    }.get(path.suffix.lower())
    if not mime:
        return None
    try:
        raw = base64.b64encode(path.read_bytes()).decode("ascii")
        return f"data:{mime};base64,{raw}"
    except OSError:
        return None


def compact(value) -> str:
    if pd.isna(value):
        return "N/A"
    value = float(value)
    av = abs(value)
    if av >= 1e9:
        return f"{value / 1e9:,.2f}B"
    if av >= 1e6:
        return f"{value / 1e6:,.2f}M"
    if av >= 1e3:
        return f"{value / 1e3:,.2f}k"
    return f"{value:,.2f}"
