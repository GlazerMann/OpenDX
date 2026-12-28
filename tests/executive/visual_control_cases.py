# SPDX-License-Identifier: MIT
"""Headless projection, light, and screen and image layout behavior."""

from advanced_cases import RECTANGLE


CAMERA = 'cam = Camera([0 0 0],[0 0 10],20,40,0.5,background="blue"); '
VISUAL_CONTROL_CASES = []
VISUAL_CONTROL_ERRORS = []

for name, setting, query, expected in (
    ("look-to vector", "to=[1 2 3]", "camera to", (1, 2, 3)),
    ("look-from vector", "from=[4 6 10]", "camera from", (4, 6, 10)),
    ("look-to object", "to=f", "camera to", (1, 3, 0)),
    ("look-from object", "from=f", "camera from", (1, 3, 0)),
    ("view width", "width=12.5", "camera width", (12.5,)),
    ("aspect ratio", "aspect=0.75", "camera aspect", (0.75,)),
    ("up vector", "up=[1 0 0]", "camera up", (1, 0, 0)),
    ("background vector", "background=[0.125 0.375 0.625]", "camera background", (0.125, 0.375, 0.625)),
):
    VISUAL_CONTROL_CASES.append((
        f"UpdateCamera accepts a new {name}",
        RECTANGLE + ' f = field; ' + CAMERA
        + f' changed = UpdateCamera(cam,{setting}); result = Inquire(changed,"{query}");',
        expected,
    ))

VISUAL_CONTROL_CASES.append((
    "UpdateCamera derives width from a field and the current aspect ratio",
    RECTANGLE + CAMERA + ' changed = UpdateCamera(cam,width=field);'
    ' width = Inquire(changed,"camera width");'
    ' result = Compute("$0/(2*1.01*sqrt(2*2+6*6))",width);', (1,),
))

# Classify each component with an explicit dead zone around zero.
DIRECTION_SIGNS = "[" + ",".join(f"($0.{axis}>0.01)-($0.{axis}<-0.01)" for axis in "xyz") + "]"
for direction, x, y, z in (
    ("front", 0, 0, 1),
    ("back", 0, 0, -1),
    ("left", -1, 0, 0),
    ("right", 1, 0, 0),
    ("bottom", 0, -1, 0),
    ("top", 0, 1, 0),
    ("diagonal", 1, 1, 1),
    ("off-front", 1, 1, 1),
    ("off-back", 1, 1, -1),
    ("off-right", 1, 1, 1),
    ("off-left", -1, 1, 1),
):
    VISUAL_CONTROL_CASES.append((
        f"AutoCamera places the camera on the expected sides for {direction}",
        f'cam = AutoCamera([2 3 4],"{direction}",width=12,up=[0 1 1]);'
        ' a = Inquire(cam,"camera from"); b = Inquire(cam,"camera to");'
        ' d = Compute("$0-$1",a,b);'
        f' result = Compute("{DIRECTION_SIGNS}",d);',
        (x, y, z),
    ))

for options, size in (
    ("scalefactor=0.5,currentcamera=cam", (20, 10)),
    ("scalefactor=2,currentcamera=cam", (80, 40)),
    ("finalres=60,currentcamera=cam", (60, 30)),
    ("scalefactor=2,finalres=100,currentcamera=cam", (80, 40)),
):
    VISUAL_CONTROL_CASES.append((
        f"ScaleScreen updates camera resolution with {options}",
        CAMERA + 'caption = Caption("sample");'
        + f' caption,changed = ScaleScreen(caption,{options});'
        ' w = Inquire(changed,"camera resolution");'
        ' a = Inquire(changed,"camera aspect"); h = Compute("$0*$1",w,a); result = List(w,h);',
        size,
    ))

for mode, light in (
    ("defaults", "Light()"),
    ("fixed direction with a named color", 'Light([1 0 1],"green",0)'),
    ("camera-relative direction", "Light([1 1 1],[0.2 0.7 0.4],1)"),
    ("direction derived from a camera", 'Light(cam,"white")'),
    ("named ambient light", 'AmbientLight("blue")'),
    ("ambient RGB intensity", "AmbientLight([0.125 0.25 0.5])"),
):
    VISUAL_CONTROL_CASES.append((
        f"Light constructs a light object using {mode}", CAMERA
        + f' source = {light}; result = Inquire(source,"is light");', (1,),
    ))

# Distinct camera resolutions create a deterministic mosaic from uneven images.
# Serialize the composite field to RGB to observe the actual raster dimensions.
# A corner pixel extends the raster where a padded bin has an unfilled edge.
IMAGE_GROUP = (
    'f = Construct([0 0],[1 1],[2 2],{0 0 0 0}); f = Color(f,"black");'
    ' cam = Camera(width=10,resolution=10,aspect=0.5,background="red"); a = Render(f,cam);'
    ' cam = Camera(width=10,resolution=12,aspect=0.5,background="green"); b = Render(f,cam);'
    ' cam = Camera(width=10,resolution=8,aspect=0.5,background="blue"); c = Render(f,cam);'
    ' group = Collect(a,b,c);'
)
for options, expected in (
    ("horizontal=3", (7, 37)),
    ("horizontal=1", (19, 13)),
    ("horizontal=2", (13, 25)),
    ("horizontal=3,compact=[1 0]", (6, 30)),
    ("horizontal=1,compact=[0 1]", (15, 12)),
    ("horizontal=3,size=[16 8]", (9, 49)),
):
    VISUAL_CONTROL_CASES.append((
        f"Arrange lays out unequal images with {options}", IMAGE_GROUP
        + f' mosaic = Arrange(group,{options}); WriteImage(mosaic,"mosaic","rgb");'
        ' im = ReadImage("mosaic","rgb"); result = Inquire(im,"positions grid counts");',
        expected,
    ))

for alignment, expected in (("[0 0]", (0, 0, 1)), ("[1 1]", (0, 0, 0))):
    VISUAL_CONTROL_CASES.append((
        f"Arrange places the lower-left pixel according to alignment {alignment}", IMAGE_GROUP
        + f' mosaic = Arrange(group,horizontal=2,size=[16 8],position={alignment});'
        ' WriteImage(mosaic,"mosaic","rgb"); im = ReadImage("mosaic","rgb",colortype="float");'
        ' pixels = Extract(im,"colors"); result = Select(pixels,0);', expected,
    ))

for arguments, message in (
    ("resolution=-1", "resolution"),
    ("aspect=0", "aspect"),
    ("width=-2", "width"),
    ("up=[0 0 0]", "up"),
    ("up=[1 0]", "up"),
    ('background="no-such-color"', "color"),
    ("perspective=1,angle=180", "angle"),
):
    VISUAL_CONTROL_ERRORS.append((
        f"Camera rejects {arguments}", f'result = Camera({arguments});', rf"Camera.*{message}",
    ))

VISUAL_CONTROL_ERRORS += [
    ("UpdateCamera requires a camera input", 'result = UpdateCamera(12);', r"UpdateCamera.*camera"),
    ("ScaleScreen requires a camera when final resolution is supplied",
     'caption = Caption("sample"); result = ScaleScreen(caption,finalres=90);',
     r"ScaleScreen.*current_camera"),
    ("ScaleScreen validates the final resolution type",
     CAMERA + 'caption = Caption("sample"); result = ScaleScreen(caption,finalres="big",currentcamera=cam);',
     r"ScaleScreen.*final_res"),
    ("ScaleScreen validates the scale factor type",
     'caption = Caption("sample"); result = ScaleScreen(caption,scalefactor="double");',
     r"ScaleScreen.*scale_factor"),
    ("ScaleScreen validates the camera type",
     'caption = Caption("sample"); result = ScaleScreen(caption,scalefactor=2,currentcamera=4);',
     r"ScaleScreen.*current_camera"),
    ("Light rejects a non-vector, non-camera direction", 'result = Light(3);', r"Light.*where"),
    ("Light rejects a vector color of the wrong shape",
     'result = Light([1 0 1],[1 1]);', r"Light.*color"),
    ("Light rejects a noninteger camera flag",
     'result = Light([1 0 1],"red","yes");', r"Light.*camera flag"),
    ("AmbientLight rejects a vector color of the wrong shape",
     'result = AmbientLight([1 1]);', r"AmbientLight.*color"),
    ("QuantizeImage rejects a palette below the lower bound",
     IMAGE_GROUP + ' result = QuantizeImage(a,7);', r"QuantizeImage.*between 8 and 256"),
    ("QuantizeImage rejects a palette above the upper bound",
     IMAGE_GROUP + ' result = QuantizeImage(a,257);', r"QuantizeImage.*between 8 and 256"),
]
