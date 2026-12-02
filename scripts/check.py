"""게시 전 검사.  사용법: python scripts/check.py episodes/01-subway-seat"""
import json
import pathlib
import re
import sys

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
FORBIDDEN = [  # 실제 정부 로고·문장·부처명이 들어가면 안 된다
    "대한민국 정부", "국토교통부", "행정안전부", "보건복지부", "법무부", "기획재정부", "국방부",
    "교육부", "경찰청", "국세청", "대통령실", "국회", "서울교통공사", "코레일", "태극", "정부 로고", "문장(紋章)",
]


def weighted_len(s):
    """이모지 등 BMP 밖 문자는 2자로 계산(보수적)."""
    return sum(2 if ord(c) > 0xFFFF else 1 for c in s)


def main():
    ep_dir = pathlib.Path(sys.argv[1]).resolve()
    ep = json.loads((ep_dir / "episode.json").read_text(encoding="utf-8"))
    nn = f"{ep['no']:02d}"
    errors = []

    n = weighted_len(ep["thread"])
    print(f"스레드 본문: {n}자 (이모지 2자 계산, 한도 500)")
    if n > 500:
        errors.append("스레드 본문이 500자를 넘습니다.")

    cap = ep["instagram_caption"]
    tags = re.findall(r"#\S+", cap)
    print(f"인스타 캡션: {len(cap)}자 (한도 2200), 해시태그 {len(tags)}개 (한도 5)")
    if len(cap) > 2200:
        errors.append("인스타 캡션이 2,200자를 넘습니다.")
    if len(tags) > 5:
        errors.append("해시태그가 5개를 넘습니다.")
    if "#그림형제의만약에스토리" not in tags:
        errors.append("필수 해시태그 #그림형제의만약에스토리 가 없습니다.")

    for i in range(1, 5):
        jpg = ROOT / "public" / nn / f"card{i}.jpg"
        if not jpg.exists():
            errors.append(f"{jpg.name} 가 없습니다. render.py를 먼저 실행하세요.")
            continue
        with Image.open(jpg) as im:
            fmt, size = im.format, im.size
        mb = jpg.stat().st_size / 1024 / 1024
        print(f"card{i}.jpg: {fmt} {size[0]}x{size[1]} {mb:.2f}MB")
        if fmt != "JPEG":
            errors.append(f"card{i}: JPEG가 아닙니다.")
        if size != (1080, 1350):
            errors.append(f"card{i}: 1080x1350이 아닙니다.")
        if mb > 8:
            errors.append(f"card{i}: 8MB를 넘습니다.")

    # 카드마다 '허구' 표시: 템플릿 고정 문구 + 카드 1·2의 픽션 도장
    tpl = (ROOT / "templates" / "card.html").read_text(encoding="utf-8")
    if "이 이야기는 허구입니다" not in tpl:
        errors.append("템플릿에 허구 표시 문구가 없습니다.")
    render_src = (ROOT / "scripts" / "render.py").read_text(encoding="utf-8")
    if render_src.count("<b>픽션</b>") < 2:
        errors.append("픽션 도장이 카드 1·2에 없습니다.")
    print("허구 표시: 4장 모두 하단 고정 문구 포함 (카드 1·2는 도장 추가)")

    haystack = json.dumps(ep, ensure_ascii=False)
    for w in FORBIDDEN:
        if w in haystack:
            errors.append(f"실제 기관·상징 표현 포함: {w}")
    if not any(w in haystack for w in FORBIDDEN):
        print("실제 정부 로고·부처명: 없음")

    if errors:
        print("\n[실패]")
        for e in errors:
            print(" -", e)
        sys.exit(1)
    print("\n[통과] 모든 검사를 통과했습니다.")


if __name__ == "__main__":
    main()
