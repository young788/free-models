"""List currently-free LLM models from OpenRouter's public catalog.

No API key needed: the catalog endpoint is public. A model counts as free
only when every published price (prompt, completion, request, image) is 0.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request

CATALOG_URL = "https://openrouter.ai/api/v1/models"
PRICE_FIELDS = ("prompt", "completion", "request", "image")


def fetch_catalog(url: str = CATALOG_URL, timeout: float = 30.0) -> list[dict]:
    request = urllib.request.Request(url, headers={"User-Agent": "free-models/0.1.0"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        payload = json.load(response)
    return payload.get("data", [])


def is_free(model: dict) -> bool:
    pricing = model.get("pricing") or {}
    # Missing pricing is unknown, not free: require the two core prices.
    if pricing.get("prompt") is None or pricing.get("completion") is None:
        return False
    for field in PRICE_FIELDS:
        value = pricing.get(field)
        if value is None:
            continue
        try:
            if float(value) != 0.0:
                return False
        except (TypeError, ValueError):
            return False
    return True


def supports_tools(model: dict) -> bool:
    params = model.get("supported_parameters") or []
    return "tools" in params


def context_length(model: dict) -> int:
    return int(model.get("context_length") or 0)


def select(models: list[dict], *, tools_only: bool = False,
           min_context: int = 0, query: str = "") -> list[dict]:
    picked = [m for m in models if is_free(m)]
    if tools_only:
        picked = [m for m in picked if supports_tools(m)]
    if min_context:
        picked = [m for m in picked if context_length(m) >= min_context]
    if query:
        needle = query.lower()
        picked = [m for m in picked
                  if needle in (m.get("id") or "").lower()
                  or needle in (m.get("name") or "").lower()]
    return sorted(picked, key=lambda m: (-context_length(m), m.get("id") or ""))


def format_context(length: int) -> str:
    if length >= 1_000_000:
        return f"{length / 1_000_000:.1f}M"
    if length >= 1_000:
        return f"{length // 1_000}k"
    return str(length)


def render_table(models: list[dict]) -> str:
    rows = [(m.get("id") or "", format_context(context_length(m)),
             "yes" if supports_tools(m) else "-") for m in models]
    width = max((len(r[0]) for r in rows), default=5)
    lines = [f"{'MODEL':<{width}}  {'CTX':>6}  TOOLS"]
    lines += [f"{mid:<{width}}  {ctx:>6}  {tools}" for mid, ctx, tools in rows]
    lines.append(f"\n{len(models)} free models")
    return "\n".join(lines)


def render_markdown(models: list[dict]) -> str:
    lines = ["| Model | Context | Tools |", "|---|---|---|"]
    for m in models:
        lines.append(f"| `{m.get('id')}` | {format_context(context_length(m))} "
                     f"| {'yes' if supports_tools(m) else '-'} |")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="free-models",
        description="List currently-free LLM models on OpenRouter (no API key needed).")
    parser.add_argument("--tools", action="store_true",
                        help="only models that support tool calling")
    parser.add_argument("--min-context", type=int, default=0, metavar="N",
                        help="only models with at least N context tokens")
    parser.add_argument("--search", default="", metavar="TEXT",
                        help="filter by id or name substring")
    parser.add_argument("--format", choices=("table", "json", "markdown"),
                        default="table")
    args = parser.parse_args(argv)

    try:
        catalog = fetch_catalog()
    except Exception as exc:  # network, HTTP, JSON errors
        print(f"error: could not fetch catalog: {exc}", file=sys.stderr)
        return 1

    models = select(catalog, tools_only=args.tools,
                    min_context=args.min_context, query=args.search)
    if args.format == "json":
        print(json.dumps(models, ensure_ascii=False, indent=2))
    elif args.format == "markdown":
        print(render_markdown(models))
    else:
        print(render_table(models))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
