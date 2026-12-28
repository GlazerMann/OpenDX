# SPDX-License-Identifier: MIT
"""Check filename limits and continued lookup across long environment values."""

from advanced_cases import IMAGE, RECTANGLE
from pipeline_cases import COLORED


# A valid nested filename can be longer than one path component.
RESOURCE_PATH = "/".join(("resources-" + "a" * 60, "nested-" + "b" * 60))
LONG_ENTRY = "unused-" + "x" * 2300
LONG_INCLUDE_LIST = ":".join(f"unused{i}-" + "x" * 230 for i in range(20))

PATH_LENGTH_CASES = [
    ("DXCOLORS can open a long valid path", RECTANGLE +
     ' colored = Color(field,"customblue"); colors = Extract(colored,"colors");'
     ' result = Select(colors,0);',
     (0.25, 0.5, 0.75),
     {f"{RESOURCE_PATH}/colors.txt": "customblue 0.25 0.5 0.75\n"}, {},
     {"DXCOLORS": f"{RESOURCE_PATH}/colors.txt"}),
    ("ReadImage searches later DXDATA entries",
     ' im = ReadImage("sample","rgb",colortype="byte"); result = Extract(im,"colors");',
     (19, 83, 127),
     {"images/sample.size": "1x1\n", "images/sample.rgb": bytes((19, 83, 127))},
     {}, {"DXDATA": LONG_ENTRY + ":images"}),
    ("include searches the full DXINCLUDE list",
     'include "values.inc"\nresult = sample;',
     (39,),
     {"includes/values.inc": "sample = 39;\n"}, {},
     {"DXINCLUDE": LONG_INCLUDE_LIST + ":includes"}),
    ("include can fall back to DXMACROS after an oversized directory",
     'include "values.inc"\nresult = sample;',
     (17,),
     {"macros/values.inc": "sample = 17;\n"}, {},
     {"DXINCLUDE": "x" * 4150, "DXMACROS": "macros"}),
]

PATH_LENGTH_ERRORS = [
    ("ReadImage rejects a filename as long as its buffer",
     'result = ReadImage("' + "x" * 512 + '","rgb");',
     r"ReadImage.*(name|long)", {}, {}, {}),
    ("ReadImage checks room for the size suffix",
     'result = ReadImage("' + "x" * 508 + '","rgb");',
     r"ReadImage.*path is too long", {}, {}, {}),
    ("WriteImage checks room for its RGB size suffix", IMAGE +
     ' WriteImage(image,"' + "x" * 507 + '","rgb");',
     r"WriteImage.*file name too long", {}, {}, {}),
    ("VRML export checks room for the output extension", COLORED +
     ' Export(colored,"' + "x" * 253 + '","vrml");',
     r"Export.*VRML output filename is too long", {}, {}, {}),
    ("DXMESSAGES can open a long valid path",
     'result = ReadImage("' + "x" * 512 + '","rgb");',
     r"ReadImage.*Custom image name limit",
     {f"{RESOURCE_PATH}/messages": "#12210 Custom image name limit: %s\n"},
     {}, {"DXMESSAGES": f"{RESOURCE_PATH}/messages"}),
]
