from tcmb_mcp.models import CurrencyRate, RatesResponse, ConversionResult


def test_currency_rate_with_all_fields():
    rate = CurrencyRate(
        code="USD",
        name="ABD DOLARI",
        currency_name="US DOLLAR",
        unit=1,
        forex_buying=32.1234,
        forex_selling=32.5678,
        banknote_buying=32.1000,
        banknote_selling=32.6000,
        cross_rate_usd=None,
    )
    assert rate.code == "USD"
    assert rate.forex_selling == 32.5678


def test_currency_rate_with_null_fields():
    rate = CurrencyRate(
        code="USD",
        name="ABD DOLARI",
        currency_name="US DOLLAR",
        unit=1,
    )
    assert rate.forex_buying is None
    assert rate.cross_rate_usd is None


def test_rates_response():
    resp = RatesResponse(
        date="2024-04-02",
        bulletin_no="2024/67",
        rates=[
            CurrencyRate(
                code="USD",
                name="ABD DOLARI",
                currency_name="US DOLLAR",
                unit=1,
                forex_selling=32.5678,
            )
        ],
    )
    assert len(resp.rates) == 1
    assert resp.bulletin_no == "2024/67"


def test_conversion_result():
    result = ConversionResult(
        amount=100.0,
        from_currency="USD",
        to_currency="TRY",
        result=3256.78,
        rate=32.5678,
        date="2024-04-02",
    )
    assert result.result == 3256.78
