"""Parse the APA-style reference lists of the Markdown manuscript and SI into refs.bib.

Writes artigo/latex/refs.bib and artigo/latex/tools/citekeys.json (in-text label -> key).
Entries whose author list ends in "et al." and that carry a DOI get the full author list
from Crossref (cached in tools/crossref_cache.json).
"""
import json
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]          # artigo/
OUT = ROOT / "latex"
CACHE = OUT / "tools" / "crossref_cache.json"

# In-text labels that differ from the first author's family name in the list
ALIASES = {"canadascruz1983": ["Cañadas"]}


def ref_lines(md_path, heading_regex):
    text = Path(md_path).read_text()
    m = re.search(heading_regex, text, re.M)
    body = text[m.end():]
    return [l.strip() for l in body.split("\n\n") if re.match(r"^[A-ZÁ-Ýa-z]", l.strip())]


def split_authors(s):
    """'Abatzoglou, J. T., Dobrowski, S. Z., & Parks, S. A.' -> list of (family, given)."""
    s = s.strip()
    etal = s.endswith("et al.")
    s = re.sub(r",?\s*et al\.$", "", s)
    s = s.replace(", & ", ", ").replace(" & ", ", ")
    parts = [p.strip() for p in s.split(",")]
    out, i = [], 0
    while i < len(parts):
        fam = parts[i]
        given = parts[i + 1] if i + 1 < len(parts) else ""
        if given == "Jr.":                       # "Pontius, R. G., Jr."
            out.append((fam, "Jr."))
            i += 2
            continue
        i += 2
        if i < len(parts) and parts[i] == "Jr.":
            given += ", Jr."
            i += 1
        out.append((fam, given))
    # move "Jr." suffix to the right author
    fixed = []
    for fam, given in out:
        if given == "Jr." and fixed:
            f0, g0 = fixed[-1]
            fixed[-1] = (f0, g0 + ", Jr.")
        else:
            fixed.append((fam, given))
    return fixed, etal


def ascii_key(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z]", "", s.lower())


def tex_escape(s):
    s = s.replace("&", r"\&").replace("%", r"\%").replace("_", r"\_").replace("#", r"\#")
    s = re.sub(r"\*([^*]+)\*", r"\\textit{\1}", s)
    s = re.sub(r'"([^"]+)"', r"``\1''", s)
    return s


ACC = {"\u0301": "'", "\u0300": "`", "\u0303": "~", "\u0308": '"', "\u0302": "^", "\u0327": "c"}


def latex_accents(s):
    """BibTeX abbreviates given names byte-wise; write accented letters as {\\'a}."""
    s = s.replace("\u2019", "'").replace("ø", "{\\o}")
    out = []
    for ch in s:
        d = unicodedata.normalize("NFD", ch)
        if len(d) == 2 and d[1] in ACC:
            out.append("{\\" + ACC[d[1]] + ("{" + d[0] + "}" if ACC[d[1]] == "c" else d[0]) + "}")
        else:
            out.append(ch)
    return "".join(out)


def bib_name(fam, given):
    fam, given = latex_accents(fam), latex_accents(given)
    if given.endswith(", Jr."):
        return f"{{{fam}}}, Jr., {given[:-5]}"
    if " " in fam and not fam.startswith(("de ", "van ", "De la")):
        fam = "{" + fam + "}"                    # compound family names stay together
    if fam.startswith("De la"):
        fam = "{De la Cruz}" if fam == "De la Cruz" else "{" + fam + "}"
    return f"{fam}, {given}" if given else fam


def crossref_authors(doi):
    cache = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    if doi not in cache:
        req = urllib.request.Request(
            f"https://api.crossref.org/works/{doi}",
            headers={"User-Agent": "refs2bib/1.0 (bibliography formatting script)"})
        for _ in range(4):
            try:
                with urllib.request.urlopen(req, timeout=30) as r:
                    msg = json.load(r)["message"]
                cache[doi] = [(a.get("family", a.get("name", "")), a.get("given", ""))
                              for a in msg.get("author", [])]
                break
            except urllib.error.HTTPError as e:
                if e.code == 404:                # not a Crossref DOI: try DataCite
                    try:
                        with urllib.request.urlopen(f"https://api.datacite.org/dois/{doi}", timeout=30) as r:
                            cr = json.load(r)["data"]["attributes"]["creators"]
                        cache[doi] = [(c.get("familyName", c.get("name", "")), c.get("givenName", ""))
                                      for c in cr]
                    except Exception as e2:  # noqa: BLE001
                        print("datacite failed", doi, e2, file=sys.stderr)
                    break
                time.sleep(3)
            except Exception as e:  # noqa: BLE001
                print("crossref retry", doi, e, file=sys.stderr)
                time.sleep(3)
        CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=1))
    return cache.get(doi)


def initials(given):
    toks = re.split(r"[\s]+", given.strip())
    out = []
    for t in toks:
        if not t:
            continue
        out.append("-".join(p[0] + "." for p in t.split("-") if p))
    return " ".join(out)


def parse(entry):
    m = re.match(r"^(.*?) \((\d{4})\)\. (.*)$", entry)
    if not m:
        raise ValueError(entry)
    auth, year, rest = m.groups()
    authors, etal = split_authors(auth)
    doi = re.search(r"https://doi\.org/(\S+?)\.?$", rest)
    doi = doi.group(1) if doi else None
    url = None
    if not doi:
        u = re.search(r"(https?://\S+?)\.?$", rest)
        url = u.group(1) if u else None
    rest_nolink = re.sub(r"\s*https?://\S+$", "", rest).strip()
    rec = {"year": year, "authors": authors, "etal": etal, "doi": doi, "url": url}
    # Article: Title. *Journal*, vol(issue), pages.
    a = re.match(r"^(.*?[.?]) \*([^*]+)\*, ([^,]+?)(?:, (.+?))?\.?$", rest_nolink)
    if a and not rest_nolink.startswith("*"):
        rec["type"] = "article"
        rec["title"] = a.group(1)[:-1] if a.group(1).endswith(".") else a.group(1)
        rec["journal"] = a.group(2)
        vol = a.group(3)
        vi = re.match(r"^(\w+)\((\w+)\)$", vol)
        if vi:
            rec["volume"], rec["number"] = vi.groups()
        else:
            rec["volume"] = vol
        if a.group(4):
            rec["pages"] = a.group(4).replace("-", "--")
        return rec
    # Book / report / thesis / map: *Title* [note] (series). Publisher.
    b = re.match(r"^\*(.+?)\*\.?\s*(\[[^\]]+\])?\s*(\([^)]+\))?\.?\s*(.*?)\.?$", rest_nolink)
    if b:
        title, bracket, series, publisher = b.groups()
        rec["title"] = title
        if bracket and "thesis" in bracket:
            rec["type"] = "mastersthesis"
            rec["school"] = bracket.strip("[]").split(", ", 1)[1]
        elif series and ("Report" in series or "Working Paper" in series
                         or "Documentos" in series or "Boletín" in series):
            rec["type"] = "techreport"
            rec["institution"] = publisher
            rec["number"] = series.strip("()")
            rec["typefield"] = ""
        else:
            rec["type"] = "book"
            rec["publisher"] = publisher
            if bracket:
                rec["note"] = bracket.strip("[]")
            if series:
                rec["series"] = series.strip("()")
        return rec
    raise ValueError("unparsed: " + entry)


def main():
    entries = ref_lines(ROOT / "manuscript_v2.md", r"^## References\s*$")
    entries += ref_lines(ROOT / "supporting_information.md",
                         r"^## References cited in the Supporting Information\s*$")
    seen, bib, labels = set(), [], {}
    for e in entries:
        rec = parse(e)
        fam1 = rec["authors"][0][0]
        key = ascii_key(fam1) + rec["year"]
        if key in seen:
            continue
        seen.add(key)
        authors = rec["authors"]
        if rec["etal"] and rec["doi"]:
            full = crossref_authors(rec["doi"])
            if full and len(full) > len(authors):
                authors = [(f, initials(g)) for f, g in full]
                rec["etal"] = False
        names = [bib_name(f, g) for f, g in authors]
        if rec["etal"]:
            names.append("others")
        n = len(authors) + (1 if rec["etal"] else 0)
        label = fam1 if n == 1 else (f"{fam1} & {authors[1][0]}" if n == 2 else f"{fam1} et al.")
        labels.setdefault(label, []).append((rec["year"], key))
        for al in ALIASES.get(key, []):
            labels.setdefault(al, []).append((rec["year"], key))
        f = {"author": " and ".join(names), "year": rec["year"], "title": "{" + tex_escape(rec["title"]) + "}"}
        for fld in ("journal", "volume", "number", "pages", "publisher", "series", "school",
                    "institution", "note"):
            if rec.get(fld):
                f[fld] = tex_escape(rec[fld])
        if rec["type"] == "techreport":
            f["type"] = "{}"
        if rec["doi"]:
            f["doi"] = rec["doi"]
        if rec["url"]:
            f["url"] = rec["url"]
        body = ",\n".join(f"  {k} = {{{v}}}" if not v.startswith("{") or k != "title" else f"  {k} = {v}"
                          for k, v in f.items())
        bib.append(f"@{rec['type']}{{{key},\n{body}\n}}\n")
    (OUT / "refs.bib").write_text("\n".join(bib))
    (OUT / "tools" / "citekeys.json").write_text(json.dumps(labels, ensure_ascii=False, indent=1))
    print(len(bib), "entries")


if __name__ == "__main__":
    main()
