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
    for r in rows:
        cells = re.findall(r"<w:tc>(.*?)</w:tc>", r, re.S)
        if len(cells) != ncol:
            continue
        for k, c in enumerate(cells):
            txt = "".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", c))
            longest_word = max([len(w) for w in txt.split()] or [0])
            need[k] = max(need[k], min(len(txt), 38), longest_word + 1)
    tot = float(sum(need))
    widths = [int(TEXTW * n / tot) for n in need]
    grid = "<w:tblGrid>" + "".join('<w:gridCol w:w="%d"/>' % w for w in widths) + "</w:tblGrid>"
    t = re.sub(r"<w:tblGrid>.*?</w:tblGrid>", grid, t, count=1, flags=re.S)
    t = t.replace('<w:tblW w:type="auto" w:w="0" />', '<w:tblW w:type="dxa" w:w="%d"/>' % sum(widths), 1)
    t = re.sub(r"<w:tblLook ", '<w:tblLayout w:type="fixed"/><w:tblLook ', t, count=1)
    return t
s = re.sub(r"<w:tbl>.*?</w:tbl>", fix_table, s, flags=re.S)
s = s.replace('<w:jc w:val="start" /><w:tblCaption', '<w:tblCaption')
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
open(st, "w").write(x)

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
