"""Versioned stream derivation independent of execution order and Python hash()."""

import numpy as np

from queueless.domain import SeedStream
from queueless.domain.validation import count


def stream_manifest(master_seed: int, replication_index: int) -> tuple[SeedStream, ...]:
    SeedStream(name="master", seed=master_seed)
    count(replication_index, "replication_index")
    children = np.random.SeedSequence([master_seed, replication_index]).spawn(2)
    return tuple(
        SeedStream(
            name=name,
            seed=sum(
                int(word) << (32 * i) for i, word in enumerate(child.generate_state(4))
            ),
        )
        for name, child in zip(("arrivals", "service"), children, strict=True)
    )


def generator(seed: int) -> np.random.Generator:
    return np.random.Generator(np.random.PCG64(seed))
