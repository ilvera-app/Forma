from packing import packing_time


def test_recorded_batches():
    assert packing_time(2, 3) == 34
    assert packing_time(7, 1) == 56
    assert packing_time(3, 2) == 36
    assert packing_time(4, 7) == 62
    assert packing_time(9, 2) == 72
    assert packing_time(0, 0) == 10
