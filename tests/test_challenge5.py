from tests.conftest import evidence


def test_android_coupons_work(shop, recorder, people):
    c = people["android"]
    shop.add_to_cart(c, "P10")
    assert shop.apply_coupon(c, "verano10") is not None, "the coupon 'verano10' must work"
    assert shop.apply_coupon(c, " fresco15 ") is not None, "the coupon ' fresco15 ' must work"
    applied = [p for name, _, p in recorder.events if name == "coupon_applied"]
    assert [p["code"] for p in applied] == ["VERANO10", "FRESCO15"], "send the code as it is in the catalog"


def test_an_unknown_coupon_is_not_an_error(shop, recorder, people):
    c = people["ios"]
    shop.add_to_cart(c, "P10")
    assert shop.apply_coupon(c, "NOEXISTE") is None
    assert recorder.names()[-1] == "coupon_rejected"
    assert not recorder.errors, "an unknown coupon is a normal case, not an error: do not send it as an error"


def test_evidence():
    assert evidence("5"), "put a screenshot of before and after the repair in evidence/ (name: 5-…png)"
