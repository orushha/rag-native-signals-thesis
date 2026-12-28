"""Turn the thesis LaTeX into one pandoc-friendly file: inline chapters, numbers from main.aux for
refs, citations, captions and headings, the bibliography from main.bbl, PNG figures."""
import re, sys, os

T = sys.argv[1]            # thesis folder
OUT = sys.argv[2]
aux = open(os.path.join(T, "main.aux")).read()
labels = {m.group(1): m.group(2) for m in re.finditer(r"\\newlabel\{([^}]+)\}\{\{([^}]*)\}", aux)}
cites = {m.group(1): m.group(2) for m in re.finditer(r"\\bibcite\{([^}]+)\}\{\{(\d+)\}", aux)}
authors = {m.group(1): m.group(2).replace("~", " ") for m in re.finditer(r"\\bibcite\{([^}]+)\}\{\{\d+\}\{[^}]*\}\{\{([^}]*)\}\}", aux)}

def inline(path):
    s = open(path).read()
    return re.sub(r"\\input\{([^}]+)\}", lambda m: inline(os.path.join(T, m.group(1) + ".tex")), s)

s = inline(os.environ.get("MAIN") or os.path.join(T, "main.tex"))
s = re.sub(r"(?m)(?<!\\)%.*$", "", s)                      # comments
s = re.sub(r"\\caption\[[^\]]*\]\{", r"\\caption{", s)   # short list-of-figures titles are LaTeX only
# plain numbers and arrows stay text in Word, so table cells align like the rest
s = re.sub(r"\$([+-]?)(\d[\d.,]*)\$", lambda m: ("\u2212" if m.group(1) == "-" else m.group(1)) + m.group(2), s)
s = re.sub(r"\$([\[\]()\d\s.,+-]*\d[\[\]()\d\s.,+-]*)\$", lambda m: m.group(1).replace("-", "\u2212"), s)
s = re.sub(r"\$([A-Za-z])\s*=\s*(\d+)\$", r"\\textit{\1} = \2", s)
s = re.sub(r"\$([A-Za-z])\$", r"\\textit{\1}", s)
s = s.replace("$\\to$", "\u2192").replace("$-$", "\u2212")
s = s.replace("\\%", "PCTSIGN")

# title page: plain centred lines
s = re.sub(r"\\pagenumbering\{\w+\}|\\setcounter\{page\}\{\d+\}|\\clearpage|\\listoffigures|\\listoftables|\\tableofcontents", "", s)
s = re.sub(r"\\vspace\{[^}]*\}|\\vfill", "", s)
TODO_REPL = "" if os.environ.get("NO_TODO") else r"\\textbf{[TODO: \1]}"
s = re.sub(r"\\todo\{((?:[^{}]|\{[^{}]*\})*)\}", TODO_REPL, s)
s = s.replace("\\begin{abstract}", "\\chapter*{Abstract}").replace("\\end{abstract}", "")

# figure and table captions get their numbers
def number_float(m):
    body = m.group(0)
    lab = re.search(r"\\label\{([^}]+)\}", body)
    kind = "Figure" if m.group(1) == "figure" else "Table"
    if lab and lab.group(1) in labels:
        body = body.replace("\\caption{", "\\caption{%s %s: " % (kind, labels[lab.group(1)]), 1)
    return body
s = re.sub(r"\\begin\{(figure|table)\}.*?\\end\{\1\}", number_float, s, flags=re.S)

# headings get their numbers (numbered ones only)
chap, sec = [int(os.environ.get("CHAP0", "0"))], [0, 0, 0]
appendix = [False]
def head(m):
    cmd, star, title = m.group(1), m.group(2), m.group(3)
    if star:
        return m.group(0)
    if cmd == "chapter":
        chap[0] += 1; sec[:] = [0, 0, 0]
        n = (chr(64 + chap[0]) if appendix[0] else str(chap[0]))
        return "\\%s*{%s %s}" % (cmd, ("Appendix " + n + ":") if appendix[0] else n, title)
    lvl = {"section": 0, "subsection": 1, "subsubsection": 2}[cmd]
    sec[lvl] += 1
    for i in range(lvl + 1, 3): sec[i] = 0
    n = ".".join([chr(64 + chap[0]) if appendix[0] else str(chap[0])] + [str(x) for x in sec[:lvl + 1]])
    return "\\%s*{%s %s}" % (cmd, n, title)
parts = s.split("\\appendix")
out = []
for i, p in enumerate(parts):
    if i == 1:
        appendix[0] = True; chap[0] = int(os.environ.get("APP0", "0"))
    out.append(re.sub(r"\\(chapter|section|subsection|subsubsection)(\*?)\{((?:[^{}]|\{[^{}]*\})*)\}", head, p))
s = "".join(out)

# equation numbers, written next to the equations as in the PDF
def number_equations(s):
    out, pos, chapno, n = [], 0, None, 0
    pat = re.compile(r"\\chapter\*\{(\d+) |\\begin\{(equation|align)\}(.*?)\\end\{\2\}", re.S)
    for m in pat.finditer(s):
        out.append(s[pos:m.start()]); pos = m.end()
        if m.group(1):
            chapno, n = m.group(1), 0
            out.append(m.group(0)); continue
        env, body = m.group(2), m.group(3)
        lines = re.split(r"\\\\", body) if env == "align" else [body]
        new = []
        for ln in lines:
            if re.search(r"\\(nonumber|notag)", ln) or chapno is None:
                new.append(re.sub(r"\\(nonumber|notag)|\\label\{[^}]*\}", "", ln)); continue
            n += 1
            new.append(re.sub(r"\\label\{[^}]*\}", "", ln).rstrip() + r" \qquad (%s.%d)" % (chapno, n))
        out.append("\\begin{%s}%s\\end{%s}" % (env, "\\\\".join(new), env))
    out.append(s[pos:])
    return "".join(out)
s = number_equations(s)

# references to labels and equations
s = re.sub(r"\\eqref\{([^}]+)\}", lambda m: "(%s)" % labels.get(m.group(1), "??"), s)
s = re.sub(r"\\(?:ref|autoref)\{([^}]+)\}", lambda m: labels.get(m.group(1), "??"), s)
# citations: numeric, as in the PDF, each a link to its entry in the bibliography
def link(k):
    n = cites.get(k)
    return "\\hyperref[bib%s]{%s}" % (n, n) if n else "??"
def cite(m):
    keys = [k.strip() for k in m.group(1).split(",")]
    return "[" + ", ".join(link(k) for k in keys) + "]"
USED = set(int(cites[k.strip()]) for m in re.finditer(r"\\cite\w*\*?(?:\[[^\]]*\])?\{([^}]+)\}", s) for k in m.group(1).split(",") if k.strip() in cites)
def citet(m):
    keys = [k.strip() for k in m.group(1).split(",")]
    return ", ".join("%s [%s]" % (authors.get(k, "??"), link(k)) for k in keys)
s = re.sub(r"\\citet\*?\{([^}]+)\}", citet, s)
s = re.sub(r"\\cite[p]?\*?(?:\[[^\]]*\])?\{([^}]+)\}", cite, s)

# bibliography from the .bbl, as numbered paragraphs
bbl = open(os.path.join(T, "main.bbl")).read()
items = re.split(r"\\bibitem\[[^\]]*\]\{[^}]+\}", bbl)[1:]
used = set(USED)
lines = []
for i, it in enumerate(items, 1):
    if os.environ.get("BIB_SUBSET") and i not in used:
        continue
    it = it.replace("\\end{thebibliography}", "")
    it = re.sub(r"\\newblock\s*", "", it)
    it = re.sub(r"\\natexlab\{[^}]*\}", "", it)
    it = re.sub(r"\\doi\{([^}]*)\}", r"doi: \1", it)
    it = re.sub(r"\\eprint\{([^}]*)\}", r"\1", it)
    it = re.sub(r"\\urlprefix|\\url\{([^}]*)\}", lambda m: m.group(1) or "", it)
    lines.append("\\hypertarget{bib%d}{[%d]} %s\n" % (i, i, " ".join(it.split())))
bib = "\\chapter*{Bibliography}\n\n" + "\n\n".join(lines)
s = re.sub(r"\\bibliographystyle\{[^}]*\}", "", s)
s = re.sub(r"\\bibliography\{[^}]*\}", lambda m: bib, s)

# figures as PNG
s = re.sub(r"\\includegraphics(\[[^\]]*\])?\{([^}]+?)(\.pdf)?\}",
           lambda m: "\\includegraphics[width=%.2fin]{fig/%s.png}" % (
               5.83 * float((re.search(r"width=([\d.]+)\\textwidth", m.group(1) or "") or [0, "1"])[1]),
               os.path.basename(m.group(2))), s)
s = re.sub(r"\\newcolumntype\{L\}\[1\]\{[^\n]*\n", "", s)
s = re.sub(r"L\{(\d+(?:\.\d+)?cm)\}", r"p{\1}", s)
s = re.sub(r"\\multicolumn\{(\d+)\}\{@\{\}([lcr])(@\{\})?\}", r"\\multicolumn{\1}{\2}", s)
s = re.sub(r"p\{(0?\.\d+)\\textwidth\}", lambda m: "p{%.1fcm}" % (float(m.group(1)) * 16), s)
s = re.sub(r"\\renewcommand\{\\arraystretch\}\{[^}]*\}|\\setlength\{\\tabcolsep\}\{[^}]*\}", "", s)
s = re.sub(r"\\cmidrule(\([a-z]*\))?\{[^}]*\}", "", s)
# strategy names never break at their hyphen in Word (non-breaking hyphen U+2011)
s = re.sub(r"\b(Always)-(MiniLM|BGE|m3)\b", "\\1\u2011\\2", s)
s = re.sub(r"\b(Self|Re)-(RAG|Ranking)\b", "\\1\u2011\\2", s)
# description lists (the research questions): each item becomes its own paragraph with a bold label
def _desc(m):
    body = re.sub(r"\\item\[([^\]]*)\]", lambda k: "\n\n\\textbf{%s} " % (k.group(1) if k.group(1).endswith(":") else k.group(1) + ":"), m.group(1))
    return body + "\n\n"
s = re.sub(r"\\begin\{description\}(?:\[[^\]]*\])?(.*?)\\end\{description\}", _desc, s, flags=re.S)
# \paragraph titles stay run-in: a bold label on the same line as the text that follows
s = re.sub(r"\\paragraph\{((?:[^{}]|\{[^{}]*\})*?)\}\s*((?:\\label\{[^}]*\}\s*)*)",
           lambda m: "%s\\textbf{%s} " % (m.group(2).strip(), m.group(1)), s)
s = s.replace("PCTSIGN", "\\%")
open(OUT, "w").write(s)
missing = set(re.findall(r"\?\?", s))
print("labels", len(labels), "cites", len(cites), "unresolved", s.count("??"))
