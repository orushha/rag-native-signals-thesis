"""Post-process the pandoc docx: centred title page, contents field after the abstract, red TODOs,
table column widths from content, PNG content type."""
import re, sys, zipfile, os, shutil, math

src, dst = sys.argv[1], sys.argv[2]
d = dst + ".unpacked"
shutil.rmtree(d, ignore_errors=True)
zipfile.ZipFile(src).extractall(d)
p = d + "/word/document.xml"
s = open(p).read()

def para_start(s, i):
    return max(s.rfind("<w:p>", 0, i), s.rfind("<w:p ", 0, i))

# title page: everything before the Abstract heading, centred
body = s.index("<w:body>") + 8
ab = para_start(s, s.index(">%s<" % os.environ.get("TITLE_END", "Abstract")))
pars = re.findall(r"<w:p(?: [^>]*)?>.*?</w:p>", s[body:ab], re.S)
new = []
for par in pars:
    spacing = '<w:spacing w:after="240"/>'
    if os.environ.get("BIG", "When Is Reranking Worth It") in par:
        spacing = '<w:spacing w:before="2400" w:after="600"/>'
        par = par.replace("<w:rPr>", '<w:rPr><w:sz w:val="40"/><w:szCs w:val="40"/>')
    if "<w:pPr>" in par:
        par = re.sub(r"<w:pPr>(<w:pStyle [^>]*/>)?", lambda m: "<w:pPr>" + (m.group(1) or "") + spacing + '<w:jc w:val="center"/>', par, count=1)
    else:
        par = re.sub(r"(<w:p(?: [^>]*)?>)", r"\1<w:pPr>" + spacing + '<w:jc w:val="center"/></w:pPr>', par, count=1)
    new.append(par)
s = s[:body] + "".join(new) + s[ab:]

# contents field before chapter 1
i = para_start(s, s.index(">%s<" % os.environ.get("TOC_BEFORE", "1 Introduction")))
# the contents are written out (chapters and sections), inside a TOC field that Word can still update
heads = []
for pm in re.finditer(r"<w:p(?: [^>]*)?>(.*?)</w:p>", s[i:], re.S):
    st = re.search(r'<w:pStyle w:val="Heading([12])"', pm.group(1))
    if st:
        txt = "".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", pm.group(1))).strip()
        if txt:
            heads.append((int(st.group(1)), txt))
def entry(lvl, txt, pre="", post=""):
    ind = '<w:ind w:left="%d"/>' % (0 if lvl == 1 else 440)
    sp = '<w:spacing w:before="%d" w:after="0"/>' % (120 if lvl == 1 else 0)
    b = "<w:rPr><w:b/></w:rPr>" if lvl == 1 else ""
    return ('<w:p><w:pPr>%s%s</w:pPr>%s<w:r>%s<w:t xml:space="preserve">%s</w:t></w:r>%s</w:p>'
            % (sp, ind, pre, b, txt, post))
begin = ('<w:r><w:fldChar w:fldCharType="begin"/></w:r>'
         '<w:r><w:instrText xml:space="preserve"> TOC \\o "1-2" \\h \\z \\u </w:instrText></w:r>'
         '<w:r><w:fldChar w:fldCharType="separate"/></w:r>')
end = '<w:r><w:fldChar w:fldCharType="end"/></w:r>'
paras = [entry(l, t) for l, t in heads]
if paras:
    paras[0] = entry(heads[0][0], heads[0][1], pre=begin)
    paras[-1] = paras[-1].replace("</w:p>", end + "</w:p>")
toc = ('<w:p><w:pPr><w:pStyle w:val="Heading1"/></w:pPr><w:r><w:t>Contents</w:t></w:r></w:p>'
       + "".join(paras))
s = s[:i] + toc + s[i:]

# TODO markers in red
def red(m):
    rpr = m.group(2)
    rpr = rpr.replace("<w:rPr>", '<w:rPr><w:color w:val="C00000"/>', 1) if rpr else '<w:rPr><w:color w:val="C00000"/></w:rPr>'
    return m.group(1) + rpr + m.group(3)
s = re.sub(r"(<w:r>)(<w:rPr>(?:(?!</w:rPr>).)*</w:rPr>)?(<w:t[^>]*>[^<]*\[TODO)", red, s)

# table column widths from content (A4 text width about 9026 twips)
TEXTW = 9000
def fix_table(m):
    t = m.group(0)
    rows = re.findall(r"<w:tr>.*?</w:tr>", t, re.S)
    ncol = len(re.findall(r"<w:gridCol ", t))
    need = [4] * ncol
    lw = [0] * ncol
    for r in rows:
        cells = re.findall(r"<w:tc>(.*?)</w:tc>", r, re.S)
        col = 0
        for c in cells:
            sp = re.search(r'<w:gridSpan w:val="(\d+)"', c)
            span = int(sp.group(1)) if sp else 1
            k = col
            col += span
            if span != 1 or k >= ncol:
                continue
            txt = "".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", c))
            longest_word = max([len(w) for w in txt.split()] or [0])
            need[k] = max(need[k], min(len(txt), 38), longest_word + 1)
            lw[k] = max(lw[k], longest_word)
    # every column gets room for its longest word; the rest goes to columns with long text
    minw = [(lw[k] + 1) * 95 + 200 for k in range(ncol)]
    if sum(minw) >= TEXTW:
        widths = [int(TEXTW * w / sum(minw)) for w in minw]
    else:
        extra = [max(need[k] * 95 + 200 - minw[k], 0) + 1 for k in range(ncol)]
        widths = [int(minw[k] + (TEXTW - sum(minw)) * extra[k] / sum(extra)) for k in range(ncol)]
    grid = "<w:tblGrid>" + "".join('<w:gridCol w:w="%d"/>' % w for w in widths) + "</w:tblGrid>"
    t = re.sub(r"<w:tblGrid>.*?</w:tblGrid>", grid, t, count=1, flags=re.S)
    t = t.replace('<w:tblW w:type="auto" w:w="0" />', '<w:tblW w:type="dxa" w:w="%d"/>' % sum(widths), 1)
    t = re.sub(r"<w:tblLook ", '<w:tblLayout w:type="fixed"/><w:tblLook ', t, count=1)
    # visible table: thin grey grid, shaded bold header row, 9 pt text, small cell padding
    line = 'w:val="single" w:sz="4" w:space="0" w:color="A6A6A6"'
    borders = "<w:tblBorders>" + "".join('<w:%s %s/>' % (b, line) for b in ("top", "left", "bottom", "right", "insideH", "insideV")) + "</w:tblBorders>"
    mar = '<w:tblCellMar><w:top w:w="40" w:type="dxa"/><w:left w:w="80" w:type="dxa"/><w:bottom w:w="40" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tblCellMar>'
    t = re.sub(r"<w:tblBorders>.*?</w:tblBorders>", "", t, flags=re.S)
    t = t.replace("<w:tblLayout ", borders + mar + "<w:tblLayout ", 1)
    t = re.sub(r"<w:tcBorders>.*?</w:tcBorders>", "", t, flags=re.S)
    # header rows: rows before the first row that holds a number
    rows = re.findall(r"<w:tr>.*?</w:tr>", t, re.S)
    # header: first row, plus the second when the first spans columns (grouped headers)
    nhead = 2 if rows and "gridSpan" in rows[0] and len(rows) > 2 else 1
    for k, r in enumerate(rows):
        r2 = r
        if k < max(nhead, 1):
            r2 = re.sub(r"<w:tcPr>", '<w:tcPr><w:shd w:val="clear" w:color="auto" w:fill="E7ECF2"/>', r2)
            r2 = re.sub(r"<w:tc>(?!<w:tcPr>)", '<w:tc><w:tcPr><w:shd w:val="clear" w:color="auto" w:fill="E7ECF2"/></w:tcPr>', r2)
            r2 = r2.replace("<w:tr>", '<w:tr><w:trPr><w:tblHeader/></w:trPr>', 1)
            r2 = re.sub(r"<w:r>(<w:rPr>)?", lambda m: "<w:r><w:rPr><w:b/>" if m.group(1) else "<w:r><w:rPr><w:b/></w:rPr>", r2)
        t = t.replace(r, r2, 1)
    # 9 pt text in every run of the table
    t = re.sub(r"<w:r>(?!<w:rPr>)", "<w:r><w:rPr></w:rPr>", t)
    t = re.sub(r"<w:r><w:rPr>", '<w:r><w:rPr><w:sz w:val="18"/><w:szCs w:val="18"/>', t)
    rows = re.findall(r"<w:tr>.*?</w:tr>", t, re.S)
    if len(rows) <= 25:
        for r in rows[:-1]:
            t = t.replace(r, re.sub(r"<w:p>(<w:pPr>)?", lambda m: "<w:p><w:pPr><w:keepNext/>" if m.group(1) else "<w:p><w:pPr><w:keepNext/></w:pPr>", r), 1)
    # no spacing after paragraphs inside cells
    t = re.sub(r"<w:p>(?!<w:pPr>)", "<w:p><w:pPr></w:pPr>", t)
    t = re.sub(r"<w:p><w:pPr>", '<w:p><w:pPr><w:spacing w:before="0" w:after="0"/>', t)
    return t
s = re.sub(r"<w:tbl>.*?</w:tbl>", fix_table, s, flags=re.S)
s = s.replace('<w:jc w:val="start" /><w:tblCaption', '<w:tblCaption')
# captions: the label "Figure 6.4:" or "Table 5.1:" in bold, the rest in normal type
def cap(m):
    return (m.group(1) + '<w:r><w:rPr><w:b/></w:rPr><w:t xml:space="preserve">' + m.group(3) + '</w:t></w:r>'
            + '<w:r><w:t xml:space="preserve">' + m.group(4) + '</w:t></w:r>')
s = re.sub(r'(<w:pStyle w:val="(?:Image|Table)Caption" /></w:pPr>)<w:r><w:t xml:space="preserve">((?:Figure|Table) [A-Z0-9]+\.\d+:)([^<]*)</w:t></w:r>',
           lambda m: cap(type("M", (), {"group": lambda self, k: {1: m.group(1), 3: m.group(2), 4: m.group(3)}[k]})()), s)
# list items (numbered and bulleted) justified like the body text
s = re.sub(r"(<w:numPr>(?:(?!</w:numPr>).)*</w:numPr>)(?!<w:jc)", r'\1<w:jc w:val="both"/>', s)
open(p, "w").write(s)

ct = d + "/[Content_Types].xml"
c = open(ct).read()
if 'Extension="png"' not in c:
    c = c.replace("<Default ", '<Default Extension="png" ContentType="image/png"/><Default ', 1)
open(ct, "w").write(c)

sp = d + "/word/settings.xml"
sx = open(sp).read()
sx = re.sub(r"<w:zoom [^>]*/>", "", sx)
open(sp, "w").write(sx)

# smaller text in table cells (Compact style) so wide tables fit
st = d + "/word/styles.xml"
x = open(st).read()
i = x.index('w:styleId="Heading1"'); j = x.index("<w:keepLines />", i) + len("<w:keepLines />")
if "pageBreakBefore" not in x[i:i + 600]:
    x = x[:j] + "<w:pageBreakBefore />" + x[j:]
k = x.index('w:styleId="Table"')
e = x.index("<w:tblPr>", k)
if "<w:rPr>" not in x[k:e]:
    x = x[:e] + '<w:rPr><w:sz w:val="18"/><w:szCs w:val="18"/></w:rPr>' + x[e:]
# justified body text
for sid in ("BodyText", "FirstParagraph"):
    m = re.search(r'<w:style [^>]*w:styleId="%s".*?</w:style>' % sid, x, re.S)
    if not m or "w:jc" in m.group(0):
        continue
    t = m.group(0)
    if "</w:pPr>" in t:
        t2 = t.replace("</w:pPr>", '<w:jc w:val="both"/></w:pPr>', 1)
    elif "<w:rPr>" in t:
        t2 = t.replace("<w:rPr>", '<w:pPr><w:jc w:val="both"/></w:pPr><w:rPr>', 1)
    else:
        t2 = t.replace("</w:style>", '<w:pPr><w:jc w:val="both"/></w:pPr></w:style>', 1)
    x = x.replace(t, t2, 1)
# table captions: space above, stay with their table
m = re.search(r'<w:style [^>]*w:styleId="TableCaption".*?</w:style>', x, re.S)
if m:
    t0 = m.group(0)
    t1 = re.sub(r"<w:spacing [^>]*/>", "", t0)
    ins = '<w:keepNext/><w:spacing w:before="240" w:after="80"/>'
    t1 = t1.replace("<w:pPr>", "<w:pPr>" + ins, 1) if "<w:pPr>" in t1 else t1.replace("<w:rPr>", "<w:pPr>" + ins + "</w:pPr><w:rPr>", 1)
    x = x.replace(t0, t1, 1)
# caption style: not italic, 10 pt, justified
m = re.search(r'<w:style [^>]*w:styleId="Caption".*?</w:style>', x, re.S)
if m:
    t = m.group(0).replace("<w:i />", "").replace("<w:i/>", "")
    t = t.replace("<w:rPr>", '<w:rPr><w:sz w:val="20"/><w:szCs w:val="20"/>', 1)
    t = t.replace("<w:pPr>", '<w:pPr><w:jc w:val="both"/>', 1)
    x = x.replace(m.group(0), t, 1)
# links (citations, contents) clickable but in the text colour, like hidelinks in the PDF
m = re.search(r'<w:style [^>]*w:styleId="Hyperlink".*?</w:style>', x, re.S)
if m:
    x = x.replace(m.group(0), re.sub(r"<w:color [^>]*/>", '<w:color w:val="000000"/>', m.group(0)), 1)
# Calibri everywhere (equations keep Cambria Math)
x = re.sub(r"<w:rFonts [^>]*/>", "", x)
x = re.sub(r"<w:rPrDefault>\s*<w:rPr>", '<w:rPrDefault><w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:eastAsia="Calibri" w:cs="Calibri"/>', x, count=1)
open(st, "w").write(x)
th = d + "/word/theme/theme1.xml"
if os.path.exists(th):
    y = open(th).read()
    y = re.sub(r'(<a:(?:major|minor)Font>\s*<a:latin typeface=")[^"]*"', r'\1Calibri"', y)
    open(th, "w").write(y)

if os.path.exists(dst):
    os.remove(dst)
z = zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED)
for root, _, files in os.walk(d):
    for f in files:
        full = os.path.join(root, f)
        z.write(full, os.path.relpath(full, d))
z.close()
print("tables", s.count("<w:tbl>"), "todos", s.count("C00000"))

shutil.rmtree(d, ignore_errors=True)
