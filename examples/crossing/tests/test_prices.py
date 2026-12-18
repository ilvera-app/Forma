from fares.tickets import crossing, package


def test_crossings():
    assert crossing(4, 5) == 29
    assert crossing(2, 3) == 11
    assert crossing(7, 0) == 7
    assert crossing(5, 2) == 17
    assert crossing(1, 8) == 17
    assert crossing(6, 7) == 55


def test_packages():
    assert package(4, 5) == 67
    assert package(2, 3) == 27
    assert package(7, 0) == 21
    assert package(5, 2) == 41
    assert package(1, 8) == 43
    assert package(6, 7) == 123
