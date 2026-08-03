"""Pydantic 스키마(WeatherRecord/CountryInfo/IPInfo) 검증에 대한 pytest 테스트."""

import pytest
from pydantic import ValidationError

from models import CountryInfo, IPInfo, WeatherRecord


def test_weather_record_valid():
    record = WeatherRecord(
        time="2024-01-01T00:00", temperature_2m=5.3, precipitation_probability=20
    )
    assert record.temperature_2m == 5.3


def test_weather_record_invalid_precipitation():
    with pytest.raises(ValidationError):
        WeatherRecord(time="2024-01-01T00:00", temperature_2m=5.3, precipitation_probability=150)


def test_country_info_valid():
    country = CountryInfo(
        name="Korea", alpha3_code="KOR", capital="Seoul", region="Asia", population=51780579
    )
    assert country.alpha3_code == "KOR"


def test_country_info_negative_population():
    with pytest.raises(ValidationError):
        CountryInfo(name="Korea", alpha3_code="KOR", capital="Seoul", region="Asia", population=-1)


def test_ip_info_valid():
    ip_info = IPInfo(
        query="8.8.8.8",
        status="success",
        country="United States",
        city="Ashburn",
        lat=39.03,
        lon=-77.5,
        isp="Google LLC",
    )
    assert ip_info.status == "success"


def test_ip_info_invalid_status():
    with pytest.raises(ValidationError):
        IPInfo(query="8.8.8.8", status="fail", country="United States", lat=39.03, lon=-77.5)


def test_ip_info_invalid_latitude():
    with pytest.raises(ValidationError):
        IPInfo(query="8.8.8.8", status="success", country="United States", lat=200.0, lon=-77.5)
