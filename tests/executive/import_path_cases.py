# SPDX-License-Identifier: MIT
"""Filesystem path handling for native and general-array imports."""

from pipeline_cases import GENERAL_HEADER


GENERAL_LAYOUT = GENERAL_HEADER.format(
    format="text", majority="row", fields="data", structure="scalar",
    types="float", dependency="positions", interleaving="record",
    positions="0, 0, 1, 1",
)
LONG_DIRECTORY = "/".join(("outer-" + "a" * 88, "middle-" + "b" * 88, "inner-" + "c" * 88))
NATIVE_VALUES = "object 1 class array type int rank 0 items 3 data follows\n2 4 8\nend\n"
RAW_VALUES = "7 11 19\n"
GENERAL_VALUES = "1 2 3\n4 5 6\n"


def mesh_fixture(terms):
    return (
        "object 1 class array type int rank 1 shape 1 items 1 data follows\n0\n"
        "object 2 class mesharray\n"
        + "term 1\n" * terms
        + "meshoffsets" + " 0" * terms + "\nend\n"
    )


IMPORT_PATH_CASES = [
    ("native mesh import accepts 50 terms and offsets",
     'mesh = Import("mesh.dx", format="dx"); result = Inquire(mesh,"items");',
     (1,), {"mesh.dx": mesh_fixture(50)}),
    ("native data references use a literal basename",
     'result = Import("dataset/values.dx", format="dx");',
     (7, 11, 19),
     {
         "dataset/values.dx": 'object 1 class array type int rank 0 items 3 '
                              'data file "!array values.dat",0\nend\n',
         "dataset/!array values.dat": RAW_VALUES,
     }),
    ("native object references use a literal basename",
     ' group = Import("dataset/root.dx", format="dx"); result = Select(group,"sample");',
     (2, 4, 8),
     {
         "dataset/root.dx": 'object 1 class group\n'
                            'member "sample" value file "!array objects.dx",1\nend\n',
         "dataset/!array objects.dx": NATIVE_VALUES,
     }),
    ("general array header file entries use literal filenames",
     ' f = Import("dataset/layout.general", format="general"); result = Extract(f);',
     (1, 2, 3, 4, 5, 6),
     {
         "dataset/layout.general": GENERAL_LAYOUT.replace("sample.dat", "!sample-data.dat"),
         "dataset/!sample-data.dat": GENERAL_VALUES,
     }),
    ("general array template paths are literal",
     ' f = Import("samples.dat", format="general template=!layout.general"); result = Extract(f);',
     (1, 2, 3, 4, 5, 6),
     {"!layout.general": GENERAL_LAYOUT, "samples.dat": GENERAL_VALUES}),
    ("general array import handles long parent paths",
     f' f = Import("{LONG_DIRECTORY}/layout.general", format="general"); result = Extract(f);',
     (1, 2, 3, 4, 5, 6),
     {
         f"{LONG_DIRECTORY}/layout.general": GENERAL_LAYOUT,
         f"{LONG_DIRECTORY}/sample.dat": GENERAL_VALUES,
     }),
    ("ImportSpreadsheet treats its filename as a literal path",
     ' f = ImportSpreadsheet("!station data.csv", ",", labelline=1); result = Extract(f,"value");',
     (5, 9), {"!station data.csv": "station,value\nwest,5\neast,9\n"}),
    ("native Import accepts an explicitly requested filter",
     'result = Import("!cat values.dx", format="dx");',
     (2, 4, 8), {"values.dx": NATIVE_VALUES}),
    ("general array Import accepts an explicit data filter with a template",
     ' f = Import("!cat sample.dat", format="general template=layout.general"); result = Extract(f);',
     (1, 2, 3, 4, 5, 6),
     {"layout.general": GENERAL_LAYOUT, "sample.dat": GENERAL_VALUES}),
    ("general array Import accepts an explicit layout filter",
     ' f = Import("!cat layout.general", format="general"); result = Extract(f);',
     (1, 2, 3, 4, 5, 6),
     {"layout.general": GENERAL_LAYOUT, "sample.dat": GENERAL_VALUES}),
]

IMPORT_PATH_ERRORS = [
    ("native mesh import rejects more than 50 terms",
     'result = Import("mesh.dx", format="dx");',
     r"Import.*mesh array cannot have more than 50 terms", {"mesh.dx": mesh_fixture(51)}),
    ("missing native data reference reports its filename",
     'result = Import("values.dx", format="dx");',
     r"Import.*!missing-values\.dat",
     {"values.dx": 'object 1 class array type int rank 0 items 3 '
                   'data file "!missing-values.dat",0\nend\n'}),
    ("missing general array companion reports its filename",
     'result = Import("layout.general", format="general");',
     r"Import.*!missing-values\.dat",
     {"layout.general": GENERAL_LAYOUT.replace("sample.dat", "!missing-values.dat")}),
]
