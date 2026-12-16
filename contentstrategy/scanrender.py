"""Turn a list of report blocks into a Word document and a Markdown copy. Standard library only.

A block is one of: ("title", text), ("h2", text), ("p", text_or_parts), ("note", text), ("bullets", [text, ...]), ("table", headers, rows).
A part is text or a (text, url) link."""
from .docx_out import Doc


def _plain(parts):
    parts = parts if isinstance(parts, list) else [parts]
    return "".join(p[0] if isinstance(p, tuple) else p for p in parts)


def _md_inline(parts):
    parts = parts if isinstance(parts, list) else [parts]
    return "".join(f"[{p[0]}]({p[1]})" if isinstance(p, tuple) else p for p in parts)


def to_markdown(blocks):
    out = []
    for b in blocks:
        k = b[0]
        if k == "title":
            out += [f"# {b[1]}", ""]
        elif k == "h2":
            out += [f"## {b[1]}", ""]
        elif k == "p":
            out += [_md_inline(b[1]), ""]
        elif k == "note":
            out += [f"*{b[1]}*", ""]
        elif k == "bullets":
            out += [f"- {_md_inline(x)}" for x in b[1]] + [""]
        elif k == "table":
            out.append("| " + " | ".join(b[1]) + " |")
            out.append("|" + "---|" * len(b[1]))
            for r in b[2]:
                out.append("| " + " | ".join(_md_inline(c).replace("|", "/").replace("\n", " ") for c in r) + " |")
            out.append("")
    return "\n".join(out)


def to_docx(blocks, path):
    d = Doc()
    for b in blocks:
        k = b[0]
        if k == "title":
            d.heading(b[1], 1)
        elif k == "h2":
            d.heading(b[1], 2)
        elif k == "p":
            d.para(b[1])
        elif k == "note":
            d.para(b[1], italic=True)
        elif k == "bullets":
            for x in b[1]:
                d.para(["•  "] + (x if isinstance(x, list) else [x]))
        elif k == "table":
            d.table(b[1], b[2])
    d.save(path)
