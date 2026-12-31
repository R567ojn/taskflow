from datetime import date

from scripts.check_exceptions import expired


def test_expired_exception_is_reported():
    text = "# expires: 2020-01-01 owner: lead reason: test\nCVE-2020-0001\n"
    assert len(expired(text, date(2026, 1, 1))) == 1


def test_future_exception_is_kept():
    text = "# expires: 2099-01-01 owner: lead reason: test\nCVE-2020-0001\n"
    assert expired(text, date(2026, 1, 1)) == []
