# New bugs found while writing property tests

## `_pretty_format` can exceed `width` by one character for dict values

Discovered by `tests/property/test_formatting.py::test_pretty_format_respects_width_and_alignment`
(primary fix `dc036105db017c0e3f029e999d488471df76adf1`).

`pipen_verbose._pretty_format` documents `width` as the maximum line width, but
`_pretty_format_dict` computes the child width as
`width + _prevkey_len - indent - len(repr(k)) - 2` and does not reserve the 1
character for the trailing comma. When a compact value lands exactly at that
budget the rendered line is one character wider than `width`.

Minimal reproducer (current `property-tests` branch):

```python
from pipen_verbose import _pretty_format

out = _pretty_format(
    {"00000": ["", "", {"0": ""}]},
    indent=2, width=30, compact=True, sort_dicts=False,
)
print(out.splitlines()[1])  # "  '00000': ['', '', {'0': ''}]," -> 31 chars > width 30
```

Not patched here (library source is out of scope for the property-tests
branch). The property test currently allows a +1 tolerance so CI stays
deterministic; tightening it to `len(line) <= width` will catch the fix.
