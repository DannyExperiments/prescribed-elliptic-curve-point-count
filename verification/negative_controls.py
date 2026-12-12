"""Check that the standalone proofs reject alterations to either witness."""

from contextlib import redirect_stdout
from io import StringIO

import first
import second


def check_changes(data):
    c, x, y = data.CURVE, *data.POINT
    # Change one exposed value at a time, leaving all others untouched.
    changes = {
        "P": data.P + 1,
        "N": data.N - 1,
        "CURVE": (0, c[1] + 1, 0, c[3], 0),
        "POINT": (x, y + 1),
        "ORDER": 2 * data.ORDER,
        "FACTORS": {2: 1},
        "CERTS": {},
    }
    with redirect_stdout(StringIO()):
        data.main()
    for field, altered in changes.items():
        original = getattr(data, field)
        try:
            setattr(data, field, altered)
            with redirect_stdout(StringIO()):
                data.main()
        except ValueError as error:
            if str(error) != "invalid certificate":
                raise
        else:
            raise RuntimeError(f"{data.__name__} accepted a modified {field}")
        finally:
            setattr(data, field, original)
    print(f"{data.__name__}: rejected {len(changes)} altered certificates.")


if __name__ == "__main__":
    check_changes(first)
    check_changes(second)
