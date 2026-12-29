"""月營收存檔：換月那天只抓到一個市場時，不能把另一個市場洗掉。"""
import os

import pandas as pd

from scanner.history import upsert_revenue


def row(code, market, rev, pub):
    return {"code": code, "market": market, "ym": "2026-10", "published": pub, "industry": "x", "revenue": rev,
            "revenue_prev_month": 1.0, "revenue_last_year": 1.0, "yoy": 5.0, "mom": 1.0, "ytd_yoy": 2.0}


def read(root):
    return pd.read_csv(os.path.join(root, "history", "revenue", "2026-10.csv.gz"), dtype={"code": str}).set_index("code")


def test_missing_market_is_kept(tmp_path):
    root = str(tmp_path)
    upsert_revenue(root, "2026-10", [row("2330", "TWSE", 10.0, "2026-11-12"), row("6274", "TPEx", 20.0, "2026-11-11")])
    upsert_revenue(root, "2026-10", [row("2330", "TWSE", 10.0, "2026-12-11")])
    d = read(root)
    assert set(d.index) == {"2330", "6274"} and d.loc["6274", "revenue"] == 20.0


def test_first_seen_date_is_kept_until_the_number_changes(tmp_path):
    root = str(tmp_path)
    upsert_revenue(root, "2026-10", [row("2330", "TWSE", 10.0, "2026-11-12")])
    upsert_revenue(root, "2026-10", [row("2330", "TWSE", 10.0, "2026-11-17")])
    assert read(root).loc["2330", "published"] == "2026-11-12"
    upsert_revenue(root, "2026-10", [row("2330", "TWSE", 11.0, "2026-11-20")])
    assert read(root).loc["2330", "published"] == "2026-11-20" and read(root).loc["2330", "revenue"] == 11.0
