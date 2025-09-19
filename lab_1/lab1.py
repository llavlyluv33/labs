import time
import asyncio
import functools


#1
def logger(func):
    @functools.wraps(func)
    def wrap(*a, **kw):
        start_time = time.time()
        result = func(*a, **kw)
        total_time = time.time() - start_time
        print(f"function name: {func.__name__}; args:{a}; result:{result}; time:{total_time}")
        return result

    return wrap


#2
def retry(attempts, delay, exceptions=None):
    def decorator(f):
        @functools.wraps(f)
        def wrap(*a, **kw):
            for i in range(1, attempts + 1):
                try:
                    print(f"attempt №{i}")
                    return f(*a, **kw)
                except Exception as e:
                    if exceptions and type(e) not in exceptions:
                        raise
                    if i == attempts:
                        print(f"retry failed after {attempts} attempts")
                        raise
                    print(f"retrying in {delay}s ...")
                    time.sleep(delay)
        return wrap

    return decorator

#3
def _wrap_cls(func, owner, show_result):
    @functools.wraps(func)
    def wrap(*a, **kw):
        t0 = time.perf_counter()
        print(f"[class-logger] {owner}.{func.__name__} args={a} kwargs={kw}")
        r = func(*a, **kw)
        dt = (time.perf_counter() - t0) * 1000
        if show_result:
            print(f"[class-logger] {owner}.{func.__name__} -> {r!r} in {dt:.2f} ms")
        else:
            print(f"[class-logger] {owner}.{func.__name__} in {dt:.2f} ms")
        return r

    return wrap


def class_logger(*, show_magic_methods=True, show_result=True):
    def deco(cls):
        cname = cls.__name__

        def ok(name):
            m = name.startswith("__") and name.endswith("__")
            return show_magic_methods or not m

        for name, attr in list(vars(cls).items()):
            if not ok(name):
                continue
            if isinstance(attr, staticmethod):
                fn = attr.__func__
                setattr(cls, name, staticmethod(_wrap_cls(fn, cname, show_result)))
            elif isinstance(attr, classmethod):
                fn = attr.__func__
                setattr(cls, name, classmethod(_wrap_cls(fn, cname, show_result)))
            elif callable(attr):
                setattr(cls, name, _wrap_cls(attr, cname, show_result))
        return cls

    return deco
#5
async def async_task_one():
    print("async1 step 1")
    await asyncio.sleep(1)
    print("async1 step 2")
    await asyncio.sleep(4)
    print("async1 step 3")


async def async_task_two():
    print("async2 step 1")
    await asyncio.sleep(3)
    print("async2 step 2")
    await asyncio.sleep(1)
    print("async2 step 3")
    await asyncio.sleep(1)
    print("async2 step 4")


async def run_both():
    await asyncio.gather(async_task_one(), async_task_two())
