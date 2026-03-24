from pydantic import BaseModel, Field


class CurrencyRate(BaseModel):
    code: str
    name: str
    currency_name: str
    unit: int
    forex_buying: float | None = None
    forex_selling: float | None = None
    banknote_buying: float | None = None
    banknote_selling: float | None = None
    cross_rate_usd: float | None = None


class RatesResponse(BaseModel):
    date: str
    bulletin_no: str
    rates: list[CurrencyRate]


class ConversionResult(BaseModel):
    amount: float
    from_currency: str = Field(serialization_alias="from")
    to_currency: str = Field(serialization_alias="to")
    result: float
    rate: float
    date: str
