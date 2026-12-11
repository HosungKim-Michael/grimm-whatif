"""대표 이미지(브런치 커버·네이버 블로그 대표 이미지 공용, 1600x900) 렌더러.

사용법: python3 scripts/render_cover.py episodes/NN-슬러그
입력: episodes/NN-슬러그/cover.json
  {"no":"02","if_line":"만약, ... <b>강조</b>?","title":"줄1<br>줄2",
   "stamp":"500원","law":"가상 법률 제2호","sub":"먼저 웃으면 무료"}
출력: out/NN/cover.png, public/NN/cover.jpg
같은 입력이면 같은 결과가 나오도록 글꼴·창 크기를 고정한다.
"""
import json, subprocess, sys, pathlib, shutil
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
FONT = (ROOT / 'fonts').as_uri()
T = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@font-face{font-family:P;src:url('%(F)s/Pretendard-Medium.otf');font-weight:500}
@font-face{font-family:P;src:url('%(F)s/Pretendard-SemiBold.otf');font-weight:600}
@font-face{font-family:P;src:url('%(F)s/Pretendard-ExtraBold.otf');font-weight:800}
@font-face{font-family:P;src:url('%(F)s/Pretendard-Black.otf');font-weight:900}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1600px;height:900px}
body{font-family:P;background:#F3EEE3;color:#1F1D1A;position:relative;overflow:hidden;letter-spacing:-.02em;word-break:keep-all}
.frame{position:absolute;inset:36px;border:3px solid #1F1D1A}.frame:after{content:'';position:absolute;inset:9px;border:1px solid #1F1D1A}
.top{position:absolute;top:84px;left:110px;right:110px;display:flex;justify-content:space-between;font-size:28px;font-weight:600}
.top b{font-weight:800;letter-spacing:.04em}
.rule{position:absolute;top:134px;left:110px;right:110px;height:3px;background:#1F1D1A}
.if{position:absolute;top:220px;left:110px;right:110px;font-size:40px;font-weight:600;color:#5E5850}
.if b{color:#239B47;font-weight:800}
h1{position:absolute;top:290px;left:104px;right:330px;font-size:120px;line-height:1.12;font-weight:900;letter-spacing:-.04em}
.sub{position:absolute;bottom:150px;left:110px;font-size:38px;font-weight:600}
.sub:before{content:'';display:inline-block;width:46px;height:4px;background:#C23A2B;vertical-align:middle;margin-right:18px}
.foot{position:absolute;bottom:80px;left:110px;right:110px;display:flex;justify-content:space-between;font-size:22px;font-weight:500;color:#5E5850}
.stamp{position:absolute;right:150px;top:300px;width:210px;height:210px;border:8px solid #C23A2B;color:#C23A2B;border-radius:22px;display:flex;flex-direction:column;align-items:center;justify-content:center;transform:rotate(-12deg);font-weight:900;opacity:.88}
.stamp b{font-size:58px;line-height:1}.stamp span{font-size:22px;font-weight:800;margin-top:10px;letter-spacing:.06em}
</style></head><body><div class="frame"></div>
<div class="top"><span>그림형제의 “만약에” 스토리</span><b>No.%(no)s</b></div><div class="rule"></div>
<div class="if">%(if_line)s</div><h1>%(title)s</h1>
<div class="stamp"><b>%(stamp)s</b><span>%(law)s</span></div>
<div class="sub">%(sub)s</div>
<div class="foot"><span>※ 이 이야기는 허구입니다. 실재하지 않는 제도입니다.</span><span>글 · 그림형제</span></div>
</body></html>"""


def chrome():
    for n in ("google-chrome", "chrome", "chromium", "msedge"):
        p = shutil.which(n)
        if p:
            return p
    sys.exit("크롬을 찾지 못했습니다")


def main(ep_dir):
    ep_dir = (ROOT / ep_dir) if not pathlib.Path(ep_dir).is_absolute() else pathlib.Path(ep_dir)
    spec = json.loads((ep_dir / 'cover.json').read_text(encoding='utf-8'))
    for k in ("no", "if_line", "title", "stamp", "law", "sub"):
        if not spec.get(k):
            sys.exit(f"cover.json에 {k}가 없습니다")
    no = str(spec['no']).zfill(2)
    spec = dict(spec, no=no, F=FONT)
    out = ROOT / 'out' / no; pub = ROOT / 'public' / no
    out.mkdir(parents=True, exist_ok=True); pub.mkdir(parents=True, exist_ok=True)
    html = out / 'cover.html'; html.write_text(T % spec, encoding='utf-8')
    png = out / 'cover.png'
    subprocess.run([chrome(), '--headless=new', '--disable-gpu', '--no-sandbox', '--hide-scrollbars',
                    '--force-device-scale-factor=1', '--window-size=1600,900', '--allow-file-access-from-files',
                    f'--screenshot={png}', html.as_uri()], check=True, capture_output=True)
    im = Image.open(png)
    if im.size != (1600, 900):
        sys.exit(f"크기 오류: {im.size}")
    im.convert('RGB').save(pub / 'cover.jpg', quality=92)
    print(png, pub / 'cover.jpg')


if __name__ == '__main__':
    main(sys.argv[1])
