"""SDK standard tests plus the General Ledger paging contract."""

from unittest.mock import Mock

import pytest
from hotglue_singer_sdk.testing import get_standard_tap_tests

from tap_blackbaud_financial_edge.tap import TapBlackbaudFinancialEdge

SAMPLE_CONFIG = {
    "subscription_key": "placeholder",
    "client_id": "placeholder",
    "client_secret": "placeholder",
    "refresh_token": "placeholder",
    "_refresh_token_via_hg_api": False,
}

# _test_stream_connections makes live HTTP calls; excluded by default.
_STANDARD_TESTS = [
    t
    for t in get_standard_tap_tests(TapBlackbaudFinancialEdge, config=SAMPLE_CONFIG)
    if getattr(t, "__name__", "") != "_test_stream_connections"
]


@pytest.mark.parametrize("test_func", _STANDARD_TESTS)
def test_standard(test_func):
    test_func()


def _streams():
    tap = TapBlackbaudFinancialEdge(config=SAMPLE_CONFIG, parse_env_config=False)
    return {stream.name: stream for stream in tap.discover_streams()}


def _page(count, size):
    return Mock(json=Mock(return_value={"count": count, "value": [{}] * size}))


def test_pages_by_offset_until_count_is_read():
    accounts = _streams()["accounts"]
    # next_link is always null in FE; paging must follow count.
    assert accounts.get_next_page_token(_page(5, 2), None) == 2
    assert accounts.get_next_page_token(_page(5, 2), 2) == 4
    assert accounts.get_next_page_token(_page(5, 1), 4) is None
    # A short or empty page never loops, even if count disagrees.
    assert accounts.get_next_page_token(_page(5, 0), 4) is None
    assert accounts.get_url_params(None, 4)["offset"] == 4


def test_unpaged_list_streams_send_no_paging_params():
    codes = _streams()["transaction_codes"]
    assert codes.get_url_params(None, None) == {}
