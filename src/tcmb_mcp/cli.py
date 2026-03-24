"""Standalone CLI for TCMB exchange rates. Outputs JSON to stdout."""

import argparse
import asyncio
import json
import sys

from tcmb_mcp.models import ConversionResult
from tcmb_mcp.tcmb_client import fetch_rates, TCMBError


def _run(coro):
    return asyncio.run(coro)


def _cmd_list_currencies(args):
    response = _run(fetch_rates())
    result = [
        {"code": r.code, "name": r.name, "currency_name": r.currency_name}
        for r in response.rates
    ]
    print(json.dumps(result, ensure_ascii=False, indent=2))


def _cmd_get_rates(args):
    response = _run(fetch_rates(args.date))
    if args.currencies:
        codes = [c.strip().upper() for c in args.currencies.split(",")]
        available = {r.code for r in response.rates}
        for code in codes:
            if code not in available:
                raise ValueError(f"Unknown currency code: {code}")
        response.rates = [r for r in response.rates if r.code in set(codes)]
    print(json.dumps(response.model_dump(), ensure_ascii=False, indent=2))


def _cmd_convert(args):
    response = _run(fetch_rates(args.date))
    rates_by_code = {r.code: r for r in response.rates}

    def get_try_rate(code: str) -> float:
        if code == "TRY":
            return 1.0
        if code not in rates_by_code:
            raise ValueError(f"Unknown currency code: {code}")
        rate = rates_by_code[code]
        if rate.forex_selling is None:
            raise ValueError(f"No forex selling rate available for {code}")
        return rate.forex_selling / rate.unit

    from_rate = get_try_rate(args.from_currency)
    to_rate = get_try_rate(args.to_currency)

    try_amount = args.amount * from_rate
    result = try_amount / to_rate
    effective_rate = from_rate / to_rate

    output = ConversionResult(
        amount=args.amount,
        from_currency=args.from_currency,
        to_currency=args.to_currency,
        result=round(result, 4),
        rate=round(effective_rate, 6),
        date=response.date,
    ).model_dump(by_alias=True)
    print(json.dumps(output, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser(prog="tcmb-cli", description="TCMB exchange rates CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list-currencies", help="List available currencies")

    rates_parser = sub.add_parser("get-rates", help="Fetch exchange rates")
    rates_parser.add_argument("--date", help="Date in YYYY-MM-DD format")
    rates_parser.add_argument("--currencies", help="Comma-separated currency codes")

    convert_parser = sub.add_parser("convert", help="Convert between currencies")
    convert_parser.add_argument("--amount", type=float, required=True)
    convert_parser.add_argument("--from", dest="from_currency", required=True)
    convert_parser.add_argument("--to", dest="to_currency", required=True)
    convert_parser.add_argument("--date", help="Date in YYYY-MM-DD format")

    args = parser.parse_args()
    try:
        if args.command == "list-currencies":
            _cmd_list_currencies(args)
        elif args.command == "get-rates":
            _cmd_get_rates(args)
        elif args.command == "convert":
            _cmd_convert(args)
    except (TCMBError, ValueError) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
