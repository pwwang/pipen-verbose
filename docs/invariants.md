# Implicit invariants — `pipen-verbose`

Scope: `pipen-verbose` value formatting and secret masking for log output. Both a formatting edge case and a masking hole were found.

Status legend: **proven** = step-by-step argument from cited lines (plus tests where noted); **argued-only** = argued from cited lines and/or a bounded hypothesis search, not a proof; **counterexample found** = minimized failing case saved as an `xfail` test in `tests/test_invariants.py`; **unverified** = not established.

| ID | Invariant | Location | Status | Opt-relevant | Evidence |
|----|-----------|----------|--------|--------------|----------|
| INV-1 | `_format_secs` formats any non-negative duration as `HH:MM:SS.mmm` with exactly 3 millisecond digits | `pipen_verbose.py:65-82` | counterexample found | No — log formatting only | Argument: milliseconds are `1000 * (sec - int(sec))` formatted with `%03.0f` (77-82); for `59.9996` this rounds to `1000`, printed as `00:00:59.1000` (4 digits, no carry). Minimized `xfail` test `test_format_secs_millisecond_width`. |
| INV-2 | Values under a sensitive key are masked in the formatted log output, including nested containers | `pipen_verbose.py:43-50, 371-426` | counterexample found | No — security of logs; flag if log caches/emitters are optimized | Argument: `_mask_sensitive_value` masks only `str` values and recurses into dicts with `str(k)` only (377-378), discarding the sensitive parent key; `{'password': {'x': 's3cr3t'}}` under key `password` is formatted with `s3cr3t` intact. Minimized `xfail` test `test_sensitive_parent_masks_nested_dict`. Direct string/list values under sensitive keys are masked (passing hypothesis test `test_sensitive_string_value_masked`). |
| INV-3 | `_is_sensitive_key` matches sensitive words on word boundaries; bare `key` is sensitive only when not the first word | `pipen_verbose.py:28-50` | proven | No | Argument: split on `[^a-z0-9]+` after lowercasing (49), then `'key' in words[1:] or not _SENSITIVE_WORDS.isdisjoint(words)` (50). Covered by deterministic tests `test_is_sensitive_key_examples` (`GITHUB_TOKEN`, `api_key` true; `total_tokens`, `key` false). |
| INV-4 | Formatted log values escape `%` and `[` so they cannot be interpreted as logger format args or Rich markup | `pipen_verbose.py:415-424` | proven | No | Argument: each output line goes through `.replace('%','%%').replace('[','\\[')` (417,423); multi-line branch applies it per line (416-421). No escaping of `]` is required by Rich markup. Argued from code; existing tests cover multi-line values. |

## Details
### INV-1
- Invariant: `_format_secs` formats any non-negative duration as `HH:MM:SS.mmm` with exactly 3 millisecond digits
- Location: `pipen_verbose.py:65-82`
- Status: **counterexample found**
- Optimization relevance: No — log formatting only
- Evidence: Argument: milliseconds are `1000 * (sec - int(sec))` formatted with `%03.0f` (77-82); for `59.9996` this rounds to `1000`, printed as `00:00:59.1000` (4 digits, no carry). Minimized `xfail` test `test_format_secs_millisecond_width`.

### INV-2
- Invariant: Values under a sensitive key are masked in the formatted log output, including nested containers
- Location: `pipen_verbose.py:43-50, 371-426`
- Status: **counterexample found**
- Optimization relevance: No — security of logs; flag if log caches/emitters are optimized
- Evidence: Argument: `_mask_sensitive_value` masks only `str` values and recurses into dicts with `str(k)` only (377-378), discarding the sensitive parent key; `{'password': {'x': 's3cr3t'}}` under key `password` is formatted with `s3cr3t` intact. Minimized `xfail` test `test_sensitive_parent_masks_nested_dict`. Direct string/list values under sensitive keys are masked (passing hypothesis test `test_sensitive_string_value_masked`).

### INV-3
- Invariant: `_is_sensitive_key` matches sensitive words on word boundaries; bare `key` is sensitive only when not the first word
- Location: `pipen_verbose.py:28-50`
- Status: **proven**
- Optimization relevance: No
- Evidence: Argument: split on `[^a-z0-9]+` after lowercasing (49), then `'key' in words[1:] or not _SENSITIVE_WORDS.isdisjoint(words)` (50). Covered by deterministic tests `test_is_sensitive_key_examples` (`GITHUB_TOKEN`, `api_key` true; `total_tokens`, `key` false).

### INV-4
- Invariant: Formatted log values escape `%` and `[` so they cannot be interpreted as logger format args or Rich markup
- Location: `pipen_verbose.py:415-424`
- Status: **proven**
- Optimization relevance: No
- Evidence: Argument: each output line goes through `.replace('%','%%').replace('[','\\[')` (417,423); multi-line branch applies it per line (416-421). No escaping of `]` is required by Rich markup. Argued from code; existing tests cover multi-line values.
