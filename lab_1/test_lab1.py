import io
import asyncio
import unittest
from contextlib import redirect_stdout
import pytest
from unittest.mock import patch,call
from lab1 import (
    logger, retry, class_logger, _wrap_cls,
    async_task_one, async_task_two, run_both
)



def test_logger_preserves_result():

    @logger
    def add(a, b):
        return a + b

    buf = io.StringIO()
    with redirect_stdout(buf):
        result = add(10, 20)

    assert result == 30


def test_logger_with_keyword_args():

    @logger
    def greet(name, message="Hello"):
        return f"{message}, {name}!"

    buf = io.StringIO()
    with redirect_stdout(buf):
        result = greet("Alice", message="Welcome")

    output = buf.getvalue()

    assert result == "Welcome, Alice!"
    assert "function name: greet" in output
    assert "args:('Alice',)" in output
    assert "result:Welcome, Alice!" in output

def test_success_first_try():
    @retry(attempts=3, delay=0.1, exceptions=(ValueError,))
    def foo():
        return 42

    assert foo() == 42


def test_success_after_retry():
    calls = {"count": 0}

    @retry(attempts=3, delay=0.1, exceptions=(ValueError,))
    def foo():
        calls["count"] += 1
        if calls["count"] == 1:
            raise ValueError("fail once")
        return "ok"

    assert foo() == "ok"
    assert calls["count"] == 2


def test_always_fail_raises_after_attempts():
    calls = {"count": 0}

    @retry(attempts=3, delay=0.01, exceptions=(ValueError,))
    def foo():
        calls["count"] += 1
        raise ValueError("always fail")

    with pytest.raises(ValueError):
        foo()
    assert calls["count"] == 3


def test_unexpected_exception_not_retried():
    calls = {"count": 0}

    @retry(attempts=5, delay=0.01, exceptions=(ValueError,))
    def foo():
        calls["count"] += 1
        raise KeyError("not handled")

    with pytest.raises(KeyError):
        foo()
    assert calls["count"] == 1


def test_delay_called_between_retries():
    calls = {"count": 0}

    @retry(attempts=3, delay=0.5, exceptions=(ValueError,))
    def foo():
        calls["count"] += 1
        raise ValueError("fail")

    with patch("time.sleep") as mocked_sleep:
        with pytest.raises(ValueError):
            foo()
        mocked_sleep.assert_has_calls([call(0.5), call(0.5)])

def test_wrap_cls_logs_and_returns_value(capsys):
    def f(x, y):
        return x + y

    wrapped = _wrap_cls(f, owner="MyClass", show_result=True)
    result = wrapped(2, 3)

    assert result == 5

    captured = capsys.readouterr().out
    assert " MyClass.f" in captured
    assert "-> 5 in" in captured


def test_wrap_cls_logs_and_returns_value(capsys):
    def f(x, y):
        return x + y

    wrapped = _wrap_cls(f, owner="MyClass", show_result=True)
    result = wrapped(2, 3)

    assert result == 5

    captured = capsys.readouterr().out
    assert "[class-logger] MyClass.f" in captured
    assert "-> 5 in" in captured

def test_wrap_cls_logs_without_result(capsys):
    def f(x):
        return x * 2

    wrapped = _wrap_cls(f, owner="OtherClass", show_result=False)
    result = wrapped(4)

    assert result == 8

    captured = capsys.readouterr().out
    assert "[class-logger] OtherClass.f" in captured
    assert "->" not in captured


def test_class_logger_on_methods(capsys):
    @class_logger(show_result=True)
    class Foo:
        name = "Foo"

        def add(self, x, y):
            return x + y

        @staticmethod
        def mul(x, y):
            return x * y

        @classmethod
        def sub(cls, x, y):
            return x - y

    f = Foo()

    assert f.add(1, 2) == 3
    assert f.mul(2, 3) == 6
    assert f.sub(5, 2) == 3

    captured = capsys.readouterr().out
    assert "[class-logger] Foo.add" in captured
    assert "[class-logger] Foo.mul" in captured
    assert "[class-logger] Foo.sub" in captured


def test_class_logger_without_result(capsys):
    @class_logger(show_result=False)
    class Bar:
        name = "Bar"

        def foo(self):
            return "ok"

    b = Bar()
    assert b.foo() == "ok"

    captured = capsys.readouterr().out
    assert "[class-logger] Bar.foo" in captured
    assert "->" not in captured


def test_class_logger_preserves_functionality():
    @class_logger(show_result=True)
    class Baz:
        name = "Baz"

        def echo(self, msg):
            return msg

    b = Baz()
    assert b.echo("hello") == "hello"

class TestAsyncTasks(unittest.TestCase):
    def test_async_prints(self):
        buf = io.StringIO()

        async def run():
            with redirect_stdout(buf):
                await run_both()

        asyncio.run(run())
        out = buf.getvalue()
        for msg in (
                "async1 step 1",
                "async1 step 2",
                "async1 step 3",
                "async2 step 1",
                "async2 step 2",
                "async2 step 3",
                "async2 step 4",
        ):
            self.assertIn(msg, out)

