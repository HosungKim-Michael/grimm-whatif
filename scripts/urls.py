"""게시용 이미지 파일·공개 URL 목록 출력.  사용법: python scripts/urls.py 01

공개 저장소에는 카드 이미지를 올리지 않는다. 그래서 URL은 Windsor upload_files로 업로드한 뒤
결과 URL을 public/NN/urls.json (gitignore 대상)에 기록해 두고, 이 스크립트가 읽어 보여 준다.
형식: {"card1": "https://...", "card2": "...", "card3": "...", "card4": "..."}
"""
import json
import pathlib
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
nn = f"{int(sys.argv[1]):02d}"
d = ROOT / "public" / nn
urls = json.loads((d / "urls.json").read_text(encoding="utf-8")) if (d / "urls.json").exists() else {}
bad = 0
for i in range(1, 5):
    f = d / f"card{i}.jpg"
    u = urls.get(f"card{i}")
    status = "URL 없음(업로드 필요)"
    if u:
        try:
            status = f"HTTP {urllib.request.urlopen(urllib.request.Request(u, method='HEAD'), timeout=20).status}"
        except Exception as e:  # noqa: BLE001
            status = f"접속 실패: {e}"
    if status != "HTTP 200":
        bad += 1
    print(f"card{i}: {f} (존재={f.exists()}) -> {u or '-'} [{status}]")
sys.exit(1 if bad else 0)
