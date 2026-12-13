"""Non-preemptive counter withdrawal; active service remains operational."""

from dataclasses import dataclass

from queueless.domain import ServiceCounterConfig
from queueless.domain.validation import require


@dataclass
class CounterState:
    config: ServiceCounterConfig
    operational: bool
    customer: int | None = None
    withdraw_after_service: bool = False

    def request_availability(self, operational: bool) -> None:
        if self.customer is not None and not operational:
            self.withdraw_after_service = True
        else:
            self.operational = operational
            self.withdraw_after_service = False

    def assign(self, customer: int) -> None:
        require(
            self.operational
            and self.customer is None
            and not self.withdraw_after_service,
            "counter unavailable for assignment",
        )
        self.customer = customer

    def complete(self, customer: int) -> None:
        require(self.customer == customer, "completion does not match counter occupant")
        self.customer = None
        if self.withdraw_after_service:
            self.operational = False
            self.withdraw_after_service = False
