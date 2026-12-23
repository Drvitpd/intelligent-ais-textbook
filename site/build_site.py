"""Build site/plain/chNN.html (unlocked) and docs/index.html from data/chNN.json.
Each chapter page is then locked with its own chapter code by site/lock.sh (skill chapter-app-access-code)."""
import json, html, re, base64, io
from pathlib import Path

ROOT = Path(__file__).parent
DOCS = ROOT.parent / "docs"
INDEX = (ROOT / "index_template.html").read_text()
STYLE = re.search(r"<style>(.*?)</style>", INDEX, re.S).group(1)
GATE = re.search(r'(<div id="gate".*?</form>\n</div>)', INDEX, re.S).group(1)
SCRIPT = re.search(r"(<script>.*?</script>)", INDEX, re.S).group(1)
FOOT = "<footer>เนื้อหาเป็นการถอดความของคณะผู้เขียน ไม่ใช่ถ้อยคำของมาตรฐาน</footer>"
BOOK = "ระบบสารสนเทศทางบัญชีอัจฉริยะ"

EXTRA = """
div.tw{overflow-x:auto}.guide{white-space:pre-line}div.task{border:1px solid #E3E9F1;border-radius:8px;padding:8px 12px;margin:8px 0}details summary{cursor:pointer;color:#1F3864}pre.code{white-space:pre;max-width:100%;background:#F2F7FB;border:1px solid #E3E9F1;padding:10px;font-size:13px;overflow-x:auto}button.dl{font:inherit;padding:6px 12px;border:1px solid #1F3864;background:#fff;color:#1F3864;border-radius:6px}table.sup{border-collapse:collapse;width:100%;min-width:640px;font-size:.92rem}table.sup th,table.sup td{border-bottom:1px solid #d5deea;padding:.45rem;vertical-align:top;text-align:left}table.sup th{background:#E3E9F1}
nav.tabs{display:flex;flex-wrap:wrap;gap:.4rem;margin:1rem 0}
nav.tabs button{font:inherit;padding:.45rem .8rem;border:1.5px solid #b9c6da;background:#fff;border-radius:999px;color:#1F3864;cursor:pointer}
nav.tabs button[aria-selected=true]{background:#1F3864;color:#fff;border-color:#1F3864}
.pane{display:none}.pane.on{display:block}
.q{border:1px solid #dbe3ee;border-radius:10px;padding:.9rem 1rem;margin:.8rem 0;background:#fff}
.tag{display:inline-block;font-size:.8rem;background:#E3E9F1;border-radius:6px;padding:0 .45rem;margin-right:.3rem}
.opt{display:block;width:100%;text-align:left;font:inherit;margin:.35rem 0;padding:.5rem .7rem;border:1.5px solid #cfd8e6;border-radius:8px;background:#fff;color:#1a2b4a;cursor:pointer}
.opt.ok{background:#EAF3EC;border-color:#2e7d32}.opt.no{background:#FBEBEB;border-color:#b3261e}
.why{display:none;background:#F2F7FB;border-left:4px solid #1F3864;padding:.5rem .7rem;margin-top:.5rem;border-radius:4px}
.score{font-weight:600;margin-top:1rem}
.sc label{display:flex;gap:.6rem;align-items:flex-start;padding:.6rem 0;border-bottom:1px solid #e5eaf2}
.sc input{margin-top:.35rem}.pct{font-weight:600;margin:.6rem 0}
.g input{width:100%;font:inherit;padding:.55rem .7rem;border:1.5px solid #b9c6da;border-radius:8px;margin:.3rem 0 .7rem}
.g dl div{padding:.55rem 0;border-bottom:1px solid #e5eaf2}.g dt{font-weight:600}.g dd{margin:0}.g .en{font-size:.92rem}
a.back{color:#1F3864}
.case{border:1px solid #dbe3ee;border-radius:10px;padding:.9rem 1rem;margin:.8rem 0;background:#fff}
.case h3{font-size:1.05rem;margin:.3rem 0 .5rem;color:#1F3864}
.case .txt{white-space:pre-line}
.case textarea{width:100%;box-sizing:border-box;min-height:7rem;font:inherit;padding:.55rem .7rem;border:1.5px solid #b9c6da;border-radius:8px;margin:.6rem 0}
.reveal{font:inherit;padding:.45rem .9rem;border:1.5px solid #1F3864;background:#fff;color:#1F3864;border-radius:8px;cursor:pointer}
.guide{display:none;background:#EAF3EC;border-left:4px solid #2e7d32;padding:.6rem .8rem;margin-top:.6rem;border-radius:4px}
"""

from PIL import Image
_im = Image.open(DOCS / "assets" / "logo.png"); _im.thumbnail((400, 120))
_buf = io.BytesIO(); _im.save(_buf, "PNG", optimize=True)
LOGO = "data:image/png;base64," + base64.b64encode(_buf.getvalue()).decode()
PLAIN = ROOT / "plain"; PLAIN.mkdir(exist_ok=True)

def page(title, body, script=""):
    return f"""<!DOCTYPE html>
<html lang="th"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<link href="https://fonts.googleapis.com/css2?family=Sarabun:wght@400;600;700&display=swap" rel="stylesheet">
<style>{STYLE}{EXTRA}</style></head>
<body>
{body}
{FOOT}
{script}
</body></html>
"""

CH_JS = r"""<script>
(function(){
 var D=__DATA__, L="กขคง";
 document.querySelectorAll("nav.tabs button").forEach(function(b){b.onclick=function(){
  document.querySelectorAll("nav.tabs button").forEach(function(x){x.setAttribute("aria-selected",x===b)});
  document.querySelectorAll(".pane").forEach(function(p){p.classList.toggle("on",p.id===b.dataset.p)});}});
 var qz=document.getElementById("qz"),done=0,right=0;
 D.quiz.forEach(function(q){
  var d=document.createElement("div");d.className="q";
  d.innerHTML='<div><span class="tag">ข้อ '+q.no+'</span><span class="tag">LO '+q.lo+'</span><span class="tag">'+q.level+'</span></div><p></p>';
  d.querySelector("p").textContent=q.q;
  var w=document.createElement("div");w.className="why";
  q.opts.forEach(function(o,i){var b=document.createElement("button");b.className="opt";b.textContent=L[i]+". "+o;
   b.onclick=function(){if(d.dataset.a)return;d.dataset.a=1;done++;if(i===q.ans)right++;
    b.classList.add(i===q.ans?"ok":"no");d.querySelectorAll(".opt")[q.ans].classList.add("ok");
    w.textContent="เฉลย "+L[q.ans]+" · "+q.why;w.style.display="block";
    if(done===D.quiz.length)document.getElementById("sc").textContent="ได้ "+right+" จาก "+done+" ข้อ";};
   d.appendChild(b);});
  d.appendChild(w);qz.appendChild(d);});
 var K="iais_sc_"+D.chapter, st={};try{st=JSON.parse(localStorage.getItem(K)||"{}")}catch(e){}
 var sc=document.getElementById("self");
 function pct(){var n=D.selfcheck.length,c=0;D.selfcheck.forEach(function(_,i){if(st[i])c++});document.getElementById("pct").textContent="บรรลุแล้ว "+Math.round(100*c/n)+"%";}
 D.selfcheck.forEach(function(s,i){var l=document.createElement("label");var c=document.createElement("input");c.type="checkbox";c.checked=!!st[i];
  c.onchange=function(){st[i]=c.checked;try{localStorage.setItem(K,JSON.stringify(st))}catch(e){}pct();};
  var t=document.createElement("span");t.innerHTML="<b></b> <span></span><br><small></small>";
  t.querySelector("b").textContent=s.lo+" ("+s.level+")";t.querySelector("span").textContent=s.text;t.querySelector("small").textContent="หลักฐาน/หัวข้อ: "+s.evidence;
  l.appendChild(c);l.appendChild(t);sc.appendChild(l);});pct();
 var gl=document.getElementById("gl"),f=document.getElementById("gf2");
 function draw(){var k=f.value.trim().toLowerCase();gl.innerHTML="";D.glossary.forEach(function(g){
  if(k&&(g.th+" "+g.en+" "+g.def).toLowerCase().indexOf(k)<0)return;
  var d=document.createElement("div");d.innerHTML="<dt></dt><dd class='en'></dd><dd></dd>";
  d.querySelector("dt").textContent=g.th;d.querySelectorAll("dd")[0].textContent=g.en;d.querySelectorAll("dd")[1].textContent=g.def;gl.appendChild(d);});}
 f.oninput=draw;draw();
 var cs=document.getElementById("cs"),KC="iais_case_"+D.chapter,ans={};try{ans=JSON.parse(localStorage.getItem(KC)||"{}")}catch(e){}
 (D.cases||[]).forEach(function(c){var d=document.createElement("div");d.className="case";
  d.innerHTML='<div><span class="tag">กรณีศึกษา '+c.no+'</span><span class="tag"></span></div><h3></h3><div class="txt"></div><textarea aria-label="คำตอบของฉัน" placeholder="เขียนคำตอบของตนเองก่อนเปิดแนวตอบ (บันทึกไว้ในเครื่องนี้)"></textarea><button class="reveal" type="button">เปิดแนวตอบและเกณฑ์ให้คะแนน</button><div class="guide"></div>';
  d.querySelectorAll(".tag")[1].textContent=c.lo;if(!c.lo)d.querySelectorAll(".tag")[1].remove();
  d.querySelector("h3").textContent=c.title||("กรณีศึกษา "+c.no);d.querySelector(".txt").textContent=c.text;
  var t=d.querySelector("textarea");t.value=ans[c.no]||"";t.oninput=function(){ans[c.no]=t.value;try{localStorage.setItem(KC,JSON.stringify(ans))}catch(e){}};
  var g=d.querySelector(".guide"),b=d.querySelector(".reveal");g.textContent=c.guidance;
  b.onclick=function(){var on=g.style.display==="block";g.style.display=on?"none":"block";b.textContent=on?"เปิดแนวตอบและเกณฑ์ให้คะแนน":"ซ่อนแนวตอบ";};
  cs.appendChild(d);});
})();
</script>"""

chapters = []
for p in sorted((ROOT / "data").glob("ch*.json")):
    d = json.loads(p.read_text())
    n = d["chapter"]; fn = f"ch{n:02d}.html"
    chapters.append((n, d["title"], fn))
    sp = ROOT / "supplement" / f"ch{n:02d}.json"
    sup = json.loads(sp.read_text()) if sp.exists() else None
    if sup:
        rub = sup.get("rubrics", {})
        for c in d.get("cases", []):
            if c["no"] in rub:
                c["guidance"] += "\n\nเกณฑ์ให้คะแนน\n" + rub[c["no"]]
        d["cases"] = d.get("cases", []) + sup.get("cases_extra", [])
    sup_btn = '\n  <button data-p="t5" aria-selected="false">เนื้อหาเสริม</button>' if sup else ""
    sup_pane = ""
    if sup:
        parts = [f"<p>{html.escape(sup['intro'])}</p>"] + ([sup["html"]] if sup.get("html") else [])
        for tb in sup["tables"]:
            th = "".join(f"<th>{html.escape(h)}</th>" for h in tb["head"])
            trs = "".join("<tr>" + "".join(f"<td>{html.escape(c)}</td>" for c in r) + "</tr>" for r in tb["rows"])
            parts.append(f'<h3>{html.escape(tb["title"])}</h3><div class="tw"><table class="sup"><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>')
        for tk in sup.get("tasks", []):
            parts.append(f'<h3>{html.escape(tk["title"])}</h3>' + "".join(
                f'<div class="task"><p>{html.escape(q["q"])}</p><details><summary>ดูคำตอบ</summary>' + (f'<pre class="code">{html.escape(q["a"])}</pre>' if "\n" in q["a"] else f'<p>{html.escape(q["a"])}</p>') + '</details></div>' for q in tk["items"]))
        for rt in sup.get("rubric_tables", []):
            th = "".join(f"<th>{html.escape(h)}</th>" for h in rt["head"])
            trs = "".join("<tr>" + "".join(f"<td>{html.escape(c)}</td>" for c in r) + "</tr>" for r in rt["rows"])
            parts.append(f'<h3>{html.escape(rt["title"])}</h3><div class="tw"><table class="sup"><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>')
        for i, fb in enumerate(sup.get("files", [])):
            parts.append(f'<h3>{html.escape(fb["title"])}</h3><p>{html.escape(fb.get("note", ""))}</p>'
                         f'<p><button class="dl" data-f="{i}">ดาวน์โหลด {html.escape(fb["filename"])}</button> <span class="dlm" aria-live="polite"></span></p>'
                         + (f'<pre class="code">{html.escape(fb["content"])}</pre>' if fb.get("show") else ""))
        if sup.get("files"):
            parts.append("<script>(function(){var F=" + json.dumps(sup["files"], ensure_ascii=False).replace("</", "<\\/") +
                         ";document.querySelectorAll('button.dl').forEach(function(b){b.addEventListener('click',function(){var f=F[+b.dataset.f];"
                         "var u=URL.createObjectURL(new Blob([f.content],{type:f.mime}));var a=document.createElement('a');a.href=u;a.download=f.filename;"
                         "document.body.appendChild(a);a.click();a.remove();setTimeout(function(){URL.revokeObjectURL(u)},4000);"
                         "b.nextElementSibling.textContent='ถ้าไฟล์ไม่ขึ้น กดอีกครั้ง';});});})();</script>")
        sup_pane = '\n <section class="pane" id="t5">' + "".join(parts) + "</section>"
    body = f"""<main>
 <img class="logo" src="{LOGO}" alt="Dr.VIT &amp; PD">
 <p><a class="back" href="index.html">กลับหน้าแรก</a> · แอปประจำเล่ม {BOOK}</p>
 <h1>{html.escape(d['title'])}</h1>
 <nav class="tabs" role="tablist">
  <button data-p="t1" aria-selected="true">แบบทดสอบ</button>
  <button data-p="t4" aria-selected="false">กรณีศึกษา</button>
  <button data-p="t2" aria-selected="false">ประเมินตนเอง</button>
  <button data-p="t3" aria-selected="false">อภิธานศัพท์</button>{sup_btn}
 </nav>
 <section class="pane on" id="t1"><p>ทำแบบทดสอบในเล่มให้ครบก่อน แล้วกดตัวเลือกเพื่อดูเฉลยและเหตุผล</p><div id="qz"></div><div class="score" id="sc" aria-live="polite"></div></section>
 <section class="pane sc" id="t2"><p>ติ๊กผลลัพธ์การเรียนรู้ที่ทำได้แล้ว (บันทึกไว้ในเครื่องนี้)</p><div id="self"></div><div class="pct" id="pct"></div></section>
 <section class="pane" id="t4"><p>ทำกรณีศึกษาในเล่มหรือเขียนคำตอบในช่องก่อน แล้วจึงเปิดแนวตอบเพื่อเทียบกับเกณฑ์ให้คะแนน</p><div id="cs"></div></section>
 <section class="pane g" id="t3"><input id="gf2" type="search" placeholder="ค้นศัพท์ไทยหรืออังกฤษ" aria-label="ค้นศัพท์"><dl id="gl"></dl></section>{sup_pane}
</main>"""
    (PLAIN / fn).write_text(page(f"{d['title']} · แอปประจำเล่ม", body, CH_JS.replace("__DATA__", json.dumps(d, ensure_ascii=False))))

links = "\n".join(f' <li><a href="{fn}">{html.escape(t)}</a></li>' for _, t, fn in chapters)
idx = re.sub(r"<p>แอปประจำบทอยู่ระหว่างจัดทำ</p>|<h2>แอปประจำบท</h2>\n<ul>.*?</ul>",
             f"<h2>แอปประจำบท</h2>\n<ul>\n{links}\n</ul>", INDEX, flags=re.S)
idx = idx.replace(GATE, "").replace(SCRIPT, "")
idx = idx.replace("<h2>แอปประจำบท</h2>", "<h2>แอปประจำบท</h2>\n<p>แต่ละบทใช้รหัสเข้าแอปของบทนั้น ดูรหัสได้ที่หน้าเปิดบทในตำรา</p>", 1) if "ดูรหัสได้ที่หน้าเปิดบท" not in idx else idx
(DOCS / "index.html").write_text(idx)
print("built", [c[2] for c in chapters])
