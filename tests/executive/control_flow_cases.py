# SPDX-License-Identifier: MIT
"""Executive routing and data-driven interactor branches without a GUI."""


CONTROL_FLOW_CASES = []
CONTROL_FLOW_ERRORS = []

# An integer-only mask reveals precisely which output ports received the object,
# including the cases where no output was selected.
for selector, bits in (
    ("0", (0, 0, 0, 0)),
    ("-1", (0, 0, 0, 0)),
    ("1", (1, 0, 0, 0)),
    ("2", (0, 1, 0, 0)),
    ("3", (0, 0, 1, 0)),
    ("4", (0, 0, 0, 1)),
    ("{1 3}", (1, 0, 1, 0)),
    ("{2 4}", (0, 1, 0, 1)),
    ("{1 1 4}", (1, 0, 0, 1)),
    ("{0 2 22}", (0, 1, 0, 0)),
):
    CONTROL_FLOW_CASES.append((
        f"Route selector {selector} enables the expected outputs",
        f'a,b,c,d = Route({selector}, 42);'
        ' na = Inquire(a,"is null"); nb = Inquire(b,"is null");'
        ' nc = Inquire(c,"is null"); nd = Inquire(d,"is null");'
        ' result = List(na,nb,nc,nd);',
        tuple(1 - bit for bit in bits),
    ))

for selector, expected in ((1, (7,)), (2, "blue"), (3, (3, 6))):
    CONTROL_FLOW_CASES.append((
        f"Switch preserves the selected object on port {selector}",
        f'result = Switch({selector}, 7, "blue", [3 6]);', expected,
    ))
for selector in (0, -1, 4):
    CONTROL_FLOW_CASES.append((
        f"Switch has null output for selector {selector}",
        f'x = Switch({selector}, 7, "blue", [3 6]); result = Inquire(x,"is null");', (1,),
    ))
for getter in ("Get", "GetGlobal", "GetLocal"):
    CONTROL_FLOW_CASES += [
        (f"{getter} uses the initial value without cached state",
         f'result, link = {getter}({{7 13 29}}, key="test");', (7, 13, 29)),
        (f"{getter} returns a null initial value",
         f'value, link = {getter}(); result = Inquire(value,"is null");', (1,)),
    ]

# A forced refresh uses the configured start instead of the current value.
# Use asymmetric bounds so the three starts cannot collapse to one result.
for module, bounds, current, starts, increment in (
    ("Integer", "min=-6,max=14", "11", ((-6,), (4,), (14,)), "2"),
    ("Scalar", "min=-1.5,max=4.5", "3.25", ((-1.5,), (1.5,), (4.5,)), "0.25"),
    ("Vector", "min=[-4.0 2],max=[6.0 14]", "[3.0 7]",
     ((-4, 2), (1, 8), (6, 14)), "0.5"),
):
    for start, expected in zip(("minimum", "midpoint", "maximum"), starts):
        CONTROL_FLOW_CASES.append((
            f"{module} refresh uses its {start} start value",
            f'result = {module}("n", value={current}, refresh=1, {bounds}, start="{start}");',
            expected,
        ))
    for method, delta in (("absolute", increment), ("relative", "0.25"), ("rounded", "0.25")):
        CONTROL_FLOW_CASES.append((
            f"{module} accepts {method} increments",
            f'result = {module}("n", {bounds}, method="{method}", delta={delta}, label="units",'
            ' start="maximum");', starts[2],
        ))
    for argument, diagnostic in (
        ('start="unknown"', r"start"),
        ('method="unknown"', r"method"),
        ("delta=-1", r"delta"),
        ('method="relative",delta=2', r"delta"),
        ("refresh=2", r"0 or 1"),
        ("label=17", r"label"),
    ):
        CONTROL_FLOW_ERRORS.append((
            f"{module} rejects {argument}",
            f'result = {module}("n", {bounds}, {argument});',
            rf"{module}.*{diagnostic}",
        ))

for module, bounds, current, middle, first, last in (
    ("IntegerList", "min=-6,max=14", "{0 4 8}", (4,), (-6,), (14,)),
    ("ScalarList", "min=-1.5,max=4.5", "{0.0 1.5 3.0}", (1.5,), (-1.5,), (4.5,)),
    ("VectorList", "min=[-4.0 2],max=[6.0 14]", "{[0.0 4] [1.0 8] [5.0 10]}",
     (1, 8), (-4, 2), (6, 14)),
):
    CONTROL_FLOW_CASES += [
        (f"{module} refresh builds two endpoint items",
         f'result = {module}("n", value={current}, {bounds}, refresh=1, nitems=2);',
         first + last),
        (f"{module} initializes a midpoint as well as the endpoints",
         f'result = {module}("n", {bounds}, nitems=3);', first + middle + last),
    ]
    CONTROL_FLOW_ERRORS.append((
        f"{module} rejects negative list size",
        f'result = {module}("n", {bounds}, nitems=-1);', rf"{module}.*(default|nitems)",
    ))

for enabled in (0, 1):
    for kind, on, off, expected_on, expected_off in (
        ("integer", "17", "-2", (17,), (-2,)),
        ("float", "1.25", "-0.5", (1.25,), (-0.5,)),
        ("vector", "[2 4]", "[6 8]", (2, 4), (6, 8)),
        ("string", '"active"', '"inactive"', "active", "inactive"),
    ):
        CONTROL_FLOW_CASES.append((
            f"Toggle selects the {kind} value when isset={enabled}",
            f'result = Toggle("t", isset={enabled}, setvalue={on}, unsetvalue={off}, label="status");',
            expected_on if enabled else expected_off,
        ))

CONTROL_FLOW_CASES += [
    ("Toggle uses its current value when no alternate values are supplied",
     'result = Toggle("t", currentval=17);', (17,)),
    ("Selector falls back to the first item on an unmatched name",
     'result = Selector("s", currentstring="missing", stringdata={"first" "last"}, valuelist={11 29});',
     (11,)),
    ("Selector derives values from a nonzero starting index",
     'result = Selector("s", currentstring="last", stringdata={"first" "middle" "last"}, valuelist=8);',
     (10,)),
    ("Selector returns the current pair without a data list",
     'value,result = Selector("s", currentstring="manual", currentvalue=19);', "manual"),
    ("Selector creates its default name without a data list",
     'value,result = Selector("s");', "on"),
    ("Selector fills unnamed group members with generated names",
     'g = Collect(11, 29); result,name = Selector("s", stringdata=g, valuelist={3 7});', (3,)),
    ("Selector culls empty labels and keeps values aligned",
     'result = Selector("s", stringdata={"" "last"}, valuelist={11 29}, cull=1);', (29,)),
    ("SelectorList returns selected values in data order",
     'result = SelectorList("s", currentstring={"blue" "red"},'
     ' stringdata={"red" "green" "blue"}, valuelist={11 23 47});', (11, 47)),
]
CONTROL_FLOW_ERRORS += [
    ("Toggle requires a string id", 'result = Toggle(3, currentval=4);', r"Toggle.*id"),
    ("Toggle rejects noninteger state",
     'result = Toggle("t", currentval=4, isset="yes");', r"Toggle.*toggle value is not integer"),
    ("Toggle requires a string label",
     'result = Toggle("t", currentval=4, label=5);', r"Toggle.*label"),
    ("Selector requires label data when values are supplied",
     'result = Selector("s", valuelist={11 29});', r"Selector.*stringlist must be specified"),
    ("Selector requires label data when cull is supplied",
     'result = Selector("s", cull=1);', r"Selector.*cull.*stringlist"),
    ("Selector rejects an invalid cull flag",
     'result = Selector("s", stringdata={"a" "b"}, cull=2);', r"Selector.*cull"),
    ("Selector requires a string label",
     'result = Selector("s", stringdata={"a" "b"}, label=3);', r"Selector.*label"),
]
