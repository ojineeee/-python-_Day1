"""
검증을 통과한 데이터를 CSV/Parquet로 저장하고 읽기/쓰기 성능을 비교한다.
"""

import time
from pathlib import Path

import pandas as pd


def save_and_compare(df: pd.DataFrame, name: str, out_dir: Path) -> dict:
    """
    df를 {name}.csv / {name}.parquet로 저장한 뒤 다시 읽어
    각각의 쓰기/읽기 소요 시간(초)을 측정한다.
    재로딩한 행 수가 원본과 다르면 AssertionError를 발생시켜 저장 무결성을 검증한다.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    csv_path = out_dir / f"{name}.csv"
    parquet_path = out_dir / f"{name}.parquet"

    start = time.perf_counter()
    df.to_csv(csv_path, index=False, encoding="utf-8")
    csv_write_sec = time.perf_counter() - start

    start = time.perf_counter()
    df.to_parquet(parquet_path, index=False)
    parquet_write_sec = time.perf_counter() - start

    start = time.perf_counter()
    reloaded_csv = pd.read_csv(csv_path)
    csv_read_sec = time.perf_counter() - start

    start = time.perf_counter()
    reloaded_parquet = pd.read_parquet(parquet_path)
    parquet_read_sec = time.perf_counter() - start

    assert len(reloaded_csv) == len(df), f"{name}: CSV 재로딩 행 수가 원본과 다릅니다."
    assert len(reloaded_parquet) == len(df), f"{name}: Parquet 재로딩 행 수가 원본과 다릅니다."

    return {
        "dataset": name,
        "rows": len(df),
        "csv_write_sec": round(csv_write_sec, 6),
        "parquet_write_sec": round(parquet_write_sec, 6),
        "csv_read_sec": round(csv_read_sec, 6),
        "parquet_read_sec": round(parquet_read_sec, 6),
    }
