from tests.conftest import answers, evidence, matches


def test_worst_payment_method():
    a = answers()
    assert matches(a["worst_payment_method"], "5b8c910fcbdd81ed"), \
        "worst_payment_method is not correct: compare payment_failed and payment_succeeded by method"
    assert matches(a["worst_payment_reason"], "f77d1bb58da886e3"), "worst_payment_reason is not correct"


def test_evidence():
    assert evidence("3"), "put a screenshot of your dashboard in evidence/ (name: 3-…png)"
