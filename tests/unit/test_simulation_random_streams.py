from queueless.simulation.random_streams import generator, stream_manifest


def test_stream_derivation_replay_and_separation() -> None:
    streams = stream_manifest(42, 0)
    assert streams == stream_manifest(42, 0)
    assert streams != stream_manifest(42, 1)
    assert streams[0].seed != streams[1].seed
    arrivals = generator(streams[0].seed)
    service = generator(streams[1].seed)
    first = arrivals.random()
    service.random(1000)
    second = arrivals.random()
    fresh = generator(streams[0].seed)
    assert (first, second) == tuple(fresh.random(2))
