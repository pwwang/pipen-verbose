import asyncio
import inspect
from pathlib import Path
from types import SimpleNamespace

import pytest
from hypothesis import HealthCheck, example, given, settings, strategies as st
from rich.markup import escape
from xqute import JobStatus

import pipen_verbose as pv
from pipen_verbose import PipenVerbose

SETTINGS = settings(
    max_examples=50,
    deadline=None,
    database=None,
    suppress_health_check=[HealthCheck.function_scoped_fixture],
)


def _invoke(fn, *args):
    """Call a plugin hook whether it is sync or async."""
    result = fn(*args)
    if inspect.isawaitable(result):

        async def _await():
            return await result

        return asyncio.run(_await())
    return result


class FakeFile:
    def __init__(self, path=None, text=None):
        self.path = Path(path) if path is not None else None
        self._text = text
        self.mounted = None

    def __fspath__(self):
        if self.path is None:
            raise TypeError("in-memory file has no path")
        return str(self.path)

    def is_file(self):
        if self.path is not None:
            return self.path.is_file()
        return self._text is not None

    async def a_is_file(self):
        return self.is_file()

    async def a_read_text(self):
        if self.path is not None:
            return self.path.read_text(encoding="utf-8")
        return self._text or ""

    def __str__(self):
        return str(self.path) if self.path is not None else "<memory>"


class FakeJob:
    def __init__(
        self,
        index,
        status=JobStatus.FINISHED,
        proc=None,
        stderr=None,
        input_=None,
        output=None,
    ):
        self.index = index
        self.status = status
        self._status = status
        self.proc = proc
        self.name = f"job_{index}"
        self.logs = []
        self.stderr_file = stderr if stderr is not None else FakeFile(text="")
        self.stdout_file = FakeFile(text="")
        self.script_file = FakeFile(text="")
        self.input = dict(input_) if input_ is not None else {}
        self.output = dict(output) if output is not None else {}

    def log(self, *args, **kwargs):
        self.logs.append((args, kwargs))


class FakeProc:
    def __init__(self, name="proc", jobs=(), size=None, envs=None, input_data=None):
        self.name = name
        self.jobs = list(jobs)
        self.size = size if size is not None else len(self.jobs)
        self.envs = {} if envs is None else dict(envs)
        self.logs = []
        self.scheduler = SimpleNamespace(name="scheduler")
        self.template = SimpleNamespace(name="template")
        self.lang = None
        self.forks = None
        self.cache = None
        self.dirsig = None
        self.output_flatten = False
        self.pipeline = SimpleNamespace(config={})
        self.input = SimpleNamespace(data=input_data)

    def log(self, *args, **kwargs):
        self.logs.append((args, kwargs))


class FakeData:
    def __init__(self, text, columns=("a",)):
        self._text = text
        self.columns = list(columns)

    def map(self, fn):
        return self

    def applymap(self, fn):
        return self

    def __setitem__(self, key, value):
        pass

    def to_string(self, **kwargs):
        return self._text

    def __str__(self):
        return self._text


def _joined(logs):
    return " ".join(" ".join(str(a) for a in args) for args, _ in logs)


@given(name=st.text(alphabet="abcXYZ_-09", min_size=1, max_size=8))
@SETTINGS
def test_plugin_hooks_are_async_coroutines(name):
    hooks = [
        "on_proc_input_computed",
        "on_proc_start",
        "on_job_init",
        "on_proc_done",
    ]
    for hook in hooks:
        fn = getattr(PipenVerbose, hook, None)
        assert fn is not None, f"missing hook {hook}"
        impl = getattr(fn, "impl", fn)
        # Every hook must be awaitable by pipen uniformly.
        assert inspect.iscoroutinefunction(impl), f"{hook} must be async"

    plugin = PipenVerbose()
    proc = FakeProc(name=name, jobs=[], size=1, input_data=FakeData("a\n1"))
    _invoke(plugin.on_proc_input_computed, proc)
    assert proc.logs


@given(
    size=st.integers(min_value=2, max_value=999),
    value=st.integers(min_value=-(10**6), max_value=10**6),
)
@SETTINGS
def test_job_init_logs_input_output_only_for_first_job(size, value):
    plugin = PipenVerbose()
    assert hasattr(plugin, "on_job_init"), "on_job_init hook should exist"
    proc = FakeProc(name="proc", size=size)
    first = FakeJob(0, proc=proc, input_={"a": value}, output={"b": value})
    later = FakeJob(size - 1, proc=proc, input_={"a": value}, output={"b": value})

    _invoke(plugin.on_job_init, first)
    _invoke(plugin.on_job_init, later)

    text = _joined(first.logs)
    assert "in.a" in text and str(value) in text
    assert "out.b" in text
    assert later.logs == []
    assert plugin.tic > 0


@given(
    name=st.text(alphabet="abcXYZ_-09 ", min_size=1, max_size=8),
    value=st.integers(min_value=-(10**6), max_value=10**6),
)
@SETTINGS
def test_single_job_proc_logs_input_output(name, value):
    plugin = PipenVerbose()
    proc = FakeProc(name=name, size=1, envs={})
    job = FakeJob(0, proc=proc, input_={"a": value}, output={"b": value})
    proc.jobs = [job]

    _invoke(plugin.on_proc_start, proc)
    if hasattr(plugin, "on_job_init"):
        _invoke(plugin.on_job_init, job)

    text = _joined(proc.logs + job.logs)
    assert "in.a" in text and str(value) in text
    assert "out.b" in text


@given(
    envs=st.dictionaries(
        keys=st.text(alphabet="abcXYZ_-./ ", min_size=1, max_size=8),
        values=st.integers(min_value=-999, max_value=999),
        max_size=5,
    )
)
@SETTINGS
def test_proc_start_handles_process_without_jobs(envs):
    plugin = PipenVerbose()
    proc = FakeProc(name="proc", jobs=[], size=0, envs=envs)

    _invoke(plugin.on_proc_start, proc)

    text = _joined(proc.logs)
    for key, value in envs.items():
        assert key in text
        assert str(value) in text


@given(
    failed_index=st.integers(min_value=1, max_value=500),
    marker=st.text(alphabet="abcXYZ_-09", min_size=1, max_size=8),
)
@SETTINGS
def test_failed_job_lookup_uses_job_index(tmp_path, failed_index, marker):
    plugin = PipenVerbose()
    stderr_path = tmp_path / "stderr.txt"
    stderr_path.write_text(marker + "\n", encoding="utf-8")
    proc = FakeProc(name="proc", size=2)
    failed = FakeJob(
        failed_index,
        JobStatus.FAILED,
        proc=proc,
        stderr=FakeFile(path=stderr_path),
    )
    succeeded = FakeJob(failed_index + 1, JobStatus.FINISHED, proc=proc)
    proc.jobs = [failed, succeeded]

    _invoke(plugin.on_proc_done, proc, False)

    logged_values = [
        args[2]
        for args, _ in failed.logs
        if len(args) >= 3 and args[1] == "[red]%s[/red]"
    ]
    assert escape(marker) in logged_values
    assert succeeded.logs == []


LINE_ALPHABET = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ[]%/0123 -_"


@given(stderr_lines=st.lists(st.text(alphabet=LINE_ALPHABET, min_size=1, max_size=20), min_size=1, max_size=4))
@example(stderr_lines=["[bold]boom[/bold]", "100% [red]x[/red]"])
@SETTINGS
def test_error_log_escapes_markup(tmp_path, stderr_lines):
    plugin = PipenVerbose()
    stderr_path = tmp_path / "stderr.txt"
    stderr_path.write_text("\n".join(stderr_lines) + "\n", encoding="utf-8")
    proc = FakeProc(name="proc", size=1)
    failed = FakeJob(0, JobStatus.FAILED, proc=proc, stderr=FakeFile(path=stderr_path))
    proc.jobs = [failed]

    _invoke(plugin.on_proc_done, proc, False)

    logged_lines = [
        args[2]
        for args, _ in failed.logs
        if len(args) >= 3 and args[1] == "[red]%s[/red]"
    ]
    assert logged_lines == [escape(line) for line in stderr_lines]


@given(
    job_index=st.integers(min_value=0, max_value=100),
    marker=st.text(alphabet="abcXYZ09_-", min_size=1, max_size=6),
)
@SETTINGS
def test_failed_job_error_logs_include_limit(tmp_path, job_index, marker):
    plugin = PipenVerbose()
    stderr_path = tmp_path / "stderr.txt"
    stderr_path.write_text(marker + "\n", encoding="utf-8")
    proc = FakeProc(name="proc", size=job_index + 1)
    jobs = [
        FakeJob(
            i,
            JobStatus.FAILED if i == job_index else JobStatus.FINISHED,
            proc=proc,
            stderr=FakeFile(path=stderr_path) if i == job_index else None,
        )
        for i in range(job_index + 1)
    ]
    proc.jobs = jobs
    failed = jobs[job_index]

    _invoke(plugin.on_proc_done, proc, False)

    error_logs = [
        (args, kwargs)
        for args, kwargs in failed.logs
        if args and args[0] == "error"
    ]
    assert error_logs
    for _, kwargs in error_logs:
        assert kwargs.get("limit") == job_index + 1


NON_FAILED_STATUSES = [
    getattr(JobStatus, name)
    for name in dir(JobStatus)
    if name.isupper()
    and not name.startswith("_")
    and getattr(JobStatus, name) != JobStatus.FAILED
    and not callable(getattr(JobStatus, name))
]


@given(statuses=st.lists(st.sampled_from(NON_FAILED_STATUSES), max_size=5))
@SETTINGS
def test_proc_done_without_failed_jobs_returns_cleanly(statuses):
    plugin = PipenVerbose()
    proc = FakeProc(name="proc", size=len(statuses))
    proc.jobs = [FakeJob(i, status, proc=proc) for i, status in enumerate(statuses)]

    _invoke(plugin.on_proc_done, proc, False)

    text = _joined(proc.logs)
    assert "Time elapsed" in text
    assert "Failed jobs" not in text


@given(
    payload=st.text(alphabet="abcXYZ09_-% ", max_size=8),
    extra=st.text(alphabet="abcXYZ09_-% ", max_size=8),
)
@SETTINGS
def test_input_data_with_percent_logs_safely(payload, extra):
    plugin = PipenVerbose()
    first = f"col: 100% {payload}"
    second = f"row: {extra} %s"
    data = FakeData(first + "\n" + second, columns=["a"])
    proc = FakeProc(name="proc", size=1, input_data=data)

    _invoke(plugin.on_proc_input_computed, proc)

    debug_messages = [
        args[1]
        for args, _ in proc.logs
        if len(args) >= 2 and args[0] == "debug"
    ]
    assert debug_messages
    decoded = [msg % () for msg in debug_messages]
    joined = "\n".join(decoded)
    assert payload in joined
    assert extra in joined


def test_plugin_declares_single_instantiation():
    assert PipenVerbose.__dict__.get("instantiate") is True
