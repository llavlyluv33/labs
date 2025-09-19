import pytest
import asyncio
import time

import lab2

@pytest.mark.asyncio
async def test_delayed_print_returns_message():
    msg = "hello"
    result = await lab2.delayed_print(msg, 0.1)
    assert result == msg

@pytest.mark.asyncio
async def test_gather_three_messages_order_and_content():
    results = await lab2.gather_three_messages()
    assert set(results) == {"message 2 задержка 1 сек", "message 1 задержка 2 сек", "message 3 задержка 3 сек"}
    assert results[0] == "message 2 задержка 1 сек"



def test_run_prints_sequential_and_threads():
    messages = ["message 1", "message 2", "message 3"]
    t_seq = lab2.run_prints_sequential(messages, 2)
    t_thr = lab2.run_prints_threads(messages, 2)

    assert t_thr < t_seq


def test_run_race_without_and_with_lock():
    iterations = 1000
    val_without_lock = lab2.run_race(iterations, use_lock=False)
    val_with_lock = lab2.run_race(iterations, use_lock=True)


    assert val_with_lock == iterations * 10
    assert val_without_lock <= iterations * 10
