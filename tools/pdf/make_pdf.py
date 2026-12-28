"""Build the submission PDF with Word-style tables.

The LaTeX source keeps booktabs tables, which the Word build needs. This script copies the thesis to a
build folder, turns every table into a grid table like the Word version (thin grey lines around every
cell, a shaded bold header row, captions with a bold label) and compiles it.

Usage, from the repository root:  python3 tools/pdf/make_pdf.py  ->  thesis/thesis.pdf
"""
import os
import re
import shutil
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, "thesis")
BUILD = os.path.join(ROOT, "build_pdf")

PREAMBLE = r"""
% Word-style tables and captions (added by tools/pdf/make_pdf.py)
\usepackage{colortbl}
\usepackage{adjustbox}
\usepackage{float}
\usepackage{microtype}
\usepackage{ragged2e}
% text columns in tables justified like the body text, with soft limits on word spacing
\newcolumntype{J}[1]{>{\justifying\arraybackslash\hspace{0pt}}p{#1}}
\setlength{\tabcolsep}{4pt}
\definecolor{headgray}{HTML}{E7ECF2}
\arrayrulecolor{black!35}
\renewcommand{\arraystretch}{1.3}
\captionsetup{labelfont=bf,font=small}
"""


def columns(spec):
    """Split a column spec such as @{}lL{4cm}rr@{} into its columns."""
    spec = spec.replace("@{}", "")
    out = []
    i = 0
    while i < len(spec):
        c = spec[i]
        if c in "lrc":
            out.append(c)
            i += 1
        elif c in "pLJmb":
            j = spec.index("{", i)
            d, k = 1, j + 1
            while d:
                d += {"{": 1, "}": -1}.get(spec[k], 0)
                k += 1
            out.append(spec[i:k])
            i = k
        else:
            i += 1
    return out


def bold_cells(row):
    """Make every cell of a header row bold, also inside \\multicolumn."""
    body, end = row.rsplit("\\\\", 1)
    cells = body.split("&")
    new = []
    for c in cells:
        s = c.strip()
        m = re.match(r"\\multicolumn\{(\d+)\}\{((?:[^{}]|\{\})*)\}\{(.*)\}$", s)
        if m:
            new.append(" \\multicolumn{%s}{%s}{\\textbf{%s}} " % (m.group(1), m.group(2), m.group(3)))
        elif s:
            new.append(" \\textbf{%s} " % s)
        else:
            new.append(" ")
    return "&".join(new) + "\\\\" + end


def fix_multicolumn(row):
    """Give merged cells the same vertical lines as the other cells."""
    cells = row.split("&")
    for k, c in enumerate(cells):
        def rep(m):
            align = "l" if "l" in m.group(2) else ("r" if "r" in m.group(2) else "c")
            return "\\multicolumn{%s}{%s%s|}{" % (m.group(1), "|" if k == 0 else "", align)
        cells[k] = re.sub(r"\\multicolumn\{(\d+)\}\{((?:[^{}]|\{\})*)\}\{", rep, c)
    return "&".join(cells)


def grid_table(m):
    spec, body = m.group(1), m.group(2)
    cols = columns(spec)
    # wide text columns justified like the body text, narrow ones left-aligned (justified narrow
    # columns get large gaps between words)
    cols = [("J" + c[1:]) if c.startswith("L{") and float(re.search(r"[\d.]+", c).group(0)) >= 5 else c
            for c in cols]
    new_spec = "|" + "|".join(cols) + "|"
    body = re.sub(r"\\cmidrule(\([a-z]*\))?\{(\d+)-(\d+)\}",
                  lambda k: "\\hline" if k.group(2) == "1" and int(k.group(3)) == len(cols) else "\\cline{%s-%s}" % (k.group(2), k.group(3)),
                  body)
    body = re.sub(r"\\(toprule|midrule|bottomrule)", r"\\hline", body)
    # rows: split after each \\ (keep any \hline / \cline that follows on the same line)
    parts = re.split(r"(\\\\[^\n]*\n)", body)
    rows, cur = [], ""
    for p in parts:
        cur += p
        if p.startswith("\\\\"):
            rows.append(cur)
            cur = ""
    tail = cur
    # header rows: the rows before the second \hline (the first one is the top rule)
    out, seen = [], 0
    for r in rows:
        head = seen < 2
        lead = re.match(r"(\s*(?:\\hline|\\cline\{[^}]*\})\s*)*", r).group(0)
        seen += lead.count("\\hline")
        row = r[len(lead):]
        head = seen < 2
        row = fix_multicolumn(row)
        if head and row.strip():
            row = "\\rowcolor{headgray}" + bold_cells(row)
        seen += row.split("\\\\", 1)[1].count("\\hline") if "\\\\" in row else 0
        out.append(lead + row)
    # a line under every row, as in the Word tables (no double lines)
    for i, r in enumerate(out):
        after = r.split("\\\\", 1)[1] if "\\\\" in r else ""
        nxt = out[i + 1] if i + 1 < len(out) else tail
        nlead = re.match(r"(\s*(?:\\hline|\\cline\{[^}]*\})\s*)*", nxt).group(0)
        if "\\\\" in r and "hline" not in after and "cline" not in after and "hline" not in nlead and "cline" not in nlead:
            out[i] = r.rstrip("\n") + " \\hline\n"
    return "\\begin{adjustbox}{max width=\\linewidth}\\begin{tabular}{%s}%s\\end{tabular}\\end{adjustbox}" % (new_spec, "".join(out) + tail)


def main():
    if os.path.exists(BUILD):
        shutil.rmtree(BUILD)
    shutil.copytree(SRC, BUILD, ignore=shutil.ignore_patterns("*.aux", "*.log", "*.pdf", "*.out", "*.toc",
                                                               "*.lof", "*.lot", "*.fls", "*.fdb_latexmk",
                                                               "*.bbl", "*.blg", "*.docx"))
    # keep figure PDFs
    shutil.rmtree(os.path.join(BUILD, "figures"))
    shutil.copytree(os.path.join(SRC, "figures"), os.path.join(BUILD, "figures"))
    main_tex = os.path.join(BUILD, "main.tex")
    s = open(main_tex).read()
    s = s.replace("\\begin{document}", PREAMBLE + "\n\\begin{document}", 1)
    open(main_tex, "w").write(s)
    for f in os.listdir(os.path.join(BUILD, "chapters")):
        p = os.path.join(BUILD, "chapters", f)
        t = open(p).read()
        # the research questions stay together on one page
        t = re.sub(r"(\\begin\{description\}.*?\\end\{description\})", r"\\par\\vspace{0.6em}\\noindent\\begin{minipage}{\\linewidth}\1\\end{minipage}\\par", t, flags=re.S)
        # figures and tables stay where the text places them, as in Word
        t = re.sub(r"\\begin\{(figure|table)\}\[[^\]]*\]", r"\\begin{\1}[H]", t)
        t = re.sub(r"\\begin\{tabular\}\{((?:[^{}]|\{[^{}]*\})*)\}(.*?)\\end\{tabular\}", grid_table, t, flags=re.S)
        open(p, "w").write(t)
    subprocess.run(["latexmk", "-pdf", "-interaction=nonstopmode", "-silent", "main.tex"], cwd=BUILD,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    shutil.copy(os.path.join(BUILD, "main.pdf"), os.path.join(SRC, "thesis.pdf"))
    log = open(os.path.join(BUILD, "main.log"), errors="replace").read()
    print("undefined refs:", log.count("undefined"), " errors:", len(re.findall(r"^! ", log, re.M)))


if __name__ == "__main__":
    main()
