"""Compare an intended CSV edit against its preimage without writing either file."""
import argparse
import csv
from itertools import zip_longest


def check(before, after, key, target, field, old, new, delimiter=","):
    if key == field or old == new or len(delimiter) != 1 or delimiter in '\r\n"':
        raise ValueError("expected one non-key change and a valid delimiter")
    with open(before, encoding="utf-8-sig", newline="") as a, open(
        after, encoding="utf-8-sig", newline=""
    ) as b:
        left, right = [csv.reader(f, delimiter=delimiter, strict=True) for f in (a, b)]
        header = next(left, [])
        if (header != next(right, []) or len(set(header)) != len(header)
                or any(not name.strip() for name in header)):
            raise ValueError("changed, blank or duplicate header")
        k, col = header.index(key), header.index(field)
        seen = set()
        for n, (source, candidate) in enumerate(zip_longest(left, right), 1):
            if source is None or candidate is None:
                raise ValueError("row count changed")
            if len(source) != len(header) or len(candidate) != len(header):
                raise ValueError(f"record {n}: invalid width")
            identity = source[k]
            if not identity.strip() or identity in seen:
                raise ValueError(f"record {n}: missing or duplicate key")
            seen.add(identity)
            if identity == target:
                if source[col] != old:
                    raise ValueError("stale value")
                source[col] = new
            if source != candidate:
                raise ValueError(f"record {n}: differs from the expected result")
        if target not in seen:
            raise ValueError("target absent")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before")
    parser.add_argument("after")
    for option in ("key", "id", "field", "old", "new"):
        parser.add_argument("--" + option, required=True)
    parser.add_argument("--delimiter", default=",")
    args = parser.parse_args()
    try:
        check(args.before, args.after, args.key, args.id, args.field,
              args.old, args.new, args.delimiter)
    except (ValueError, OSError, csv.Error) as error:
        parser.error(str(error))
    print("OK: one field changed")
