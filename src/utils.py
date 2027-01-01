"""Python counterparts of the helpers in utils.gleam."""

import time
from collections.abc import Callable
from typing import TypeVar

T = TypeVar("T")

start = time.perf_counter()


def pp(txt: str) -> None:
    dur = time.perf_counter() - start
    print(f"[{fmt_duration(dur)}] {txt}")


def pp_day(txt: str) -> None:
    print(f"\n#### {txt}")


def fmt_duration(secs: float) -> str:
    return f"{secs:.2f}s"


def run_it(fn_to_run: Callable[[str], T], file: str) -> T:
    with open(file) as f:
        content = f.read()
    return fn_to_run(content.rstrip())


def time_it(fn_to_run: Callable[[str], T], file: str) -> T:
    global start
    start = time.perf_counter()
    res = run_it(fn_to_run, file)
    pp(f"{fn_to_run.__name__} : {file} -> {res}")
    return res
