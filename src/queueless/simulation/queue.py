"""One shared FIFO waiting queue; identifiers are anonymous admission sequences."""

from collections import deque

from queueless.domain.validation import require


class WaitingQueue:
    def __init__(self) -> None:
        self._items: deque[int] = deque()

    def admit(self, customer: int) -> None:
        self._items.append(customer)

    def next_customer(self) -> int:
        require(bool(self._items), "cannot dispatch from empty queue")
        return self._items.popleft()

    def __len__(self) -> int:
        return len(self._items)
