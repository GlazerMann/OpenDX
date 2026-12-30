# SPDX-License-Identifier: MIT
"""Import and export every storage type, byte order and data layout."""

import struct

# DX type name, struct code and three values that do not survive a wrong width,
# signedness or byte order.
TYPES = (
    ("signed byte", "b", (-7, 0, 112)),
    ("unsigned byte", "B", (1, 128, 250)),
    ("short", "h", (-1234, 258, 23456)),
    ("unsigned short", "H", (258, 1234, 50000)),
    ("int", "i", (-123456, 258, 16909060)),
    ("unsigned int", "I", (258, 16909060, 3000000)),
    ("float", "f", (-2.5, 0.125, 12.75)),
    ("double", "d", (-2.5, 0.125, 12.75)),
)

FILE_FORMAT_CASES = []


def text(values):
    return " ".join(str(v) for v in values)


def field_file(array):
    return f'''{array}
attribute "dep" string "positions"
object "positions" class regulararray count 3
origin 0
delta 1
object "field" class field
component "positions" value "positions"
component "data" value "data"
end
'''


READ = 'field = Import("in.dx", format="dx"); result = Extract(field);'

for datatype, code, values in TYPES:
    for order, mark in (("msb", ">"), ("lsb", "<")):
        packed = struct.pack(f"{mark}3{code}", *values)
        header = f'object "data" class array type {datatype} rank 0 items 3 {order} binary'
        # A separate binary file, preceded by bytes that the offset must skip.
        FILE_FORMAT_CASES.append((
            f"import {order} {datatype} data from an external file", READ, values,
            {"in.dx": field_file(f"{header} data file in.bin,5"), "in.bin": b"#####" + packed},
        ))
    FILE_FORMAT_CASES.append((
        f"import text {datatype} data", READ, values,
        {"in.dx": field_file(
            f'object "data" class array type {datatype} rank 0 items 3 data follows\n{text(values)}')},
    ))

    # Export in each layout and read the result back.
    for layout in ("dx", "dx ascii", "dx msb binary", "dx lsb binary", "dx text follows",
                   "dx binary follows"):
        FILE_FORMAT_CASES.append((
            f"round trip {datatype} data through {layout} export",
            'field = Import("in.dx", format="dx");'
            f' Export(field, "copy.dx", "{layout}"); copy = Import("copy.dx", format="dx");'
            ' result = Extract(copy);',
            values,
            {"in.dx": field_file(
                f'object "data" class array type {datatype} rank 0 items 3 data follows\n{text(values)}')},
        ))

# The general importer reads the same values from plain tables.
GENERAL_NAMES = {"signed byte": "signed byte", "unsigned byte": "unsigned byte",
                 "short": "short", "unsigned short": "unsigned short", "int": "int",
                 "unsigned int": "unsigned int", "float": "float", "double": "double"}


def general_header(datatype, encoding="ascii", majority="row", extra=""):
    return f'''file = in.dat
grid = 2 x 3
format = {encoding}
interleaving = field
majority = {majority}
field = value
structure = scalar
type = {datatype}
{extra}dependency = positions
positions = regular, regular, 0, 1, 0, 1
end
'''


IMPORT_GENERAL = 'field = Import("in.general", format="general"); result = Extract(field);'

for datatype, code, values in TYPES:
    six = values + values[::-1]
    name = GENERAL_NAMES[datatype]
    FILE_FORMAT_CASES.append((
        f"general import of text {datatype} values", IMPORT_GENERAL, six,
        {"in.general": general_header(name), "in.dat": text(six) + "\n"},
    ))
    for order, mark in (("msb", ">"), ("lsb", "<")):
        FILE_FORMAT_CASES.append((
            f"general import of {order} {datatype} values", IMPORT_GENERAL, six,
            {"in.general": general_header(name, f"{order} binary"),
             "in.dat": struct.pack(f"{mark}6{code}", *six)},
        ))

FILE_FORMAT_CASES += [
    ("general import of column-major values", IMPORT_GENERAL, (1, 3, 5, 2, 4, 6),
     {"in.general": general_header("int", majority="column"), "in.dat": "1 2 3 4 5 6\n"}),
    ("general import skips header bytes", IMPORT_GENERAL, (1, 2, 3, 4, 5, 6),
     {"in.general": general_header("int", extra="header = bytes 7\n"),
      "in.dat": "ignored1 2 3 4 5 6\n"}),
    ("general import skips header lines", IMPORT_GENERAL, (1, 2, 3, 4, 5, 6),
     {"in.general": general_header("int", extra="header = lines 2\n"),
      "in.dat": "title\nunits\n1 2 3 4 5 6\n"}),
    ("general import skips header text through a marker", IMPORT_GENERAL, (1, 2, 3, 4, 5, 6),
     {"in.general": general_header("int", extra='header = marker "BEGIN\\n"\n'),
      "in.dat": "title\nBEGIN\n1 2 3 4 5 6\n"}),
]


# Exercise native layouts for non-scalar arrays with an independently
# specified shape and values. Three items match the fixture's positions.
SHAPED_ARRAYS = (
    ("vector", 1, (2,), (1, -2, 3, -4, 5, -6)),
    ("tensor", 2, (2, 2), (1, -2, 3, -4, 5, -6, 7, -8, 9, -10, 11, -12)),
)
for label, rank, shape, data in SHAPED_ARRAYS:
    for datatype, code in (("int", "i"), ("float", "f"), ("double", "d")):
        dims = " ".join(map(str, shape))
        prefix = f'object "data" class array type {datatype} rank {rank} shape {dims} items 3'
        fixture = {"in.dx": field_file(f"{prefix} data follows\n{text(data)}")}
        FILE_FORMAT_CASES += [
            (f"shape coverage: import text {datatype} {label} values",
             READ, data, fixture),
            (f"shape coverage: import text {datatype} {label} rank",
             'field = Import("in.dx",format="dx"); a = Extract(field); result = Inquire(a,"rank");',
             (rank,), fixture),
            (f"shape coverage: import text {datatype} {label} shape",
             'field = Import("in.dx",format="dx"); a = Extract(field); result = Inquire(a,"shape");',
             shape, fixture),
        ]
        for order, mark in (("msb", ">"), ("lsb", "<")):
            packed = struct.pack(f"{mark}{len(data)}{code}", *data)
            FILE_FORMAT_CASES.append((
                f"shape coverage: import external {order} {datatype} {label} values",
                READ, data,
                {"in.dx": field_file(f"{prefix} {order} binary data file in.bin,3"),
                 "in.bin": b"DX!" + packed},
            ))
        for layout in ("dx text follows", "dx msb binary", "dx lsb binary follows"):
            transfer = (
                'field = Import("in.dx",format="dx");'
                f' Export(field,"copy.dx","{layout}");'
                ' copy = Import("copy.dx",format="dx"); a = Extract(copy);'
            )
            FILE_FORMAT_CASES += [
                (f"shape coverage: round trip {datatype} {label} values via {layout}",
                 transfer + " result = a;", data, fixture),
                (f"shape coverage: round trip {datatype} {label} shape via {layout}",
                 transfer + ' result = Inquire(a,"shape");', shape, fixture),
            ]
