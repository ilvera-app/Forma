def stock_days(x0):
    values = x0
    if not isinstance(values, list) or len(values) > 512:
        raise ValueError("Expected at most 512 integer events")
    result, state_1 = 0, 0
    for event in values:
        if (not isinstance(event, int) or isinstance(event, bool)
                or event.bit_length() > 128):
            raise ValueError("Expected an integer event within the measured type limits")
        result, state_1 = result + state_1 + event, state_1 + event
        if result.bit_length() > 512 or state_1.bit_length() > 512:
            raise ValueError("Internal state limit")
    if result.bit_length() > 128:
        raise ValueError("Output limit")
    return result
