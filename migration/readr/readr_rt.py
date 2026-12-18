"""readr_rt: the few names a Python candidate needs to express JavaScript-only outcomes (see FORMAT.md, 'Python mapping')."""


class _Undef:
    __slots__ = ()

    def __repr__(self):
        return 'UNDEF'

    def __bool__(self):
        return False


UNDEF = _Undef()   # JavaScript undefined (when the function's types mention both null and undefined)


class JSError(Exception):
    """An error the code itself throws: new <name>(message). name and message are compared exactly."""

    def __init__(self, name, message=''):
        super().__init__(name, message)
        self.name = name
        self.message = message


class EngineError(Exception):
    """An error the JavaScript engine itself would throw (e.g. TypeError on null.x). Only the name is compared."""

    def __init__(self, name):
        super().__init__(name)
        self.name = name


class JSThrow(Exception):
    """throw <value> where the value is not an Error object."""

    def __init__(self, value):
        super().__init__(value)
        self.value = value


def utf16(s):
    """str -> list of UTF-16 code units (what JavaScript string length and indexes count)."""
    b = s.encode('utf-16-le', 'surrogatepass')
    return [b[i] | (b[i + 1] << 8) for i in range(0, len(b), 2)]


def from_utf16(units):
    """list of UTF-16 code units -> str (pairs joined, lone surrogates kept)."""
    return b''.join(bytes((u & 255, u >> 8)) for u in units).decode('utf-16-le', 'surrogatepass')
