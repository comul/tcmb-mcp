import json
import sys
from unittest.mock import patch

import pytest
import respx
import httpx

from tests.conftest import SAMPLE_XML


@pytest.fixture
def mock_tcmb():
    with respx.mock:
        respx.get("https://www.tcmb.gov.tr/kurlar/today.xml").mock(
            return_value=httpx.Response(200, text=SAMPLE_XML)
        )
        respx.get("https://www.tcmb.gov.tr/kurlar/202404/02042024.xml").mock(
            return_value=httpx.Response(200, text=SAMPLE_XML)
        )
        yield


class TestListCurrencies:
    def test_list_currencies(self, mock_tcmb, capsys):
        from tcmb_mcp.cli import main

        with patch.object(sys, "argv", ["tcmb-cli", "list-currencies"]):
            main()
        output = json.loads(capsys.readouterr().out)
        assert len(output) == 3
        assert output[0]["code"] == "USD"
        assert output[1]["code"] == "EUR"
        assert output[2]["code"] == "GBP"


class TestGetRates:
    def test_get_rates_today(self, mock_tcmb, capsys):
        from tcmb_mcp.cli import main

        with patch.object(sys, "argv", ["tcmb-cli", "get-rates"]):
            main()
        output = json.loads(capsys.readouterr().out)
        assert output["date"] == "2024-04-02"
        assert len(output["rates"]) == 3

    def test_get_rates_with_date(self, mock_tcmb, capsys):
        from tcmb_mcp.cli import main

        with patch.object(sys, "argv", ["tcmb-cli", "get-rates", "--date", "2024-04-02"]):
            main()
        output = json.loads(capsys.readouterr().out)
        assert output["date"] == "2024-04-02"

    def test_get_rates_with_currencies(self, mock_tcmb, capsys):
        from tcmb_mcp.cli import main

        with patch.object(sys, "argv", ["tcmb-cli", "get-rates", "--currencies", "USD,EUR"]):
            main()
        output = json.loads(capsys.readouterr().out)
        assert len(output["rates"]) == 2
        codes = {r["code"] for r in output["rates"]}
        assert codes == {"USD", "EUR"}

    def test_get_rates_unknown_currency(self, mock_tcmb, capsys):
        from tcmb_mcp.cli import main

        with patch.object(sys, "argv", ["tcmb-cli", "get-rates", "--currencies", "XYZ"]):
            with pytest.raises(SystemExit, match="1"):
                main()
        assert "Unknown currency code: XYZ" in capsys.readouterr().err


class TestConvert:
    def test_convert_usd_to_eur(self, mock_tcmb, capsys):
        from tcmb_mcp.cli import main

        with patch.object(
            sys, "argv", ["tcmb-cli", "convert", "--amount", "100", "--from", "USD", "--to", "EUR"]
        ):
            main()
        output = json.loads(capsys.readouterr().out)
        assert output["amount"] == 100.0
        assert output["from"] == "USD"
        assert output["to"] == "EUR"
        assert isinstance(output["result"], float)
        assert isinstance(output["rate"], float)

    def test_convert_usd_to_try(self, mock_tcmb, capsys):
        from tcmb_mcp.cli import main

        with patch.object(
            sys, "argv", ["tcmb-cli", "convert", "--amount", "1", "--from", "USD", "--to", "TRY"]
        ):
            main()
        output = json.loads(capsys.readouterr().out)
        assert output["result"] == 32.5678  # forex_selling rate

    def test_convert_with_date(self, mock_tcmb, capsys):
        from tcmb_mcp.cli import main

        with patch.object(
            sys,
            "argv",
            [
                "tcmb-cli", "convert",
                "--amount", "100", "--from", "USD", "--to", "EUR",
                "--date", "2024-04-02",
            ],
        ):
            main()
        output = json.loads(capsys.readouterr().out)
        assert output["date"] == "2024-04-02"

    def test_convert_unknown_currency(self, mock_tcmb, capsys):
        from tcmb_mcp.cli import main

        with patch.object(
            sys, "argv", ["tcmb-cli", "convert", "--amount", "1", "--from", "XYZ", "--to", "TRY"]
        ):
            with pytest.raises(SystemExit, match="1"):
                main()
        assert "Unknown currency code: XYZ" in capsys.readouterr().err
