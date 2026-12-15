"""the price checks of the live contract, run offline on every price state."""

from __future__ import annotations

from typing import Any

import pytest

from supermercapy.lidl.models import parse_product
from tests.conftest import read_fixture
from tests.live.test_lidl import (
    assert_prices_match,
    assert_prices_read,
    offer_prices,
    tiles,
)

SUMMARY_WITHOUT_A_PRICE = {
    "hasVat": False,
    "hasStar": False,
    "currencyCode": "EUR",
    "currencySymbol": "€",
    "displayedCurrency": "€",
}


def campaign() -> list[Any]:
    return tiles(read_fixture("lidl", "campaign.html"))


def upcoming(*, member: bool) -> list[Any]:
    """return the campaign tiles as they read before their week starts."""

    products = campaign()
    for product in products:
        product["price"] = dict(SUMMARY_WITHOUT_A_PRICE)
        for band in product["regionsPrices"].values():
            price = band.pop("currentPrice")
            band.clear()
            if member:
                band["futureLidlPlusPrices"] = [{"price": {"price": price}}]
            else:
                band["futurePrices"] = [{"price": price}]
    return products


def renamed(document: Any, key: str) -> Any:
    if isinstance(document, list):
        return [renamed(item, key) for item in document]
    if not isinstance(document, dict):
        return document
    return {
        f"{name}V2" if name == key else name: renamed(value, key)
        for name, value in document.items()
    }


STATES = pytest.mark.parametrize(
    "products",
    [campaign(), upcoming(member=False), upcoming(member=True)],
    ids=["current", "upcoming", "upcoming member"],
)


@STATES
def test_every_price_state_meets_the_contract(products: list[Any]) -> None:
    assert_prices_match(products, campaign(), label="campaign")
    parsed = tuple(parse_product(item, region="26") for item in products)
    assert_prices_read(parsed, products)
    assert len(offer_prices(parsed)) == len(products)


@STATES
@pytest.mark.parametrize(
    "key",
    [
        "price",
        "currencyCode",
        "oldPrice",
        "discount",
        "percentageDiscount",
        "startDate",
        "endDate",
        "endDateExclusive",
        "packaging",
        "hasVat",
        "priceTheme",
    ],
)
def test_a_renamed_price_key_breaks_the_contract_in_every_state(
    products: list[Any], key: str
) -> None:
    with pytest.raises(AssertionError, match="campaign"):
        assert_prices_match(renamed(products, key), campaign(), label="campaign")


@pytest.mark.parametrize(
    ("products", "container"),
    [
        (campaign(), "currentPrice"),
        (upcoming(member=False), "futurePrices"),
        (upcoming(member=True), "futureLidlPlusPrices"),
    ],
    ids=["current", "upcoming", "upcoming member"],
)
def test_a_published_price_must_be_read_but_a_missing_one_may_be(
    products: list[Any], container: str
) -> None:
    unpriced = {**products[0], "regionsPrices": {"1": {}}}
    assert_prices_read((parse_product(unpriced),), [unpriced])

    moved = renamed(products[0], container)
    with pytest.raises(AssertionError, match="does not read"):
        assert_prices_read((parse_product(moved),), [moved])
