"""Read the distributed CSV as bytes and report its data-row digest."""
import csv
import hashlib
import sys

stream = sys.stdin.buffer
header = b'k,n0,h,r,baseline,first_rule,s,cycles\n'
if stream.readline() != header:
    raise ValueError("unexpected CSV header")

digest = hashlib.sha256()
total = 0
found_example = False
for line in stream:
    if not line.endswith(b'\n') or b'\r' in line:
        raise ValueError("expected LF termination")
    row, = csv.reader([line.decode('ascii')], strict=True)
    if len(row) != 8:
        raise ValueError(f"wrong column count on data row {total+1}")
    if row[:2] == ['25', '33']:
        if row[2:] != ['24', '9', 'L(1,2)', 'L(1,2)', '19', '1']:
            raise ValueError("incorrectly decoded example")
        found_example = True
    digest.update(line)
    total += 1

if not found_example:
    raise ValueError("missing example")
print('verified prefixes', total, 'row sha256', digest.hexdigest())
