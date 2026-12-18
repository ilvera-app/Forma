from fares.port import handling
from fares.route import fare


def crossing(places, zone):
    return fare(places, zone) + handling(places, zone)


def package(places, zone):
    return 2 * fare(places, zone) + 3 * handling(places, zone)
