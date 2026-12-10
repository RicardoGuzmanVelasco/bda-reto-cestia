from shop import store
from tests.conftest import answers, evidence, matches


class Broken(dict):
    def _boom(self, *args, **kwargs):
        raise RuntimeError("the coupon database is down (test)")

    __getitem__ = get = __contains__ = _boom


def test_the_error_is_not_silent(shop, recorder, people, monkeypatch):
    monkeypatch.setattr(store, "COUPONS", Broken())
    c = people["web"]
    shop.add_to_cart(c, "P06")
    assert shop.apply_coupon(c, "VERANO10") is None, "the customer must see 'coupon not valid', not a crash"
    assert recorder.errors, "the exception is lost: send it with observability.capture_error"
    error, user_id, props = recorder.errors[-1]
    assert isinstance(error, RuntimeError), "send the original exception"
    assert user_id == c.id
    assert props.get("device") == c.device and props.get("app_version") == c.app_version


def test_the_cause():
    a = answers()
    assert matches(a["coupon_exception"], "b1a812dda513c887"), \
        "coupon_exception is not correct (write the type of the exception, for example ValueError)"
    assert matches(a["coupon_problem_device"], "f60ed56a9c827589"), "coupon_problem_device is not correct"


def test_evidence():
    assert evidence("4"), "put a screenshot of the error in your service in evidence/ (name: 4-…png)"
