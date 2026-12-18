# free-models

List the LLM models that are **currently free** on [OpenRouter](https://openrouter.ai) — straight from the public catalog, no API key needed.

Free models come and go: providers add `:free` variants, end promotions, and change pricing without much notice. This tiny CLI answers one question reliably: *which models cost exactly $0 right now?*

A model counts as free only when **every** published price (prompt, completion, request, image) is `0` in OpenRouter's own catalog. An id without `:free` is usually the paid variant, so never guess from the name — check the prices.

## Usage

Requires Python 3.10+. No dependencies.

```bash
pip install git+https://github.com/young788/free-models
free-models
```

Or from a checkout:

```bash
python3 -m free_models
```

```text
MODEL                                       CTX  TOOLS
z-ai/glm-5.3:free                          1.0M  yes
google/gemma-4-31b-it:free                 262k  yes
...
14 free models
```

Filters and output formats:

```bash
python3 -m free_models --tools                 # only tool-calling models
python3 -m free_models --min-context 200000    # at least 200k context
python3 -m free_models --search glm            # id/name substring
python3 -m free_models --format markdown       # markdown table
python3 -m free_models --format json           # raw catalog entries
```

## Notes

- The catalog endpoint (`https://openrouter.ai/api/v1/models`) is public; listing models needs no key. *Calling* a model still needs your own OpenRouter API key.
- Free tiers are rate-limited by the provider. A model being listed here means its price is $0, not that it is never busy.
- Prices are re-read on every run, so the output is only as fresh as your last run.

## Development

```bash
python3 -m pytest tests/
```

## License

MIT
