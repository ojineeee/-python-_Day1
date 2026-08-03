"""
Pydantic v2 데이터 검증 모델
- WeatherRecord : Open-Meteo 시간대별 기온/강수확률
- CountryInfo   : countries.dev 국가 정보
- IPInfo        : ip-api IP 기반 지역 정보
"""

from typing import Optional

from pydantic import BaseModel, Field, field_validator


class WeatherRecord(BaseModel):
    """Open-Meteo 시간대별 기온/강수확률 레코드. 값이 합리적인 범위인지 검증한다."""

    time: str
    temperature_2m: float = Field(ge=-50, le=60)
    precipitation_probability: int = Field(ge=0, le=100)


class CountryInfo(BaseModel):
    """countries.dev 국가 정보. alpha3_code는 3자리, population은 음수가 될 수 없다."""

    name: str
    alpha3_code: str = Field(min_length=3, max_length=3)
    capital: Optional[str] = None
    region: str
    population: int = Field(ge=0)


class IPInfo(BaseModel):
    """ip-api IP 기반 지역 정보. status는 'success'만 허용하고 위경도는 지구 범위로 검증한다."""

    query: str
    status: str
    country: str
    city: Optional[str] = None
    lat: float = Field(ge=-90, le=90)
    lon: float = Field(ge=-180, le=180)
    isp: Optional[str] = None

    @field_validator("status")
    @classmethod
    def status_must_be_success(cls, v: str) -> str:
        if v != "success":
            raise ValueError("status가 'success'가 아닙니다")
        return v
