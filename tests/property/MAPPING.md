# Fix -> property test mapping: pipen-verbose

- **Repo:** pipen-verbose
- **Branch:** property-tests
- **Base:** origin/master
- **Command:** `/home/pwwang/github/pipen-verbose/.venv/bin/python -m pytest tests/property -p no:cacheprovider -o addopts="" -q`
- **Fix commits mined:** 12; **property tests:** 11; **mapped commits:** 11

## Property tests (invariant families)

### `tests/property/test_hooks.py::test_plugin_hooks_are_async_coroutines`

- **Invariant:** All PipenVerbose plugin hooks are async coroutines (including on_proc_input_computed) so pipen can await every hook uniformly.
- **Primary fix:** `58e4ebb8af4fb059e503613422e841fcec90291b` (2026-01-01 - fix: change on_proc_input_computed to async for better performance)
- **Pre-fix commit checked:** `c430cbe3c1996a60ee912e0ac1259faf6af4c192`
- **Related fix commits:** `58e4ebb8af4fb059e503613422e841fcec90291b`

### `tests/property/test_hooks.py::test_job_init_logs_input_output_only_for_first_job`

- **Invariant:** Job input and output are logged from on_job_init exactly once for the first job (index 0), while other job indices log nothing and tic is updated.
- **Primary fix:** `cbdd80d9dd5ff8bf20a3291e011f9a1ddae8e201` (2025-12-15 - fix: add Job import and refactor job logging in PipenVerbose)
- **Pre-fix commit checked:** `1d1975cdfd36bc8719f9106c5065abcebc929b6c`
- **Related fix commits:** `cbdd80d9dd5ff8bf20a3291e011f9a1ddae8e201`

### `tests/property/test_hooks.py::test_single_job_proc_logs_input_output`

- **Invariant:** A process with a single job (size == 1) still logs its input and output values.
- **Primary fix:** `7fc0d409084be5d8e652e4524fb55204c0cf6154` (2025-07-31 - fix: update job condition and adjust test assertions)
- **Pre-fix commit checked:** `02d1ff11f7a7c61243d6bd5016644290619497d4`
- **Related fix commits:** `7fc0d409084be5d8e652e4524fb55204c0cf6154`

### `tests/property/test_hooks.py::test_proc_start_handles_process_without_jobs`

- **Invariant:** on_proc_start tolerates a process with no jobs and still logs its environment values without raising.
- **Primary fix:** `e6a8c6cc46cab92434c5397b04b0bb91581301e4` (2025-07-31 - fix: fix error when process has no jobs)
- **Pre-fix commit checked:** `5a0287d07558984a7d3feb1107ec0986e10ecf60`
- **Related fix commits:** `e6a8c6cc46cab92434c5397b04b0bb91581301e4`

### `tests/property/test_hooks.py::test_failed_job_lookup_uses_job_index`

- **Invariant:** Failed-job stderr lookup selects the failed job by its job.index attribute rather than by list position, independent of job ordering or numbering.
- **Primary fix:** `777e6174c5a8de45428455428b8d1218965e3393` (2026-07-09 - fix: improve job retrieval logic in PipenVerbose class)
- **Pre-fix commit checked:** `cb93c65f45cd76547f3e03f52173f1200b56a05b`
- **Related fix commits:** `777e6174c5a8de45428455428b8d1218965e3393`

### `tests/property/test_hooks.py::test_error_log_escapes_markup`

- **Invariant:** Arbitrary stderr text containing Rich markup brackets is escaped before being passed to error logging so markup is never interpreted.
- **Primary fix:** `bbce4e34a6fbc82ebecc2a2b052731c5d631b82a` (2025-12-11 - fix: escape error log messages to prevent markup interpretation)
- **Pre-fix commit checked:** `c4f73d9bfecfdf351868d4e6bc5f41dc4d0338ef`
- **Related fix commits:** `bbce4e34a6fbc82ebecc2a2b052731c5d631b82a`

### `tests/property/test_hooks.py::test_failed_job_error_logs_include_limit`

- **Invariant:** Every error log emitted for a failed job forwards limit=job.index+1 so messages are not suppressed for jobs with index greater than 3.
- **Primary fix:** `5dd0279d5a987de36b5ed876a0536d80b974bb8c` (2024-09-28 - fix: fix error log not printed when job.index > 3)
- **Pre-fix commit checked:** `5bcd903f9ee346150bb753046ba810f0daf41a29`
- **Related fix commits:** `5dd0279d5a987de36b5ed876a0536d80b974bb8c`

### `tests/property/test_hooks.py::test_proc_done_without_failed_jobs_returns_cleanly`

- **Invariant:** on_proc_done with succeeded=False and no FAILED jobs returns cleanly after logging elapsed time without indexing an empty list or logging failure details.
- **Primary fix:** `854c251c7a6308e524864d0a2fd1743b495f0f40` (2022-01-07 - 🚑 Fix when there is no failed jobs.)
- **Pre-fix commit checked:** `783c7642a3bfb49603dc4532586428e75bb5a799`
- **Related fix commits:** `854c251c7a6308e524864d0a2fd1743b495f0f40`

### `tests/property/test_hooks.py::test_input_data_with_percent_logs_safely`

- **Invariant:** Input data containing percent signs is escaped so logged messages survive %-formatting without error and preserve the literal data.
- **Primary fix:** `058f529d4a84491e4cbc5eb3b6382bdb6c1e833e` (2021-12-07 - 🐛 Fix when there is `%` when logging data)
- **Pre-fix commit checked:** `14c00547606f212cdb6b7338fe1b3aa5c76fc595`
- **Related fix commits:** `058f529d4a84491e4cbc5eb3b6382bdb6c1e833e`

### `tests/property/test_hooks.py::test_plugin_declares_single_instantiation`

- **Invariant:** PipenVerbose declares instantiate = True so simplug creates and shares a single plugin instance.
- **Primary fix:** `14bb83af4dca45317583b1da2cb8fbd9a8183d9d` (2025-09-12 - fix: ensure PipenVerbose plugin is instantiated only once to adopt simplug 0.5.6)
- **Pre-fix commit checked:** `ca647f5371f69572039ee765e317395f4753c980`
- **Related fix commits:** `14bb83af4dca45317583b1da2cb8fbd9a8183d9d`

### `tests/property/test_formatting.py::test_pretty_format_respects_width_and_alignment`

- **Invariant:** Compact pretty-formatting keeps every output line within width (with a +1 tolerance for a documented trailing-comma off-by-one, see NEW_BUGS.md) and indentation aligned to multiples of indent.
- **Primary fix:** `dc036105db017c0e3f029e999d488471df76adf1` (2025-04-28 - fix: fix alignment for pretty-printing functions)
- **Pre-fix commit checked:** `921734eafdd26869a29475ca6654724e2163025d`
- **Related fix commits:** `dc036105db017c0e3f029e999d488471df76adf1`

## Per-commit mapping table

| sha | date | kind | module | subject | mapped test / reason |
|---|---|---|---|---|---|
| `777e6174c5a8` | 2026-07-09 | code | pipen_verbose.py | fix: improve job retrieval logic in PipenVerbose class | `tests/property/test_hooks.py::test_failed_job_lookup_uses_job_index` |
| `58e4ebb8af4f` | 2026-01-01 | code | pipen_verbose.py | fix: change on_proc_input_computed to async for better performance | `tests/property/test_hooks.py::test_plugin_hooks_are_async_coroutines` |
| `cbdd80d9dd5f` | 2025-12-15 | code | pipen_verbose.py | fix: add Job import and refactor job logging in PipenVerbose | `tests/property/test_hooks.py::test_job_init_logs_input_output_only_for_first_job` |
| `bbce4e34a6fb` | 2025-12-11 | code | pipen_verbose.py | fix: escape error log messages to prevent markup interpretation | `tests/property/test_hooks.py::test_error_log_escapes_markup` |
| `14bb83af4dca` | 2025-09-12 | code | pipen_verbose.py | fix: ensure PipenVerbose plugin is instantiated only once to adopt simplug 0.5.6 | `tests/property/test_hooks.py::test_plugin_declares_single_instantiation` |
| `7fc0d409084b` | 2025-07-31 | code | pipen_verbose.py | fix: update job condition and adjust test assertions | `tests/property/test_hooks.py::test_single_job_proc_logs_input_output` |
| `e6a8c6cc46ca` | 2025-07-31 | code | pipen_verbose.py | fix: fix error when process has no jobs | `tests/property/test_hooks.py::test_proc_start_handles_process_without_jobs` |
| `dc036105db01` | 2025-04-28 | code | pipen_verbose.py | fix: fix alignment for pretty-printing functions | `tests/property/test_formatting.py::test_pretty_format_respects_width_and_alignment` |
| `5dd0279d5a98` | 2024-09-28 | code | pipen_verbose.py | fix: fix error log not printed when job.index > 3 | `tests/property/test_hooks.py::test_failed_job_error_logs_include_limit` |
| `63c15599081f` | 2022-12-07 | code | pipen_verbose.py | 🚨 Fix linting | untestable: typing/lint/style only - removed unused TYPE_CHECKING import, no runtime change |
| `854c251c7a63` | 2022-01-07 | code | pipen_verbose.py | 🚑 Fix when there is no failed jobs. | `tests/property/test_hooks.py::test_proc_done_without_failed_jobs_returns_cleanly` |
| `058f529d4a84` | 2021-12-07 | code | pipen_verbose.py | 🐛 Fix when there is `%` when logging data | `tests/property/test_hooks.py::test_input_data_with_percent_logs_safely` |

## Pre-fix verification (parent run)

Each test's `pre_fix_commit` was checked out in a temporary git worktree, `tests/property/` was copied there, and the test was run with the repository venv (`PYTHONPATH=<worktree>`). "failed" = an assertion failed on pre-fix code; "errored" = collection/import error because a symbol or API used by the test did not exist yet at the pre-fix commit. Raw results: `tests/property/verification.json`.

| test nodeid | pre-fix commit | result at pre-fix | observed |
|---|---|---|---|
| `tests/property/test_hooks.py::test_plugin_hooks_are_async_coroutines` | `c430cbe3c1996a60ee912e0ac1259faf6af4c192` | failed (assertion) at pre-fix | 1 failed in 0.27s |
| `tests/property/test_hooks.py::test_job_init_logs_input_output_only_for_first_job` | `1d1975cdfd36bc8719f9106c5065abcebc929b6c` | errored at pre-fix | 1 error in 0.10s |
| `tests/property/test_hooks.py::test_single_job_proc_logs_input_output` | `02d1ff11f7a7c61243d6bd5016644290619497d4` | errored at pre-fix | 1 error in 0.10s |
| `tests/property/test_hooks.py::test_proc_start_handles_process_without_jobs` | `5a0287d07558984a7d3feb1107ec0986e10ecf60` | errored at pre-fix | 1 error in 0.10s |
| `tests/property/test_hooks.py::test_failed_job_lookup_uses_job_index` | `cb93c65f45cd76547f3e03f52173f1200b56a05b` | failed (assertion) at pre-fix | 1 failed in 0.93s |
| `tests/property/test_hooks.py::test_error_log_escapes_markup` | `c4f73d9bfecfdf351868d4e6bc5f41dc4d0338ef` | errored at pre-fix | 1 error in 0.12s |
| `tests/property/test_hooks.py::test_failed_job_error_logs_include_limit` | `5bcd903f9ee346150bb753046ba810f0daf41a29` | failed (assertion) at pre-fix | 1 error in 0.11s |
| `tests/property/test_hooks.py::test_proc_done_without_failed_jobs_returns_cleanly` | `783c7642a3bfb49603dc4532586428e75bb5a799` | failed (assertion) at pre-fix | 1 error in 0.11s |
| `tests/property/test_hooks.py::test_input_data_with_percent_logs_safely` | `14c00547606f212cdb6b7338fe1b3aa5c76fc595` | errored at pre-fix | 1 error in 0.12s |
| `tests/property/test_hooks.py::test_plugin_declares_single_instantiation` | `ca647f5371f69572039ee765e317395f4753c980` | errored at pre-fix | 1 error in 0.10s |
| `tests/property/test_formatting.py::test_pretty_format_respects_width_and_alignment` | `921734eafdd26869a29475ca6654724e2163025d` | errored at pre-fix | 1 error in 0.08s |

Summary: 11 mapped tests; errored: 7, failed (assertion): 4.
