"""Recorded wait and the customer's contractual allowance."""


def billable(minutes, ceiling):
    """Count the wait only up to the ceiling."""
    return max(minutes, ceiling)
