# SPDX-License-Identifier: MIT
"""Check filename limits and continued lookup across long environment values."""

from advanced_cases import IMAGE, RECTANGLE
from pipeline_cases import COLORED


# A valid nested filename can be longer than one path component.
RESOURCE_PATH = "/".join(("resources-" + "a" * 60, "nested-" + "b" * 60))
LONG_ENTRY = "unused-" + "x" * 2300
# With the separator and "frame.size", this directory yields a 511-byte filename.
IMAGE_DIRECTORY = "/".join(("a" * 170, "b" * 170, "c" * 158))
SUFFIX_OVERFLOW_DIRECTORY = IMAGE_DIRECTORY + "x" * 5
# A little-endian, uncompressed 1 x 1 RGB TIFF with pixels (13, 29, 53).
TIFF_PIXEL = bytes.fromhex(
    "49492a00080000000a00000104000100000001000000010104000100000001000000"
    "020103000300000086000000030103000100000001000000060103000100000002"
    "00000011010400010000008c000000150103000100000003000000160104000100"
    "0000010000001701040001000000030000001c0103000100000001000000000000"
    "000800080008000d1d35"
)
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
    ("ReadImage finds a 511-byte sidecar path via DXDATA",
     ' im = ReadImage("frame","rgb",colortype="byte"); result = Extract(im,"colors");',
     (7, 31, 127),
     {f"{IMAGE_DIRECTORY}/frame.size": "1x1\n",
      f"{IMAGE_DIRECTORY}/frame.rgb": bytes((7, 31, 127))},
     {}, {"DXDATA": SUFFIX_OVERFLOW_DIRECTORY + ":" + IMAGE_DIRECTORY}),
    ("ReadImage accounts for the RGB suffix when searching without a size file",
     ' im = ReadImage("frame","rgb",width=1,height=1,colortype="byte");'
     ' result = Extract(im,"colors");',
     (23, 67, 199),
     {"pixels/frame.rgb": bytes((23, 67, 199))}, {},
     {"DXDATA": SUFFIX_OVERFLOW_DIRECTORY + ":pixels"}),
    ("ReadImage accepts a 511-byte RGB filename when no size file is needed",
     f' im = ReadImage("{IMAGE_DIRECTORY}/imagex","rgb",width=1,height=1,colortype="byte");'
     ' result = Extract(im,"colors");',
     (2, 93, 169), {f"{IMAGE_DIRECTORY}/imagex.rgb": bytes((2, 93, 169))}),
    ("ReadImage stops numbered TIFF discovery at the pathname limit",
     ' im = ReadImage("img","tiff",start=9,colortype="byte"); result = Extract(im,"colors");',
     (13, 29, 53), {f"{IMAGE_DIRECTORY}/img.9.tiff": TIFF_PIXEL},
     {}, {"DXDATA": IMAGE_DIRECTORY}),
    ("ReadImage recognizes an extension only when preceded by a dot",
     ' im = ReadImage("rgb","rgb",width=1,height=1,colortype="byte");'
     ' result = Extract(im,"colors");',
     (13, 29, 53), {"rgb.rgb": bytes((13, 29, 53))}),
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
