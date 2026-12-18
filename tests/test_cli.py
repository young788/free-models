from free_models.cli import format_context, is_free, select, supports_tools

FREE = {
    "id": "acme/big:free",
    "name": "Acme Big (free)",
    "context_length": 262144,
    "pricing": {"prompt": "0", "completion": "0", "request": "0", "image": "0"},
    "supported_parameters": ["tools", "temperature"],
}
PAID = {
    "id": "acme/big",
    "name": "Acme Big",
    "context_length": 262144,
    "pricing": {"prompt": "0.000001", "completion": "0.000002"},
    "supported_parameters": ["tools"],
}
SMALL_FREE = {
    "id": "acme/small:free",
    "name": "Acme Small (free)",
    "context_length": 8192,
    "pricing": {"prompt": "0", "completion": "0"},
    "supported_parameters": [],
}


def test_is_free_requires_all_prices_zero():
    assert is_free(FREE)
    assert is_free(SMALL_FREE)
    assert not is_free(PAID)


def test_is_free_treats_missing_pricing_as_unknown():
    assert not is_free({"id": "acme/no-pricing"})
    assert not is_free({"id": "acme/empty", "pricing": {}})
    assert not is_free({"id": "acme/half", "pricing": {"prompt": "0"}})


def test_supports_tools():
    assert supports_tools(FREE)
    assert not supports_tools(SMALL_FREE)


def test_select_filters_and_sorts_by_context():
    models = [SMALL_FREE, PAID, FREE]
    assert [m["id"] for m in select(models)] == ["acme/big:free", "acme/small:free"]
    assert [m["id"] for m in select(models, tools_only=True)] == ["acme/big:free"]
    assert [m["id"] for m in select(models, min_context=100_000)] == ["acme/big:free"]
    assert [m["id"] for m in select(models, query="small")] == ["acme/small:free"]


def test_format_context():
    assert format_context(8192) == "8k"
    assert format_context(262144) == "262k"
    assert format_context(1_048_576) == "1.0M"
