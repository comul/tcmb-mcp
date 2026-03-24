import type { ExtensionAPI } from "@mariozechner/pi-coding-agent";
import { Type } from "@sinclair/typebox";
import { execSync } from "child_process";

export default function (pi: ExtensionAPI) {
  pi.registerTool({
    name: "tcmb_list_currencies",
    label: "TCMB List Currencies",
    description:
      "List all currencies supported by TCMB (Turkey's Central Bank). Returns currency codes, Turkish names, and English names.",
    parameters: Type.Object({}),
    async execute() {
      const output = execSync("tcmb-cli list-currencies", { encoding: "utf-8" });
      return { content: [{ type: "text", text: output }] };
    },
  });

  pi.registerTool({
    name: "tcmb_get_rates",
    label: "TCMB Get Rates",
    description:
      "Fetch TCMB exchange rates for a given date or today. Returns rates for all or filtered currencies.",
    parameters: Type.Object({
      date: Type.Optional(Type.String({ description: "Date in YYYY-MM-DD format. Omit for today." })),
      currencies: Type.Optional(
        Type.String({ description: "Comma-separated currency codes, e.g. 'USD,EUR'" })
      ),
    }),
    async execute(_toolCallId, params) {
      const args = ["get-rates"];
      if (params.date) args.push("--date", params.date);
      if (params.currencies) args.push("--currencies", params.currencies);
      const output = execSync(`tcmb-cli ${args.join(" ")}`, { encoding: "utf-8" });
      return { content: [{ type: "text", text: output }] };
    },
  });

  pi.registerTool({
    name: "tcmb_convert",
    label: "TCMB Convert",
    description:
      "Convert an amount between two currencies using TCMB rates. Uses forex_selling rates with TRY as cross-rate base.",
    parameters: Type.Object({
      amount: Type.Number({ description: "Amount to convert" }),
      from: Type.String({ description: "Source currency code, e.g. 'USD'" }),
      to: Type.String({ description: "Target currency code, e.g. 'EUR'" }),
      date: Type.Optional(Type.String({ description: "Date in YYYY-MM-DD format. Omit for today." })),
    }),
    async execute(_toolCallId, params) {
      const args = ["convert", "--amount", String(params.amount), "--from", params.from, "--to", params.to];
      if (params.date) args.push("--date", params.date);
      const output = execSync(`tcmb-cli ${args.join(" ")}`, { encoding: "utf-8" });
      return { content: [{ type: "text", text: output }] };
    },
  });
}
