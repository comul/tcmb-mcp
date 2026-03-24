import pytest

SAMPLE_XML = """\
<?xml version="1.0" encoding="UTF-8"?>
<Tarih_Date Tarih="02.04.2024" Date="04/02/2024" Bulten_No="2024/67">
    <Currency CrossOrder="0" Kod="USD" CurrencyCode="USD">
        <Unit>1</Unit>
        <Isim>ABD DOLARI</Isim>
        <CurrencyName>US DOLLAR</CurrencyName>
        <ForexBuying>32.1234</ForexBuying>
        <ForexSelling>32.5678</ForexSelling>
        <BanknoteBuying>32.1000</BanknoteBuying>
        <BanknoteSelling>32.6000</BanknoteSelling>
        <CrossRateUSD/>
        <CrossRateOther/>
    </Currency>
    <Currency CrossOrder="1" Kod="EUR" CurrencyCode="EUR">
        <Unit>1</Unit>
        <Isim>EURO</Isim>
        <CurrencyName>EURO</CurrencyName>
        <ForexBuying>34.5678</ForexBuying>
        <ForexSelling>35.0123</ForexSelling>
        <BanknoteBuying>34.5000</BanknoteBuying>
        <BanknoteSelling>35.1000</BanknoteSelling>
        <CrossRateUSD>1.0898</CrossRateUSD>
        <CrossRateOther/>
    </Currency>
    <Currency CrossOrder="9" Kod="GBP" CurrencyCode="GBP">
        <Unit>1</Unit>
        <Isim>INGILIZ STERLINI</Isim>
        <CurrencyName>POUND STERLING</CurrencyName>
        <ForexBuying>40.1234</ForexBuying>
        <ForexSelling>40.5678</ForexSelling>
        <BanknoteBuying>40.0000</BanknoteBuying>
        <BanknoteSelling>40.7000</BanknoteSelling>
        <CrossRateUSD>1.2625</CrossRateUSD>
        <CrossRateOther/>
    </Currency>
</Tarih_Date>
"""


@pytest.fixture
def sample_xml() -> str:
    return SAMPLE_XML
