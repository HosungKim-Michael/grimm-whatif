"""승인된 회차의 카드 JPEG를 공개 이미지 저장소(grimm-whatif-media)에 올리고 공개 URL을 기록한다.

사용법:  python scripts/publish_media.py 01
전제:    작가가 해당 회차를 이미 승인했다. (승인 전에는 절대 실행하지 않는다.)
         이미지 저장소 로컬 클론이 grimm-whatif 폴더와 같은 위치에 grimm-whatif-media 로 있다.
         (다른 위치면 환경변수 MEDIA_DIR 로 지정)
결과:    public/NN/urls.json 에 {"card1": "https://raw.githubusercontent.com/...", ...} 저장
"""
import json
import os
import pathlib
import shutil
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MEDIA = pathlib.Path(os.environ.get("MEDIA_DIR", ROOT.parent / "grimm-whatif-media"))


def git(*args):
    return subprocess.run(["git", "-C", str(MEDIA), *args], check=True, capture_output=True, text=True,
                          encoding="utf-8", errors="replace").stdout.strip()


def main():
    nn = f"{int(sys.argv[1]):02d}"
    src = ROOT / "public" / nn
    if not MEDIA.exists():
        sys.exit(f"이미지 저장소 클론이 없습니다: {MEDIA}")
    remote = git("remote", "get-url", "origin")
    owner_repo = remote.removesuffix(".git").split("github.com/")[-1].split("github.com:")[-1]
    dst = MEDIA / nn
    dst.mkdir(exist_ok=True)
    for i in range(1, 5):
        shutil.copy2(src / f"card{i}.jpg", dst / f"card{i}.jpg")
    git("add", nn)
    if git("status", "--porcelain", nn):
        git("-c", "user.name=grimm-whatif", "-c", "user.email=noreply@users.noreply.github.com",
            "commit", "-m", f"{nn}화 카드 이미지 (승인 후 게시용)")
    git("push", "origin", "HEAD")  # 이전 실행에서 푸시만 실패한 경우도 다시 올린다
    branch = git("rev-parse", "--abbrev-ref", "HEAD")
    urls = {f"card{i}": f"https://raw.githubusercontent.com/{owner_repo}/{branch}/{nn}/card{i}.jpg" for i in range(1, 5)}
    (src / "urls.json").write_text(json.dumps(urls, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(urls, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
