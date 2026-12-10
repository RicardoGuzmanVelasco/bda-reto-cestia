import json
import re

import pytest

from company.customers import customers
from company.traffic import run
from shop.catalog import CATALOG
from shop.store import PaymentFailed

PLAN = {
    "app_opened": set(),
    "product_viewed": {"product_id", "category", "price"},
    "product_added": {"product_id", "quantity", "cart_value"},
    "checkout_started": {"cart_value", "items"},
    "coupon_applied": {"code", "discount"},
    "coupon_rejected": {"code"},
    "payment_succeeded": {"method", "amount"},
    "payment_failed": {"method", "reason"},
}
COMMON = {"device", "app_version"}


def number(value) -> float:
    assert isinstance(value, (int, float)) and not isinstance(value, bool), \
        f"{value!r} must be a number (int or float), not {type(value).__name__}"
    return float(value)


def check_plan(name, user_id, props, customer):
    assert name in PLAN, f"the event '{name}' is not in the tracking plan"
    assert user_id == customer.id, f"'{name}': the user must be the id of the customer"
    missing = (PLAN[name] | COMMON) - props.keys()
    assert not missing, f"'{name}': properties missing: {sorted(missing)}"
    assert props["device"] == customer.device and props["app_version"] == customer.app_version


def test_a_purchase(shop, recorder, people):
    c = people["ios"]
    shop.open_app(c)
    shop.view_product(c, "P01")
    shop.add_to_cart(c, "P01", 2)
    shop.view_product(c, "P10")
    shop.add_to_cart(c, "P10")
    shop.start_checkout(c)
    shop.apply_coupon(c, "VERANO10")
    shop.pay(c, "card", card_number=c.card_number)

    assert recorder.names() == [
        "app_opened", "product_viewed", "product_added", "product_viewed", "product_added",
        "checkout_started", "coupon_applied", "payment_succeeded",
    ]
    for name, user_id, props in recorder.events:
        check_plan(name, user_id, props, c)

    viewed = recorder.first("product_viewed")[2]
    assert viewed["product_id"] == "P01" and viewed["category"] == "fruit"
    assert number(viewed["price"]) == 2.49
    added = recorder.first("product_added")[2]
    assert number(added["quantity"]) == 2 and number(added["cart_value"]) == 4.98
    checkout = recorder.first("checkout_started")[2]
    assert number(checkout["items"]) == 3 and number(checkout["cart_value"]) == 13.97
    coupon = recorder.first("coupon_applied")[2]
    assert coupon["code"] == "VERANO10" and number(coupon["discount"]) == 1.40
    paid = recorder.first("payment_succeeded")[2]
    assert paid["method"] == "card" and number(paid["amount"]) == 12.57


def test_a_failed_payment(shop, recorder, people):
    c = people["web"]
    shop.open_app(c)
    shop.add_to_cart(c, "P06")
    shop.start_checkout(c)
    with pytest.raises(PaymentFailed):
        shop.pay(c, "bizum")
    name, user_id, props = recorder.events[-1]
    assert name == "payment_failed", "when the payment fails, send payment_failed"
    check_plan(name, user_id, props, c)
    assert props["method"] == "bizum" and props["reason"] == "timeout"


def test_a_rejected_coupon(shop, recorder, people):
    c = people["ios"]
    shop.add_to_cart(c, "P06")
    assert shop.apply_coupon(c, "NOEXISTE") is None
    name, user_id, props = recorder.events[-1]
    assert name == "coupon_rejected"
    check_plan(name, user_id, props, c)
    assert props["code"] == "NOEXISTE"


def test_privacy_and_format(recorder):
    run(200, sink=recorder)
    names = {c.name for c in customers(200)}
    missing = set(PLAN) - set(recorder.names())
    assert not missing, f"in one day of traffic, the shop did not send: {sorted(missing)}"
    for name, user_id, props in recorder.events:
        assert name in PLAN, f"the event '{name}' is not in the tracking plan"
        json.dumps(props)  # if this fails, a value cannot be sent as JSON (Decimal?)
        for key, value in props.items():
            assert not re.search(r"mail|name|card", key), f"'{name}': do not send personal data ({key})"
            text = str(value)
            assert "@" not in text, f"'{name}': do not send emails"
            assert not re.search(r"\d{13,19}", text), f"'{name}': do not send card numbers"
            assert text not in names, f"'{name}': do not send names"
