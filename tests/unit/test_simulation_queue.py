import pytest

from queueless.domain import ContractError
from queueless.simulation.queue import WaitingQueue
from queueless.simulation.recording import CustomerRecord


def test_fifo_and_empty_queue() -> None:
    queue = WaitingQueue()
    for customer in (2, 1, 3):
        queue.admit(customer)
    assert [queue.next_customer() for _ in range(3)] == [2, 1, 3]
    assert len(queue) == 0
    with pytest.raises(ContractError):
        queue.next_customer()


def test_assignment_and_timestamp_guards() -> None:
    record = CustomerRecord(10, 0, 1, 0)
    with pytest.raises(ContractError):
        record.begin(9)
    with pytest.raises(ContractError):
        record.finish(11)
    record.begin(12)
    with pytest.raises(ContractError):
        record.begin(13)
    with pytest.raises(ContractError):
        record.finish(11)
    record.finish(15)
    with pytest.raises(ContractError):
        record.finish(16)
