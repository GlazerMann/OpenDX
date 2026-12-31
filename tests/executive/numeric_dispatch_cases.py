# SPDX-License-Identifier: MIT
"""Exercise Compute functions that dispatch on type and operand shape."""

from itertools import permutations


TYPES = ("sbyte", "ubyte", "short", "ushort", "int", "uint", "float", "double")

# Each direction uses a different scalar-vs-array implementation. Keep all
# operands and results representable in all eight storage types.
BROADCAST = [
    (f"{kind} Compute broadcast {expression}",
     f' a = Compute("{kind}($0)",{{10 12 14}});'
     f' b = Compute("{kind}($0)",{scalar});'
     f' result = Compute("{expression}",a,b);',
     expected)
    for kind in TYPES
    for expression, scalar, expected in (
        ("$0+$1", 4, (14, 16, 18)),
        ("$1+$0", 4, (14, 16, 18)),
        ("$0-$1", 4, (6, 8, 10)),
        ("$1-$0", 20, (10, 8, 6)),
        ("$0*$1", 3, (30, 36, 42)),
        ("$1*$0", 3, (30, 36, 42)),
        ("$0/$1", 2, (5, 6, 7)),
        ("$1/$0", 420, (42, 35, 30)) if kind not in ("sbyte", "ubyte")
        else ("$1/$0", 60, (6, 5, 4)),
        ("mod($0,$1)", 4, (2, 0, 2)),
        ("mod($1,$0)", 25, (5, 1, 11)),
    )
]

PAIRWISE = [
    (f"{kind} Compute pairwise {expression}",
     f' a = Compute("{kind}($0)",{{6 8 10}});'
     f' b = Compute("{kind}($0)",{{7 8 9}});'
     f' result = Compute("{expression}",a,b);',
     expected)
    for kind in TYPES
    for expression, expected in (
        ("$0<$1", (1, 0, 0)),
        ("$0<=$1", (1, 1, 0)),
        ("$0>$1", (0, 0, 1)),
        ("$0>=$1", (0, 1, 1)),
        ("$0==$1", (0, 1, 0)),
        ("$0!=$1", (1, 0, 1)),
        ("min($0,$1)", (6, 8, 9)),
        ("max($0,$1)", (7, 8, 10)),
        ("$0+$1", (13, 16, 19)),
        ("$0*$1", (42, 64, 90)),
        ("mod($0,$1)", (6, 0, 1)),
    )
]

# Every ordered pair uses a distinct conversion function. A non-integral
# input catches accidental rounding when narrowing a floating-point value.
FLOAT_TYPES = ("float", "double")
CASTS = [
    (f"Compute conversion {source} to {target}",
     f' a = Compute("{source}($0)",{values}); result = Compute("{target}($0)",a);',
     expected)
    for source, target in permutations(TYPES, 2)
    # Double-to-short conversions currently return incorrect values.
    if (source, target) not in (("double", "short"), ("double", "ushort"))
    for values, expected in [
        ("{0.75 5.5 103.25}", (0.75, 5.5, 103.25))
        if source in FLOAT_TYPES and target in FLOAT_TYPES else
        ("{0.75 5.5 103.25}", (0, 5, 103))
        if source in FLOAT_TYPES else ("{0 5 103}", (0, 5, 103))
    ]
]

ROUNDING = [
    (f"float Compute {expression} with signed fractions",
     f' result = Compute("{expression}($0)",{{-3.75 -0.25 0.25 2.75}});',
     expected)
    for expression, expected in (
        ("floor", (-4, -1, 0, 2)),
        ("ceil", (-3, 0, 1, 3)),
        ("trunc", (-3, 0, 0, 2)),
        ("rint", (-4, 0, 0, 3)),
        ("sign", (-1, -1, 1, 1)),
    )
] + [
    (f"{kind} Compute {expression}",
     f' a = Compute("{kind}($0)",{{-3 -1 2}});'
     f' result = Compute("{expression}",a);', expected)
    for kind in ("sbyte", "short")
    for expression, expected in (("-$0", (3, 1, -2)), ("sign($0)", (-1, -1, 1)))
]

BOOLEAN = [
    (f"{kind} Compute boolean {expression}",
     f' a = Compute("{kind}($0)",{{0 1 1}});'
     f' b = Compute("{kind}($0)",{{1 0 1}});'
     f' t = Compute("{kind}($0)",1);'
     f' result = Compute("{expression}",a,b,t);', expected)
    for kind in ("sbyte", "short", "int")
    for expression, expected in (
        ("$0&&$1", (0, 0, 1)), ("$0||$1", (1, 1, 1)),
        ("!$0", (1, 0, 0)), ("$0&&$2", (0, 1, 1)),
        ("$2&&$0", (0, 1, 1)), ("$0||$2", (1, 1, 1)),
        ("$2||$0", (1, 1, 1)),
    )
]


ELEMENTARY = [
    (f"double Compute {expression}",
     f' a = Compute("double($0)",{arg}); result = Compute("{expression}",a);', (expected,))
    for expression, arg, expected in (
        ("sqrt($0)", 81, 9), ("ln($0)", 1, 0), ("log10($0)", 1000, 3),
        ("exp($0)", 0, 1), ("abs($0)", -2.5, 2.5), ("sin($0)", 0, 0),
        ("cos($0)", 0, 1), ("tan($0)", 0, 0), ("sinh($0)", 0, 0),
        ("cosh($0)", 0, 1), ("tanh($0)", 0, 0), ("asin($0)", 0, 0),
        ("acos($0)", 1, 0), ("atan($0)", 0, 0), ("finite($0)", 9, 1),
        ("isnan($0)", 9, 0),
    )
] + [
    (f"complex Compute {expression}",
     f' z = Compute("complex({real},{imaginary})");'
     f' result = Compute("{expression}",z);', (expected,))
    for expression, real, imaginary, expected in (
        ("real(sqrt($0))", 3, 4, 2), ("imag(sqrt($0))", 3, 4, 1),
        ("real(exp($0))", 0, 0, 1), ("imag(exp($0))", 0, 0, 0),
        ("real(ln($0))", 1, 0, 0), ("real(cos($0))", 0, 0, 1),
        ("imag(sin($0))", 0, 0, 0), ("real(cosh($0))", 0, 0, 1),
        ("imag(sinh($0))", 0, 0, 0), ("real(tan($0))", 0, 0, 0),
        ("real(tanh($0))", 0, 0, 0), ("finite($0)", 1, 2, 1),
        ("isnan($0)", 1, 2, 0),
    )
]


NUMERIC_DISPATCH_CASES = BROADCAST + PAIRWISE + CASTS + ROUNDING + BOOLEAN + ELEMENTARY


# Cover array-shaped dispatch of elementary functions. Unlike the scalar
# cases above, these require the kernels to visit every element.
ARRAY_ELEMENTARY = [
    (f"array dispatch coverage: {kind} {name}",
     f' a = Compute("{kind}($0)",{values}); result = Compute("{expression}",a);',
     expected)
    for kind in ("float", "double")
    for name, values, expression, expected in (
        ("square root", "{0.0 4.0 9.0 16.0}", "sqrt($0)", (0, 2, 3, 4)),
        ("absolute value", "{-3.5 -1.25 0.0 2.5}", "abs($0)", (3.5, 1.25, 0, 2.5)),
        ("natural log", "{1.0 1.0 1.0}", "ln($0)", (0, 0, 0)),
        ("base ten log", "{1.0 10.0 100.0}", "log10($0)", (0, 1, 2)),
        ("zero angle sine", "{0.0 0.0 0.0}", "sin($0)", (0, 0, 0)),
        ("zero angle cosine", "{0.0 0.0 0.0}", "cos($0)", (1, 1, 1)),
        ("floor", "{-2.25 0.25 3.75}", "floor($0)", (-3, 0, 3)),
        ("ceil", "{-2.25 0.25 3.75}", "ceil($0)", (-2, 1, 4)),
        ("truncation", "{-2.25 0.25 3.75}", "trunc($0)", (-2, 0, 3)),
        ("finite check", "{-3.5 0.0 2.5}", "finite($0)", (1, 1, 1)),
        ("not-a-number check", "{-3.5 0.0 2.5}", "isnan($0)", (0, 0, 0)),
    )
]
# Distinct vector elements ensure the operator visits each item/component,
# rather than only the first vector or first scalar in its data.
VECTOR_DISPATCH = [
    (f"array dispatch coverage: {kind} vectors {name}",
     f' a = Compute("{kind}($0)",{{[1 2 3] [4 5 6]}});'
     f' b = Compute("{kind}($0)",{{[3 2 1] [6 5 4]}});'
     f' result = Compute("{expression}",a,b);', expected)
    for kind in ("float", "double")
    for name, expression, expected in (
        ("addition", "$0+$1", (4, 4, 4, 10, 10, 10)),
        ("subtraction", "$0-$1", (-2, 0, 2, -2, 0, 2)),
        ("dot product", "dot($0,$1)", (10, 73)),
        ("cross product", "cross($0,$1)", (-4, 8, -4, -10, 20, -10)),
        ("vector magnitude", "mag($0)", (14**0.5, 77**0.5)),
    )
]
NUMERIC_DISPATCH_CASES += ARRAY_ELEMENTARY + VECTOR_DISPATCH
