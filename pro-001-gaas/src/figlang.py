"""Figure language switch."""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

from matplotlib.text import Text

LANG = os.environ.get("FIG_LANG", "es")
COLLECT = os.environ.get("FIG_COLLECT", "")
_DICT_PATH = Path(__file__).with_name("figlang_en.json")
_DICT: dict | None = None


def figdir(root: Path) -> Path:
    d = root / "reports" / "latex" / ("figs_en" if LANG == "en" else "figs")
    d.mkdir(parents=True, exist_ok=True)
    return d


def _numbers_en(s: str) -> str:
    s = re.sub(r"(\d)\.(\d{3})(?!\d)", r"\1§\2", s)
    s = re.sub(r"(\d),(\d)", r"\1.\2", s)
    return s.replace("§", ",")


def _tr(s: str) -> str:
    global _DICT
    if _DICT is None:
        _DICT = json.loads(_DICT_PATH.read_text(encoding="utf-8"))
    if s in _DICT:
        return _DICT[s]
    out = s
    for es, en in sorted(_DICT.get("__fragments__", {}).items(), key=lambda kv: -len(kv[0])):
        out = out.replace(es, en)
    return _numbers_en(out)


def localize(fig) -> None:
    if LANG != "en" and not COLLECT:
        return
    fig.canvas.draw()
    texts = [t for t in fig.findobj(Text) if t.get_text().strip()]
    if COLLECT:
        with open(COLLECT, "a", encoding="utf-8") as f:
            for t in texts:
                f.write(json.dumps(t.get_text(), ensure_ascii=False) + "\n")
        return
    for ax in fig.axes:
        xlim, ylim = ax.get_xlim(), ax.get_ylim()
        for axis, setter, getter in ((ax.xaxis, ax.set_xticks, ax.get_xticklabels), (ax.yaxis, ax.set_yticks, ax.get_yticklabels)):
            labels = getter()
            if not labels:
                continue
            old = [l.get_text() for l in labels]
            new = [_tr(t) for t in old]
            ticks = axis.get_ticklocs()
            if new != old and len(new) == len(ticks):
                setter(ticks, new)
        ax.set_xlim(xlim); ax.set_ylim(ylim)
    for t in fig.findobj(Text):
        s = t.get_text()
        if s.strip():
            t.set_text(_tr(s))
