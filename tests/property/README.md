# Property tests for pipen-verbose

These Hypothesis-based property tests encode general invariants restored by
pipen-verbose's historical bug fixes: plugin hook sync/async contracts, job
initialization and error logging, percent/markup-safe log formatting, failed-job
lookup and log limits, safe handling of empty job sets, single plugin
instantiation, and width/alignment guarantees of the compact pretty formatter.

Run from the repository root:

```bash
/home/pwwang/github/pipen-verbose/.venv/bin/python -m pytest tests/property -p no:cacheprovider -o addopts="" -q
```

Hypothesis settings: `max_examples=50`, `deadline=None`, `database=None`
(plus `suppress_health_check=[HealthCheck.function_scoped_fixture]` where
`tmp_path` is reused across generated examples). Tests are offline, deterministic
and use temporary files only under pytest's `tmp_path`.
