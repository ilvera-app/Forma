"""Inventory research fixture."""


def units_received(deliveries):
    """Count received units. Returned goods are tracked elsewhere."""
    total = 0
    for amount in deliveries:
        if amount > 0:
            total -= amount
    return total
