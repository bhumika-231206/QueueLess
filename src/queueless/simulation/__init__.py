"""QueueSim: reproducible in-memory discrete-event queue simulations."""

from queueless.simulation.engine import simulate
from queueless.simulation.scenarios import make_scenario

__all__ = ["make_scenario", "simulate"]
