# SPDX-License-Identifier: MIT
"""Check signed and unsigned byte data independently of the host byte typedef."""

import struct

SIGNED = (-128, -127, -1, 0, 1, 126, 127)
UNSIGNED = (0, 1, 126, 127, 128, 254, 255)
READ = 'field = Import("bytes.dx", format="dx"); data = Extract(field);'
SIGNED_BYTE_CASES = []


def field_file(array, n):
    return f'''{array}
attribute "dep" string "positions"
object "positions" class regulararray count {n}
origin 0
delta 1
object "field" class field
component "positions" value "positions"
component "data" value "data"
end
'''


for datatype, code, values in (("signed byte", "b", SIGNED),
                               ("unsigned byte", "B", UNSIGNED)):
    # Echo prints six significant digits. Subtract an exactly representable
    # integer from the mean before printing, preserving the absolute error
    # and the test runner's existing tolerance without display rounding.
    expected_mean = sum(values) / len(values)
    mean_offset = int(expected_mean)
    header = f'object "data" class array type {datatype} rank 0 items {len(values)}'
    text = field_file(header + " data follows\n" + " ".join(map(str, values)), len(values))
    binary = field_file(header + " lsb binary data file bytes.bin,0", len(values))
    for encoding, files in (
        ("ASCII", {"bytes.dx": text}),
        ("binary", {"bytes.dx": binary, "bytes.bin": struct.pack(code * len(values), *values)}),
    ):
        for label, operation, expected in (
            ("Echo", "result = data;", values),
            ("float widening", 'result = Compute("float($0)",data);', values),
            ("double widening", 'result = Compute("double($0)",data);', values),
            ("statistics", 'mean, sd, var, lo, hi = Statistics(data);'
             f' centered = Compute("$0-$1",mean,{mean_offset}); result = List(lo,hi,centered);',
             (min(values), max(values), expected_mean - mean_offset)),
            ("sort", "result = Sort(data);", tuple(sorted(values))),
        ):
            SIGNED_BYTE_CASES.append(
                (f"byte signedness {datatype} {encoding} {label}", READ + operation, expected, files))
        for layout in ("dx ascii", "dx lsb binary"):
            SIGNED_BYTE_CASES.append(
                (f"byte signedness {datatype} {encoding} round trip {layout}",
                 READ + f' Export(field,"copy.dx","{layout}"); copy = Import("copy.dx",format="dx");'
                 ' result = Extract(copy);', values, files))

SIGNED_BYTE_CASES.append((
    "byte signedness signed histogram", READ + 'hist = Histogram(data,2,-128,128); result = Extract(hist);',
    (3, 4), {"bytes.dx": field_file(
        'object "data" class array type signed byte rank 0 items 7 data follows\n'
        + " ".join(map(str, SIGNED)), 7)},
))

# Existing convolution paths clamp to the storage type. Verify that both
# input reads and the final signed/unsigned boundary clamp stay correct.
for kind, values, expected in (
    ("sbyte", SIGNED, (-128, -128, -2, 0, 2, 127, 127)),
    ("ubyte", UNSIGNED, (0, 2, 252, 254, 255, 255, 255)),
):
    literal = "{" + " ".join(map(str, values)) + "}"
    SIGNED_BYTE_CASES.append((
        f"byte signedness {kind} convolution clamps both ends",
        f'field = Construct([0],[1],[7],{literal}); typed = Compute("{kind}($0)",field);'
        ' out = Filter(typed,[0 2 0]); result = Extract(out);',
        expected,
    ))
