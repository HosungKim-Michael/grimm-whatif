"""승인본 고정·검증.

  python scripts/approve.py NN --scheduled "2026-12-04T21:00:00+09:00"   # 승인본 고정 (작가 승인 후에만)
  python scripts/approve.py NN --verify                                  # 예약 게시 직전 해시 검증

고정 내용(episodes/NN-슬러그/approved.json, gitignore 대상): 스레드 본문, 인스타 캡션, 이미지 URL 4개,
본문·캡션·이미지 4장의 SHA-256. --verify 는 로컬 파일과 공개 URL에서 내려받은 실제 파일까지 모두 대조한다.
하나라도 다르면 종료 코드 1 (게시하지 말 것).
"""
import argparse
import datetime
import glob
import hashlib
import json
import pathlib
import sys
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def find_dir(nn: str) -> pathlib.Path:
    hits = sorted(glob.glob(str(ROOT / "episodes" / f"{nn}-*")))
    if not hits:
        sys.exit(f"episodes/{nn}-* 폴더가 없습니다.")
    return pathlib.Path(hits[0])


def fetch(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=30) as r:
        return r.read()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("no", type=int)
    ap.add_argument("--scheduled")
    ap.add_argument("--verify", action="store_true")
    a = ap.parse_args()
    nn = f"{a.no:02d}"
    d = find_dir(nn)
    pub = ROOT / "public" / nn
    ep = json.loads((d / "episode.json").read_text(encoding="utf-8"))
    urls = json.loads((pub / "urls.json").read_text(encoding="utf-8"))
    cards = {f"card{i}": sha((pub / f"card{i}.jpg").read_bytes()) for i in range(1, 5)}

    if not a.verify:
        out = {
            "no": a.no,
            "title": ep["title"],
            "approved_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
            "scheduled_at": a.scheduled,
            "thread": ep["thread"],
            "thread_sha256": sha(ep["thread"].encode("utf-8")),
            "instagram_caption": ep["instagram_caption"],
            "caption_sha256": sha(ep["instagram_caption"].encode("utf-8")),
            "image_urls": [urls[f"card{i}"] for i in range(1, 5)],
            "image_sha256": [cards[f"card{i}"] for i in range(1, 5)],
        }
        (d / "approved.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"고정 완료: {d / 'approved.json'}")
        return

    ap_json = json.loads((d / "approved.json").read_text(encoding="utf-8"))
    bad = []
    if sha(ap_json["thread"].encode("utf-8")) != ap_json["thread_sha256"]:
        bad.append("approved.json 스레드 본문이 고정 해시와 다름")
    if sha(ap_json["instagram_caption"].encode("utf-8")) != ap_json["caption_sha256"]:
        bad.append("approved.json 캡션이 고정 해시와 다름")
    if ep["thread"] != ap_json["thread"]:
        bad.append("episode.json 스레드 본문이 승인본과 다름")
    if ep["instagram_caption"] != ap_json["instagram_caption"]:
        bad.append("episode.json 캡션이 승인본과 다름")
    for i in range(4):
        if cards[f"card{i+1}"] != ap_json["image_sha256"][i]:
            bad.append(f"로컬 card{i+1}.jpg 해시 불일치")
        try:
            if sha(fetch(ap_json["image_urls"][i])) != ap_json["image_sha256"][i]:
                bad.append(f"공개 URL card{i+1} 내용 해시 불일치")
        except Exception as e:  # noqa: BLE001
            bad.append(f"공개 URL card{i+1} 접속 실패: {e}")
    if bad:
        print("[불일치] 게시하지 말고 중단하십시오.")
        for b in bad:
            print(" -", b)
        sys.exit(1)
    print("[일치] 승인본 해시 검증 통과 (본문·캡션·이미지 4장, 공개 URL 포함)")


if __name__ == "__main__":
    main()
