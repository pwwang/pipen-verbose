import re
import pytest
from hypothesis import given, settings, strategies as st

from pipen_verbose import (
    _format_secs, _is_sensitive_key, _mask_sensitive_value, _format_value,
)


@given(st.text(alphabet="XYZ123", min_size=1, max_size=20))
@settings(max_examples=100, deadline=None)
def test_sensitive_string_value_masked(secret):
    out = "\n".join(_format_value(secret, "password", 8, 0))
    assert secret not in out
    assert "********" in out


def test_is_sensitive_key_examples():
    assert _is_sensitive_key("GITHUB_TOKEN")
    assert _is_sensitive_key("api_key")
    assert _is_sensitive_key("password")
    assert not _is_sensitive_key("total_tokens")
    assert not _is_sensitive_key("key")
    assert _is_sensitive_key("KAGGLE_KEY")


def test_format_secs_normal_widths():
    for sec in [0, 1.2, 59.5, 3600.5]:
        assert re.fullmatch(r"\d{2}:\d{2}:\d{2}\.\d{3}", _format_secs(sec))


def test_mask_list_under_sensitive_key():
    masked = _mask_sensitive_value(["a", "b"], "password")
    assert masked == ["********", "********"]


@pytest.mark.xfail(strict=True, reason=(
    "Millisecond field rounds to 1000 for 59.9996 without carry, producing "
    "'00:00:59.1000' (4 fractional digits) instead of 3."
))
def test_format_secs_millisecond_width():
    assert len(_format_secs(59.9996).split(".")[1]) == 3


@pytest.mark.xfail(strict=True, reason=(
    "_mask_sensitive_value recurses into dict values with the child key only "
    "(pipen_verbose.py:377-378), dropping sensitivity inherited from the "
    "parent key: a nested secret under 'password' is logged in clear text."
))
def test_sensitive_parent_masks_nested_dict():
    masked = _mask_sensitive_value({"password": {"x": "s3cr3t"}}, "password")
    assert "s3cr3t" not in repr(masked)
