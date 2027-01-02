"""Prevent reintroducing unbounded C string concatenation in production code."""
from pathlib import Path
import re

root = Path(__file__).resolve().parents[2]
suffixes = {".c", ".C", ".cc", ".cpp", ".cxx", ".h", ".H", ".hpp", ".inl", ".l", ".y"}
# Mask comments and ordinary C/C++ literals without losing line numbers.
tokens = re.compile(r'/\*.*?\*/|//[^\n]*|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'', re.S)
violations = []
for folder in ("src", "include", "dxsamples"):
    for path in sorted((root / folder).rglob("*")):
        if not path.is_file() or path.suffix not in suffixes:
            continue
        source = path.read_text(encoding="utf-8", errors="replace")
        masked = tokens.sub(lambda m: re.sub(r"[^\n]", " ", m[0]), source)
        for match in re.finditer(r"\bstrcat\s*\(", masked):
            line = masked.count("\n", 0, match.start()) + 1
            violations.append(f"{path.relative_to(root)}:{line}")
assert not violations, "Use capacity-aware string construction:\n" + "\n".join(violations)
