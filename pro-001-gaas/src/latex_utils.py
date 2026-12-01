"""Small LaTeX helpers shared by the document generators."""
from __future__ import annotations

import re

_INLINE_MATH = re.compile(r"(?<!\\)\$(.+?)(?<!\\)\$", re.S)
_DEC_COMMA = re.compile(r"(\d),(\d)")


def math_commas(tex: str) -> str:
    """Inside inline math a decimal comma must be braced ($p=0,65$ -> $p=0{,}65$)."""
    return _INLINE_MATH.sub(lambda m: "$" + _DEC_COMMA.sub(r"\1{,}\2", m.group(1)) + "$", tex)
