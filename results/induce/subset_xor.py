def compute(x0):
    values = x0
    if not isinstance(values, list) or len(values) > 512:
        raise ValueError("Expected at most 512 integer events")
    result = 0
    if (not isinstance(result, int) or isinstance(result, bool)
            or result.bit_length() > 128):
        raise ValueError("Expected an integer within the supported size")
    for event in values:
        if (not isinstance(event, int) or isinstance(event, bool)
                or event.bit_length() > 128):
            raise ValueError("Expected an integer within the supported size")
        result = (result | event)
        if (not isinstance(result, int) or isinstance(result, bool)
                or result.bit_length() > 128):
            raise ValueError("Expected an integer within the supported size")
    return (result * (2 ** (len(x0) - 1)))
