"""Extract quiz, answer key, LO self-check and glossary from chapter markdown into data/chNN.json."""
import re, json, sys, html
from pathlib import Path

SRC = Path("/home/claude/a4")
OUT = Path(__file__).parent / "data"
TITLES = {}

def clean(s):
    s = html.unescape(s)
    s = re.sub(r"\\([\[\]_*|])", r"\1", s)
    s = re.sub(r"\*\*(.*?)\*\*", r"\1", s)
    s = re.sub(r"(?<!\w)\*(.*?)\*(?!\w)", r"\1", s)
    return s.strip()

def section(md, pattern):
    m = re.search(pattern, md, re.M)
    if not m:
        return ""
    rest = md[m.end():]
    n = re.search(r"^## ", rest, re.M)
    return rest[: n.start()] if n else rest

def tables(text):
    out, cur = [], []
    for ln in text.split("\n"):
        if ln.startswith("|"):
            cur.append([clean(c) for c in ln.strip().strip("|").split(" | ")])
        elif cur:
            out.append(cur); cur = []
    if cur:
        out.append(cur)
    return [[r for r in t if not re.match(r"^-+$", r[0].replace(" ", ""))] for t in out]


def cases_of(md, auth):
    m = re.search(r"^## กรณีศึกษา\s*$", md, re.M)
    body = re.split(r"^## ", md[m.end():], maxsplit=1, flags=re.M)[0]
    parts = re.split(r"^(?=### กรณีศึกษา |\*\*กรณี(?:ศึกษา)? [A-Z] )", body, flags=re.M)
    g = section("## x\n" + auth, r"^### แนวตอบกรณีศึกษา.*$") or (re.split(r"\n\*\*(?!แนวตอบ)", auth.split("**แนวตอบกรณีศึกษา**", 1)[1], maxsplit=1)[0] if "**แนวตอบกรณีศึกษา**" in auth else "")
    guide = {k: v.strip() for k, v in re.findall(r"^- \*\*(?:กรณี )?([A-Z]):?\*\*:?(.+)$", g, re.M)}
    if not guide:  # ch10 style: **แนวตอบกรณี A:** text + rubric table
        for k, txt, tbl in re.findall(r"^\*\*แนวตอบกรณี ([A-Z]):\*\*\s*(.+?)\n\n((?:\|.*\n?)*)", auth, re.M):
            rows = [r.strip("| ").split(" | ") for r in tbl.strip().split("\n")[2:] if r.strip()]
            guide[k] = txt.strip() + ("\n\nเกณฑ์ให้คะแนน\n" + " · ".join(f"{a} = {b}" for a, b in rows) if rows else "")
    out = []
    for p in parts[1:]:
        head, _, rest = p.partition("\n")
        hm = re.match(r"(?:### |\*\*)กรณี(?:ศึกษา)? ([A-Z])\s*(.*)$", head)
        key, h = hm.group(1), hm.group(2)
        lo = re.search(r"(?:\\\[|\()(LO [\d., ]+ · [^\\\])]+)(?:\\\]|\))", h)
        title = re.sub(r"\*\*|\\\[.*?\\\]|\(LO .*?\)", "", h).strip()
        text = rest
        if head.startswith("**") and "** " in head:  # ch4 style: text on same line
            title_part, _, inline = head.partition("** ")
            text = inline + "\n" + rest
            title = re.sub(r"\*\*|\(LO .*?\)|กรณี(?:ศึกษา)? [A-Z]", "", title_part).strip()
        text = re.sub(r"\\([\[\]_])", r"\1", text.strip())
        text = re.sub(r"^\[LO [^\]]+\]\s*", "", text).strip()
        out.append({"no": key, "title": title, "lo": lo.group(1) if lo else "", "text": text, "guidance": clean(guide.get(key, ""))})
    assert all(c["guidance"] for c in out), [c["no"] for c in out if not c["guidance"]]
    return out

def run(ch):
    md = (SRC / f"{ch}.md").read_text()
    title = clean(md.split("\n", 1)[0].lstrip("# ")).replace(" (ร่าง)", "")
    # quiz: part 1 only
    qsec = re.search(r"^## แบบทดสอบ.*$", md, re.M)
    qtext = md[qsec.end():]
    qtext = re.split(r"^## |\*\*ตอนที่ 2", qtext, maxsplit=1, flags=re.M)[0]
    qtext = re.sub(r"\n\n(?=[ขคง]\. )", "\n", qtext)  # options separated by blank lines (ch6)
    quiz = []
    for m in re.finditer(r"\*\*ข้อ (\d+)\*\* \\\[LO ([\d.]+) · ([^\\\]]+)\\\] (.+?)\n\n((?:- )?ก\..+?)\n(?=\n|$)", qtext, re.S):
        no, lo, level, q, opts = m.groups()
        opts = re.sub(r"^- ", "", opts.strip(), flags=re.M).replace("\n", " ")
        level = level.split()[0]
        om = re.match(r"ก\. (.+?)\s+(?:· )?ข\. (.+?)\s+(?:· )?ค\. (.+?)\s+(?:· )?ง\. (.+)$", opts.strip())
        quiz.append({"no": int(no), "lo": lo, "level": level.strip(), "q": clean(q),
                     "opts": [clean(x) for x in om.groups()]})
    # answer key in author section
    auth = re.split(r"^## (?:สำหรับผู้แต่ง|ส่วนของผู้แต่ง)", md, flags=re.M)[1]
    key = None
    for t in tables(section("## x\n" + auth, r"^#+ เฉลยปรนัย.*$") or auth):
        if t and t[0][0].strip() == "ข้อ" and len(t) > 1 and len(t[1]) > 1 and t[1][1].strip()[:1] in "กขคง" and t[1][1].strip():
            key = {int(r[0]): (r[1].strip(), r[2] if len(r) > 2 else "") for r in t[1:] if r[0].strip().isdigit()}
            break
    if key is None:  # inline key (ch8): **เฉลยปรนัย:** 1 ข · 2 ก ... and numbered **เหตุผลย่อ:**
        km = re.search(r"เฉลยปรนัย:\*\*\s*(.+)", auth)
        ans = dict((int(n), a) for n, a in re.findall(r"(\d+) ([กขคง])", km.group(1)))
        wm = re.search(r"เหตุผลย่อ:\*\*\s*\n(.+?)(?=\n\*\*|\n## |$)", auth, re.S)
        why = dict((int(n), clean(t)) for n, t in re.findall(r"^(\d+)\. (.+)$", wm.group(1) if wm else "", re.M))
        key = {n: (a, why.get(n, "")) for n, a in ans.items()}
    letters = "กขคง"
    for q in quiz:
        a, why = key[q["no"]]
        q["ans"] = letters.index(a[0])
        q["why"] = why
    # LO table (first table whose header starts with LO)
    lo = []
    for t in tables(md):
        if t and t[0][0].strip() in ("LO", "รหัส") and len(t[0]) >= 4:
            for r in t[1:]:
                lo.append({"lo": r[0] if r[0].startswith("LO") else f"LO {r[0]}", "text": r[1], "level": r[2], "evidence": r[-1]})
            break
    # glossary
    gsec = section(md, r"^## (?:อภิธานศัพท์|คำศัพท์สำคัญ).*$")
    gl = []
    for t in tables(gsec):
        for r in t[1:]:
            gl.append({"th": r[0], "en": r[1], "def": r[2] if len(r) > 2 else ""})
    data = {"chapter": int(ch[2:]), "title": title, "quiz": quiz, "selfcheck": lo, "glossary": gl, "cases": cases_of(md, auth)}
    OUT.mkdir(exist_ok=True)
    (OUT / f"{ch}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1))
    from collections import Counter
    print(ch, "quiz", len(quiz), Counter(letters[q["ans"]] for q in quiz), "lo", len(lo), "gloss", len(gl))

for ch in sys.argv[1:] or ["ch01", "ch03", "ch04"]:
    run(ch)
