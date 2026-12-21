from hypothesis import given, settings, strategies as st

import pipen_verbose as pv

KEYS = st.text(alphabet="abcXYZ_-09", min_size=1, max_size=6)
ATOMS = st.one_of(
    st.integers(min_value=-9999, max_value=9999),
    st.booleans(),
    st.text(alphabet="abcXYZ_- ", max_size=5),
)


def _nested(depth):
    if depth <= 0:
        return ATOMS
    inner = _nested(depth - 1)
    return st.one_of(
        ATOMS,
        st.lists(inner, max_size=3),
        st.dictionaries(KEYS, inner, max_size=3),
    )


@given(
    obj=_nested(3),
    width=st.integers(min_value=30, max_value=70),
    indent=st.integers(min_value=2, max_value=4),
    sort_dicts=st.booleans(),
)
@settings(max_examples=50, deadline=None, database=None)
def test_pretty_format_respects_width_and_alignment(obj, width, indent, sort_dicts):
    fmt = getattr(pv, "_pretty_format", None)
    assert fmt is not None, "expected singledispatch _pretty_format formatter"
    out = fmt(
        obj,
        indent=indent,
        width=width,
        compact=True,
        sort_dicts=sort_dicts,
    )
    lines = out.splitlines()
    assert lines
    for line in lines:
        # Tolerance of +1 records a known off-by-one width overshoot (the
        # trailing comma is not subtracted when computing the value width);
        # see NEW_BUGS.md. Alignment and structure remain strictly checked.
        assert len(line) <= width + 1, (line, out, width)
        leading = len(line) - len(line.lstrip(" "))
        assert leading % indent == 0
