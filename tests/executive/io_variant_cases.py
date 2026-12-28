# SPDX-License-Identifier: MIT
"""Input layout, record selection, and diagnostics for headless file readers."""

import struct

from pipeline_cases import general_fixture


IO_VARIANT_CASES = []
IO_VARIANT_ERRORS = []

# Mix a scalar and a vector of different element widths, so the offsets and
# byte-swapping must change at the field boundary in every layout.
TEMPERATURE = (-7, 11, 257, 1024, 2048, 4096)
VELOCITY = ((1.5, -2.0), (3.25, -4.0), (5.5, -6.0),
            (7.25, -8.0), (9.5, -10.0), (11.25, -12.0))
VECTOR_VALUES = tuple(v for pair in VELOCITY for v in pair)


def mixed_general_fixture(layout, encoding, order):
    if layout == "field":
        records = tuple(("hff", (t, *v)) for t, v in zip(TEMPERATURE, VELOCITY))
    elif layout == "record-vector":
        records = (("6h", TEMPERATURE), ("12f", VECTOR_VALUES))
    else:
        raise ValueError(layout)
    if encoding == "ascii":
        data = "\n".join(" ".join(map(str, values)) for _, values in records) + "\n"
    else:
        data = b"".join(struct.pack(order + fmt, *values) for fmt, values in records)
    return general_fixture(
        data, format=encoding, fields="temperature, velocity",
        structure="scalar, 2-vector", types="short, float",
        dependency="positions, positions", interleaving=layout,
    )


for layout in ("field", "record-vector"):
    for encoding, order in (("ascii", ""), ("msb binary", ">"), ("lsb binary", "<")):
        for name, values in (("temperature", TEMPERATURE), ("velocity", VECTOR_VALUES)):
            IO_VARIANT_CASES.append((
                f"general import selects {name} from mixed {layout} {encoding} records",
                f'f = Import("sample.general","{name}","general"); result = Extract(f);',
                values, mixed_general_fixture(layout, encoding, order),
            ))


SERIES_HEADER = """file = values.dat
grid = 2 x 2
format = ascii
interleaving = field
header = lines 1
series = 4, 0.5, 1.25, separator = lines 1
field = values
structure = scalar
type = int
end
"""
SERIES_FILES = {"series.general": SERIES_HEADER,
                "values.dat": "samples\n1 2 3 4\nframe\n11 12 13 14\nframe\n"
                              "21 22 23 24\nframe\n31 32 33 34\n"}
for settings, positions, values in (
    ("", (0.5, 1.75, 3, 4.25), (31, 32, 33, 34)),
    (",start=1,end=3,delta=2", (1.75, 4.25), (31, 32, 33, 34)),
    (",start=0,end=2,delta=2", (0.5, 3), (21, 22, 23, 24)),
    (",start=1,end=2", (1.75, 3), (21, 22, 23, 24)),
):
    expression = f'f = Import("series.general",format="general"{settings});'
    IO_VARIANT_CASES += [
        (f"general series retains physical positions for {settings or 'the full range'}",
         expression + 'result = Inquire(f,"series positions");', positions, SERIES_FILES),
        (f"general series loads the last selected frame for {settings or 'the full range'}",
         expression + 'n = Inquire(f,"member count"); i = Compute("$0-1",n);'
         ' last = Select(f,i); result = Extract(last);', values, SERIES_FILES),
    ]


SHEET_ROWS = (("north", 11, 1.25), ("south", 23, -2.5), ("east", 37, 5.0), ("west", 53, 6.25))
for label, character, argument in (
    ("comma", ",", 'delimiter=","'),
    ("semicolon", ";", 'delimiter=";"'),
    ("tab", "\t", r'delimiter="\t"'),
    ("default whitespace", " ", ""),
):
    sheet = "\n".join(character.join(map(str, row)) for row in (("site", "count", "mass"), *SHEET_ROWS)) + "\n"
    prefix = 'f, labels = ImportSpreadsheet("samples.dat",labelline=1' + (
        "," + argument if argument else "") + ");"
    for column, expression, expected in (
        ("integer values", 'result = Extract(f,"count");', (11, 23, 37, 53)),
        ("floating values", 'result = Extract(f,"mass");', (1.25, -2.5, 5.0, 6.25)),
        ("row label", 'names = Extract(f,"site"); result = Select(names,2);', "east"),
        ("column label", 'result = Select(labels,2);', "mass"),
    ):
        IO_VARIANT_CASES.append((
            f"spreadsheet reads {column} with {label} separation", prefix + expression, expected,
            {"samples.dat": sheet},
        ))

SHEET = {"samples.csv": "site,count,mass\nnorth,11,1.25\nsouth,23,-2.5\neast,37,5.0\nwest,53,6.25\n"}
for args, values, count in (
    (",start=0,end=2,delta=2", (11, 37), 2),
    (",start=1,end=3,delta=2", (23, 53), 2),
    (",start=2", (37, 53), 2),
    (",end=1", (11, 23), 2),
    (",start=1,end=1", (23,), 1),
):
    IO_VARIANT_CASES.append((
        f"spreadsheet honors record selection {args[1:]}",
        f'f = ImportSpreadsheet("samples.csv",",",labelline=1{args}); result = Extract(f,"count");',
        values, SHEET,
    ))
    IO_VARIANT_CASES.append((
        f"spreadsheet builds a matching grid for {args[1:]}",
        f'f = ImportSpreadsheet("samples.csv",",",labelline=1{args}); result = Inquire(f,"positions counts");',
        (count,), SHEET,
    ))

IO_VARIANT_CASES += [
    ("spreadsheet reads just the requested subset of columns",
     'f = ImportSpreadsheet("samples.csv",",",labelline=1,columnname="mass");'
     ' a = Inquire(f,"has component","site"); b = Inquire(f,"has component","mass"); result = List(a,b);',
     (0, 1), SHEET),
    ("spreadsheet reports selected column labels in file order",
     'f, labels = ImportSpreadsheet("samples.csv",",",labelline=1,columnname={"mass" "site"});'
     ' result = Select(labels,0);', "site", SHEET),
    ("spreadsheet extracts a value from a two-dimensional numeric field",
     'f = ImportSpreadsheet("numeric.csv",",",labelline=1,format="2-d"); vals = Extract(f);'
     ' result = Select(vals,{0 5});', (11, 0.5),
     {"numeric.csv": "count,mass\n11,0.25\n23,0.75\n31,0.5\n"}),
]

for args, diagnostic in (
    ('delimiter="::"', "delimiter.*one character"),
    ("columnname={1 2}", "variable"),
    ('columnname="missing"', "missing not found"),
    ('format="table"', "format must be 1-d or 2-d"),
    ("format=1", "format must be 1-d or 2-d"),
    ("categorize={1 2}", "categorize which"),
    ("start=-1", "start"),
    ("end=-1", "end"),
    ("delta=-1", "delta"),
    ("start=3,end=1", "(start|end)"),
    ("headerlines=-1", "headerlines"),
    ("labelline=-1", "labelline"),
):
    IO_VARIANT_ERRORS.append((
        f"spreadsheet rejects {args}",
        f'result = ImportSpreadsheet("samples.csv",{args});',
        rf"ImportSpreadsheet.*{diagnostic}", SHEET,
    ))

for args, diagnostic in (
    ('format="unrecognized-format"', "file format"),
    ("format=3", "format"),
    ("variable={11 23}", "variable"),
    ('start="first"', "start"),
    ('end="last"', "end"),
    ('delta="next"', "delta"),
):
    IO_VARIANT_ERRORS.append((
        f"Import rejects {args} before opening the file",
        f'result = Import("series.general",{args});', rf"Import.*{diagnostic}", SERIES_FILES,
    ))

# Exercise dimension discovery and color conversion separately with a two-row
# raw image. Byte and float output have different storage and range contracts.
RAW = bytes((255, 64, 0, 0, 128, 255, 11, 22, 33, 44, 55, 66))
# RGB files store top-down rows, while DX image arrays start at the bottom.
IMAGE_ORDER = RAW[6:] + RAW[:6]
for dimensions, settings, files in (
    ("explicit size", "width=2,height=2,", {"raw.rgb": RAW}),
    ("size file", "", {"raw.rgb": RAW, "raw.size": "2x2\n"}),
):
    prefix = f'image = ReadImage("raw.rgb","rgb",{settings}'
    for color in ("byte", "float"):
        divisor = 255 if color == "float" else 1
        source = prefix + f'colortype="{color}");'
        IO_VARIANT_CASES += [
            (f"RGB {color} reader uses {dimensions} for a complete image",
             source + 'result = Inquire(image,"positions grid counts");', (2, 2), files),
            (f"RGB {color} reader preserves all channels with {dimensions}",
             source + 'result = Extract(image,"colors");', tuple(x / divisor for x in IMAGE_ORDER), files),
        ]

for args, diagnostic in (
    ("width=-2,height=2", "width"),
    ("width=2,height=-2", "height"),
    ('width="two",height=2', "width"),
    ("width=2,height=2,start=3,end=1", "(start|end)"),
    ('width=2,height=2,colortype="short"', "(colortype|color type)"),
):
    IO_VARIANT_ERRORS.append((
        f"RGB reader rejects {args}",
        f'result = ReadImage("raw.rgb","rgb",{args});', rf"ReadImage.*{diagnostic}", {"raw.rgb": RAW},
    ))
