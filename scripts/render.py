"""episode.json -> 카드 4장 (PNG 확인용 + JPEG 게시용).

사용법:  python scripts/render.py episodes/01-subway-seat
출력:    out/NN/card{1..4}.png (확인용), public/NN/card{1..4}.jpg (게시용, 1080x1350, 품질 92)
둘 다 .gitignore 대상이라 저장소에 올라가지 않는다.
"""
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONT_DIR = (ROOT / "fonts").as_uri()
TEMPLATE = (ROOT / "templates" / "card.html").read_text(encoding="utf-8")

CSS = {
    1: """
.kick { position:absolute; top:236px; left:104px; font-size:34px; font-weight:700; color:#239B47; }
.title { position:absolute; top:300px; left:100px; font-size:150px; font-weight:900; line-height:1.08; letter-spacing:-0.05em; }
.sub { position:absolute; top:830px; left:104px; right:104px; font-size:40px; font-weight:500; line-height:1.5; }
.line { position:absolute; left:104px; right:104px; top:1040px; height:14px; background:#239B47; border-radius:7px; }
.stations { position:absolute; left:104px; right:104px; top:1026px; display:flex; justify-content:space-between; }
.st { display:flex; flex-direction:column; align-items:center; width:40px; }
.st i { width:42px; height:42px; border-radius:50%; background:#F3EEE3; border:8px solid #239B47; display:block; }
.st i.on { background:#C23A2B; border-color:#C23A2B; }
.st em { font-style:normal; font-size:22px; font-weight:600; margin-top:14px; white-space:nowrap; }
""",
    2: """
.head { position:absolute; top:214px; left:104px; right:104px; text-align:center; }
.head small { display:block; font-size:32px; font-weight:700; color:#5E5850; letter-spacing:.2em; }
.head h1 { font-size:72px; font-weight:900; margin-top:18px; letter-spacing:-0.04em; }
.law { position:absolute; top:400px; left:120px; right:120px; }
.art { display:flex; gap:26px; margin-bottom:38px; }
.art .n { flex:0 0 auto; font-size:34px; font-weight:800; width:108px; padding-top:2px; }
.art .t { font-size:36px; line-height:1.55; font-weight:500; }
.art .t b { font-weight:800; }
.art .t .k { display:block; font-weight:800; font-size:30px; color:#239B47; margin-bottom:4px; }
.sep { height:2px; background:#1F1D1A; opacity:.25; margin:6px 0 40px; }
""",
    3: """
.time { position:absolute; top:206px; left:104px; font-size:32px; font-weight:700; color:#239B47; }
.h { position:absolute; top:256px; left:104px; right:104px; font-size:56px; font-weight:900; line-height:1.28; letter-spacing:-0.04em; }
.qs { position:absolute; top:470px; left:104px; right:104px; }
.q { background:#FFFDF8; border:2px solid #1F1D1A; border-radius:22px; padding:30px 34px; margin-bottom:28px; }
.q p { font-size:36px; font-weight:600; line-height:1.5; }
.q p.one { white-space:nowrap; }
.q p.wrap { word-break:keep-all; overflow-wrap:normal; }
.q span { display:block; text-align:right; font-size:26px; font-weight:500; color:#5E5850; margin-top:8px; }
""",
    4: """
.big { position:absolute; top:250px; left:104px; right:104px; font-size:104px; font-weight:900; line-height:1.18; letter-spacing:-0.05em; }
.big .g { color:#239B47; }
.cta { position:absolute; top:880px; left:104px; right:104px; font-size:44px; font-weight:700; }
.next { position:absolute; top:1010px; left:104px; right:104px; border-top:3px solid #1F1D1A; padding-top:30px; }
.next small { display:block; font-size:26px; font-weight:700; color:#5E5850; letter-spacing:.12em; }
.next p { font-size:38px; font-weight:800; margin-top:10px; }
""",
}


def inner(ep, i):
    no = f"{ep['no']:02d}"
    if i == 1:
        stations = "".join(
            f'<div class="st"><i class="{"on" if k == ep["station_active"] else ""}"></i><em>{s}</em></div>'
            for k, s in enumerate(ep["stations"])
        )
        return f"""
<div class="kick">{no}화</div>
<div class="title">{"<br>".join(ep["title_lines"])}</div>
<div class="sub">{"<br>".join(ep["if_line"])}</div>
<div class="line"></div>
<div class="stations">{stations}</div>
<div class="stamp" style="right:118px; top:250px;"><b>픽션</b><span>FICTION</span></div>"""
    if i == 2:
        law = ep["law"]
        arts = "".join(
            f'<div class="art"><div class="n">{n}</div><div class="t"><span class="k">{k}</span>{t}</div></div>'
            for n, k, t in law["articles"]
        )
        add_n, add_t = law["addendum"]
        return f"""
<div class="head"><small>{law["label"]}</small><h1>{law["name"]}</h1></div>
<div class="law">
  {arts}
  <div class="sep"></div>
  <div class="art"><div class="n">{add_n}</div><div class="t">{add_t}</div></div>
</div>
<div class="stamp" style="right:110px; bottom:140px; transform:rotate(-12deg) scale(.88);"><b>픽션</b><span>FICTION</span></div>"""
    if i == 3:
        a = ep["appeal"]
        qs = "".join(
            f'<div class="q"><p class="{"one" if q["one_line"] else "wrap"}">“{q["text"]}”</p><span>— {q["who"]}</span></div>'
            for q in a["quotes"]
        )
        return f"""
<div class="time">{a["time"]}</div>
<div class="h">{"<br>".join(a["headline"])}</div>
<div class="qs">{qs}</div>"""
    q = ep["question"]
    return f"""
<div class="big">{"<br>".join(q["big"])}</div>
<div class="cta">{q["cta"]}</div>
<div class="next"><small>다음 화 예고</small><p>{q["next"]}</p></div>"""


def find_browser():
    for name in ("chrome", "google-chrome", "msedge", "chromium"):
        p = shutil.which(name)
        if p:
            return p
    for p in (
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ):
        if os.path.exists(p):
            return p
    sys.exit("Chrome 또는 Edge를 찾지 못했습니다.")


def main():
    if len(sys.argv) != 2:
        sys.exit("사용법: python scripts/render.py episodes/<회차폴더>")
    ep_dir = pathlib.Path(sys.argv[1]).resolve()
    ep = json.loads((ep_dir / "episode.json").read_text(encoding="utf-8"))
    nn = f"{ep['no']:02d}"
    out_png = ROOT / "out" / nn
    out_jpg = ROOT / "public" / nn
    out_png.mkdir(parents=True, exist_ok=True)
    out_jpg.mkdir(parents=True, exist_ok=True)
    browser = find_browser()
    with tempfile.TemporaryDirectory() as tmp:
        for i in range(1, 5):
            html = (
                TEMPLATE.replace("{{FONT_DIR}}", FONT_DIR)
                .replace("{{CARD_CSS}}", CSS[i])
                .replace("{{NO}}", nn)
                .replace("{{IDX}}", str(i))
                .replace("{{INNER}}", inner(ep, i))
            )
            html_path = pathlib.Path(tmp) / f"card{i}.html"
            html_path.write_text(html, encoding="utf-8")
            png = out_png / f"card{i}.png"
            subprocess.run(
                [browser, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                 "--force-device-scale-factor=1", "--window-size=1080,1350",
                 "--allow-file-access-from-files", f"--screenshot={png}", html_path.as_uri()],
                check=True, capture_output=True,
            )
            jpg = out_jpg / f"card{i}.jpg"
            Image.open(png).convert("RGB").save(jpg, "JPEG", quality=92, optimize=True)
            print(jpg)


if __name__ == "__main__":
    main()
