"""Two workers prepare a batch together. Measurements are in worker-minutes."""


def packing_time(trays, pieces):
    """Estimate labor for one batch."""
    work = trays + pieces
    return work * 2
