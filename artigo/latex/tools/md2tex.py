"""Convert the Markdown manuscript, Supporting Information and response letter to LaTeX.

Usage: PANDOC=/path/to/pandoc python md2tex.py
Writes body fragments to artigo/latex/generated/ (main_body.tex, si_body.tex, response_body.tex);
the hand-edited wrappers main.tex, supplementary.tex and response.tex \\input them.
Citations "(Author et al., 2020)" and "Author (2020)" become natbib commands using
tools/citekeys.json, written by refs2bib.py.
"""
import json
import os
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # artigo/
LATEX = ROOT / "latex"
GEN = LATEX / "generated"
PANDOC = os.environ.get("PANDOC", "pandoc")

LABELS = json.loads((LATEX / "tools" / "citekeys.json").read_text())
_lab = sorted(LABELS, key=len, reverse=True)
LAB_RE = "|".join(re.escape(l) for l in _lab)
YEARS = r"\d{4}(?:, \d{4})*"


def keys_for(label, years):
    pool = dict(LABELS[label])
    out = []
    for y in years.split(", "):
        if y not in pool:
            raise KeyError(f"{label} {y}")
        out.append(pool[y])
    return ",".join(out)


def convert_citations(text):
    # Narrative: "Holdridge (1967)" / "Lugo et al. (1999)" / "Derguy et al. (2019, Tables 1 ..."
    def narr(m):
        lab, yrs, nxt = m.group(1), m.group(2), m.group(3)
        k = keys_for(lab, yrs)
        if nxt == ")":
            return f"\\citet{{{k}}}"
        return f"\\citeauthor{{{k.split(',')[0]}}} (\\citeyear{{{k}}}{nxt}"
    text = re.sub(rf"(?<![\w\\])({LAB_RE}) \(({YEARS})([),;])", narr, text)

    # Parenthetical parts: "Hawkins et al., 2020" inside any bracket
    def par(m):
        return f"\\citealp{{{keys_for(m.group(1), m.group(2))}}}"
    text = re.sub(rf"(?<![\w\\{{])({LAB_RE}), ({YEARS})(?!\d)", par, text)

    # a bracket holding only citations -> one \citep
    def merge(m):
        keys = re.findall(r"\\citealp\{([^}]+)\}", m.group(1))
        return f"\\citep{{{','.join(keys)}}}"
    text = re.sub(r"\((\\citealp\{[^}]+\}(?:; \\citealp\{[^}]+\})*)\)", merge, text)
    return text


def pandoc(md, extra=()):
    r = subprocess.run([PANDOC, "-f", "markdown-auto_identifiers-implicit_figures-fancy_lists+raw_tex",
                        "-t", "latex", "--wrap=none", "--shift-heading-level-by=-1", *extra],
                       input=md, capture_output=True, text=True, check=True)
    return r.stdout


SYMBOLS = [("\\emph{T}ₘ", "$T_m$"), ("P̄ₜc", "$\\bar P_{tc}$"), ("P₆₁", "$P_{61}$"),
           ("P₉₁", "$P_{91}$"), ("Tₘ", "$T_m$"), ("T′ₘ", "$T'_m$")]


def placeholders(tex):
    for a, b in SYMBOLS:
        tex = tex.replace(a, b)
    # [INSERIR ...] and [PENDENTE ...] in red so they cannot be missed
    tex = re.sub(r"\{\[\}((?:INSERIR|PENDENTE)[^{}]*?)\{\]\}", r"\\todo{\1}", tex)
    tex = re.sub(r"\[((?:INSERIR|PENDENTE)[^\]]*)\]", r"\\todo{\1}", tex)
    return tex


EQ = {
    "eq. 1": r"""BT = \frac{1}{12}\sum_{m=1}^{12} T'_m,\qquad
T'_m = \begin{cases}
T_m - 0.03\,|\varphi|\,(T_m-24)^2 & \text{if } T_m > 24\ ^\circ\mathrm{C},\\
T_m & \text{otherwise},
\end{cases}\quad T'_m = 0 \text{ if } T'_m<0 \text{ or } T'_m>30\ ^\circ\mathrm{C}""",
    "eq. 2": r"PET = 58.93\,BT",
    "eq. 3": r"R = \frac{PET}{P}",
    "eq. 4": r"P_{61} = P_{91}\times\operatorname{clip}\!\left(\frac{\bar P_{tc,61}+10}{\bar P_{tc,91}+10},\ 0.25,\ 4\right)",
}


def equations(md):
    def rep(m):
        n = m.group(1)
        body = EQ[f"eq. {n}"]
        env = "equation"
        return f"\n\\begin{{{env}}}\\label{{eq:{n}}}\n{body}\n\\end{{{env}}}\n"
    return re.sub(r"^[^\n]*\(eq\. (\d)\)\s*$", rep, md, flags=re.M)


def widths(md, header_start, props):
    """Pandoc takes relative column widths from the dashes of the separator row."""
    def rep(m):
        cells = m.group(2).strip("|").split("|")
        new = []
        for c, w in zip(cells, props):
            c = c.strip()
            lead, trail = (":" if c.startswith(":") else ""), (":" if c.endswith(":") else "")
            new.append(lead + "-" * max(3, w) + trail)
        return m.group(1) + "|" + "|".join(new) + "|"
    return re.sub(rf"(^\| {re.escape(header_start)}[^\n]*\n)(\|[-:| ]+\|)$", rep, md, flags=re.M)


def fill(wrapper, tag, text):
    """Abstract and keywords are read verbatim by the CAS class, so they are pasted in place."""
    p = LATEX / wrapper
    s = p.read_text()
    s = re.sub(rf"(%<<{tag}[^\n]*\n).*?(%>>{tag})", lambda m: m.group(1) + text.strip() + "\n" + m.group(2),
               s, flags=re.S)
    p.write_text(s)


def figure_block(path, caption, label, width=r"\textwidth"):
    return (f"\n\\begin{{figure}}[pos=!htbp]  % cas-sc takes the placement as the pos key\n\\centering\n\\includegraphics[width={width}]{{{path}}}\n"
            f"\\caption{{{caption}}}\\label{{{label}}}\n\\end{{figure}}\n")


def md_inline_to_tex(s):
    """Caption text: Markdown inline -> LaTeX through pandoc (keeps citations raw)."""
    out = pandoc(s).strip()
    return out


# ---------------------------------------------------------------- main manuscript
def main_manuscript():
    md = (ROOT / "manuscript_v2.md").read_text()
    title = md.splitlines()[0].lstrip("# ").strip()
    abstract = md[md.index("## Abstract"):md.index("## 1 Introduction")]
    body = md[md.index("## 1 Introduction"):md.index("## Figures")]
    figs = md[md.index("## Figures"):md.index("## References")]

    # abstract parts
    parts = dict(re.findall(r"^\*\*(.+?)\*\* (.+)$", abstract, re.M))
    keywords = [k.strip() for k in parts.pop("Keywords").split(";")]
    abs_md = "\n\n".join(f"**{k}.** {v}" for k, v in parts.items())
    abs_tex = placeholders(pandoc(convert_citations(abs_md)))

    # figure captions
    caps = {}
    for m in re.finditer(r"^(\d+)\. (.+?) \(`([^`]+)`\)\.?\s*$", figs, re.M):
        caps[int(m.group(1))] = (m.group(2), Path(m.group(3)).name)

    # body clean-up
    body = re.sub(r"^---\s*$", "", body, flags=re.M)
    body = re.sub(r"^(#{2,3}) [\d.]+ ", r"\1 ", body, flags=re.M)          # LaTeX numbers sections
    for h in ("Acknowledgements", "Data availability", "Conflict of interest", "Use of AI tools"):
        body = body.replace(f"## {h}\n", f"## {h} {{-}}\n")
    body = body.replace("## Conflict of interest {-}", "## Declaration of competing interest {-}")
    body = body.replace("## Use of AI tools {-}",
                        "## Declaration of generative AI and AI-assisted technologies in the writing process {-}")
    body = equations(body)
    body = convert_citations(body)

    # place each figure after the paragraph of its first mention, in numerical order
    paras = body.split("\n\n")
    pos = -1
    inserts = {}
    for n in sorted(caps):
        first = next(i for i, p in enumerate(paras)
                     if re.search(rf"Figures? {n}(?!\d)|Fig\. {n}(?!\d)", p) and not p.startswith("#"))
        pos = max(pos, first)
        cap, fname = caps[n]
        inserts.setdefault(pos, []).append(
            figure_block(f"figs/{fname}", md_inline_to_tex(convert_citations(cap)), f"fig:{n}"))
    out, blocks = [], {}
    for i, p in enumerate(paras):
        out.append(p)
        for blk in inserts.get(i, []):
            tok = f"FIGBLOCK{len(blocks)}X"
            blocks[tok] = blk
            out.append(tok)
    body_tex = pandoc("\n\n".join(out))
    for tok, blk in blocks.items():           # floats are inserted after pandoc, untouched
        body_tex = body_tex.replace(tok, blk.strip())
    body_tex = placeholders(body_tex)

    GEN.mkdir(exist_ok=True)
    fill("main.tex", "abstract", abs_tex)
    fill("main.tex", "keywords", " \\sep ".join(keywords))
    (GEN / "main_body.tex").write_text(body_tex)
    (GEN / "title.tex").write_text(title + "\n")
    print("main: figures placed after paragraphs", {k: [b[b.index('fig:'):b.index('fig:') + 5] for b in v]
                                                     for k, v in inserts.items()})


# ---------------------------------------------------------------- supporting information
def supplementary():
    md = (ROOT / "supporting_information.md").read_text()
    body = md[md.index("## Appendix S1"):md.index("## References cited in the Supporting Information")]
    contents = re.search(r"^Contents: (.+)$", md, re.M).group(1)
    body = re.sub(r"^---\s*$", "", body, flags=re.M)
    body = re.sub(r"^(## .+)$", r"\1 {-}", body, flags=re.M)
    # Figures S1, S2, ...: heading + caption paragraph -> figure float
    si_figs = {"S1": "figS_mc_limits.png", "S2": "figS_fao_ipcc_maps.png"}
    floats = {}
    for n, fname in si_figs.items():
        m = re.search(rf"## Figure {n} \{{-\}}\n\n(.+?)\n", body)
        floats[f"FIGBLOCK{n}X"] = figure_block(f"figs/{fname}", md_inline_to_tex(convert_citations(m.group(1))),
                                               f"fig:{n}")
        body = body.replace(m.group(0), f"## Figure {n} {{-}}\n\nFIGBLOCK{n}X\n")
    body = widths(body, "Published unit", [22, 9, 7, 24, 12, 26])
    body = widths(body, "Variant", [45, 15, 40])
    body = convert_citations(body)
    tex = pandoc(body)
    for tok, blk in floats.items():
        tex = tex.replace(tok, blk.strip())
    tex = placeholders(tex)
    (GEN / "si_body.tex").write_text(tex)
    fill("supplementary.tex", "abstract", placeholders(pandoc(convert_citations(contents))))


# ---------------------------------------------------------------- response letter
def response():
    md = (ROOT / "review_round1" / "response_round1.md").read_text()
    md = md[md.index("Status:"):md.index("## Open items before re-review")]
    md = md.replace(" (revised version `artigo/manuscript_v2.md`)", "")
    md = md.replace("; registry ids in brackets. Numbers come from `reanalysis_numbers.md`.",
                    "; the reviewer's comment code is given in brackets.")
    md = re.sub(r"^## (.+)$", r"## \1 {-}", md, flags=re.M)
    md = widths(md, "#", [5, 22, 9, 46, 18])
    tex = placeholders(pandoc(md))
    (GEN / "response_body.tex").write_text(tex)


if __name__ == "__main__":
    main_manuscript()
    supplementary()
    response()
