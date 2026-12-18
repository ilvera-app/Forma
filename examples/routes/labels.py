"""Incomplete handlers for the read-only discovery demo. No implementations are loaded."""
def route_label(record):
    raise NotImplementedError

def depot_code(record):
    raise NotImplementedError

def test_route_label():
    assert route_label("aa|71|north") == "north/aa"
    assert route_label("kappa|3|west") == "west/kappa"
    assert route_label("blue|2|south|priority") == "south/blue"
    assert route_label("e|9|central|ready|29") == "central/e"
    assert route_label("U2|31|North East") == "North East/U2"

def test_depot_code():
    assert depot_code("lake:standard") == "lake"
    assert depot_code("g:express") == "g"
    assert depot_code("hill:special") == "hill"
    assert depot_code("ab-1:hold") == "ab-1"
