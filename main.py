"""
프로그램명 : [Day 1] 종합 실습 - 실무형 수집·검증·품질 파이프라인
작성자     : 오의진 (판교캠퍼스 4반)
작성일     : 2026-08-03
설명       : Open-Meteo / countries.dev / ip-api 3개 API를 asyncio.gather()로 동시 수집하고,
             Pydantic v2 모델로 스키마(타입·범위)를 검증한 뒤,
             검증을 통과한 데이터를 CSV/Parquet 두 형식으로 저장하여 읽기/쓰기 성능을 비교한다.

변경내역
- 2026-08-03 : 최초 작성
- 2026-08-03 : main()을 수집/검증·저장/결과출력 단계로 분리하고 콘솔 출력 포맷 정리
"""

import asyncio
from pathlib import Path

import pandas as pd
from pydantic import ValidationError

from collector import collect_all
from models import CountryInfo, IPInfo, WeatherRecord
from storage import save_and_compare

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"


def extract_weather_rows(raw: dict) -> list[dict]:
    """Open-Meteo 응답의 hourly 배열들을 시간 단위 행(row) 리스트로 변환한다."""
    hourly = raw["hourly"]
    return [
        {"time": t, "temperature_2m": temp, "precipitation_probability": pop}
        for t, temp, pop in zip(
            hourly["time"], hourly["temperature_2m"], hourly["precipitation_probability"]
        )
    ]


def extract_country_row(raw: dict) -> dict:
    """countries.dev 응답에서 필요한 필드만 추출한다."""
    return {
        "name": raw.get("name"),
        "alpha3_code": raw.get("alpha3Code"),
        "capital": raw.get("capital"),
        "region": raw.get("region"),
        "population": raw.get("population"),
    }


def extract_ip_row(raw: dict) -> dict:
    """ip-api 응답에서 필요한 필드만 추출한다."""
    keys = ["query", "status", "country", "city", "lat", "lon", "isp"]
    return {key: raw.get(key) for key in keys}


def validate_rows(rows: list[dict], model) -> tuple[list, list]:
    """rows를 순회하며 model로 검증하고 (valid, errors) 리스트로 분리한다."""
    valid, errors = [], []
    for row in rows:
        try:
            valid.append(model(**row))
        except ValidationError as e:
            errors.append({"row": row, "error": e.errors(include_url=False)})
    return valid, errors


# 소스 이름 -> (API 응답을 행(row) 리스트로 변환하는 함수, 검증에 사용할 Pydantic 모델)
EXTRACTORS = {
    "weather": (extract_weather_rows, WeatherRecord),
    "country": (lambda raw: [extract_country_row(raw)], CountryInfo),
    "ip": (lambda raw: [extract_ip_row(raw)], IPInfo),
}


def print_section(title: str) -> None:
    """콘솔 출력을 구분선으로 나눠 가독성을 높인다."""
    line = "=" * 60
    print(f"\n{line}\n {title}\n{line}")


def collect_phase() -> dict:
    """asyncio.gather()로 3개 API를 동시 수집하고 소스별 성공/실패를 출력한다.
    반환값은 {소스명: (응답 데이터 또는 None, 에러 메시지 또는 None)} 형태다.
    """
    results = asyncio.run(collect_all())
    for source, (_, error) in results.items():
        status = "성공" if error is None else f"실패 - {error}"
        print(f"  {source:<8} {status}")
    return results


def validate_and_store_phase(results: dict) -> list[dict]:
    """소스별로 (1) Pydantic 모델 검증 -> valid/errors 분리, (2) 검증 통과 데이터만
    CSV/Parquet로 저장 및 성능 측정을 수행한다. 소스 하나가 수집에 실패해도
    나머지 소스는 계속 처리한다.
    """
    performance_rows = []

    for source, (extract_fn, model) in EXTRACTORS.items():
        data, error = results[source]
        if error is not None:
            print(f"  {source:<8} 수집 실패로 건너뜀")
            continue

        rows = extract_fn(data)
        valid, errors = validate_rows(rows, model)
        print(f"  {source:<8} valid={len(valid):>3}건  errors={len(errors)}건")
        for err in errors:
            print(f"      └ {err['row']} -> {err['error']}")

        if not valid:
            print(f"  {source:<8} 저장할 유효 데이터가 없어 건너뜀")
            continue

        df = pd.DataFrame([record.model_dump() for record in valid])
        performance_rows.append(save_and_compare(df, source, DATA_DIR))

    return performance_rows


def report_performance(performance_rows: list[dict]) -> None:
    """CSV vs Parquet 저장/읽기 성능 측정 결과를 표 형태로 출력한다."""
    if not performance_rows:
        print("  저장된 데이터가 없어 성능 비교 결과가 없습니다.")
        return
    perf_df = pd.DataFrame(performance_rows)
    print(perf_df.to_string(index=False))


def main() -> None:
    print_section("1) 비동기 수집 (Open-Meteo / countries.dev / ip-api)")
    results = collect_phase()

    print_section("2) 스키마 검증 & CSV/Parquet 저장")
    performance_rows = validate_and_store_phase(results)

    print_section("3) CSV vs Parquet 읽기/쓰기 성능 비교 (초)")
    report_performance(performance_rows)
    print()


if __name__ == "__main__":
    main()
