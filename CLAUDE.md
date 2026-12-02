# 「그림형제의 "만약에" 스토리」 제작·승인 운영 절차서

작가: 김호성(필명 그림형제). 매 화를 작가가 **승인한 뒤에만** 게시한다. Claude Code는 제작부터 **게시 예약까지** 맡고, **게시와 성과 수집은 Claude 채팅 쪽 클라우드 예약 작업**이 맡는다. 모든 설명·커밋 메시지는 한국어 존댓말.

## 저장소 원칙 (중요)
- 이 저장소는 **공개**이며 **코드·템플릿·절차서만** 담는다.
- 회차 원고(`episodes/NN-슬러그/episode.json`, `approved.json`)와 카드 이미지(`public/`, `out/`)는 **절대 커밋하지 않는다** (`.gitignore`로 제외, 내 PC에만 보관). 커밋 전 `git status`로 확인한다.
- 비밀값(API 키 등)은 채팅에 받지 말고 `.env`에만 둔다. `.env`는 커밋 금지.

## 구조
```
CLAUDE.md                    이 문서
templates/card.html          카드 공통 틀 (1080×1350, Pretendard)
templates/episode.example.json  episode.json 작성 예시(가상 내용)
scripts/render.py            episode.json → out/NN/*.png, public/NN/*.jpg
scripts/check.py             글자 수·이미지 규격·허구 표시·실제 기관명 검사
scripts/publish_media.py     승인된 카드 4장을 공개 이미지 저장소에 올리고 URL 기록
scripts/urls.py              카드 4장의 공개 URL 목록·접속 확인(HTTP 200)
scripts/approve.py           승인본 고정(approved.json, SHA-256) / --verify 검증
fonts/                       Pretendard(OFL) + 라이선스
episodes/NN-슬러그/episode.json   (로컬 전용) 회차 원고
```
환경: Python 3.12 + Pillow(`pip install pillow`), Chrome 또는 Edge(헤드리스 스크린샷).

## 매 회차 절차
1. **회차 찾기.** 노션 데이터베이스 `그림형제_만약에_콘텐츠목록.csv`(이름 끝에 .csv가 붙어 있음, 데이터 소스 `collection://42a9177a-da7a-802f-bd20-000bde8d6e57`)에서 작가가 지정한 회차를, 지정이 없으면 `상태`가 `게시 예약`·`게시 완료`·`보류`가 아니고 `업로드 예정일`이 가장 가까운 행을 찾는다 (Notion MCP 사용). 회차 제목 칸은 `화수`(title), 보조 칸은 `제목`·`간략 설명`이다. 없으면 작가에게 알리고 멈춘다.
2. **초안 작성.** `templates/episode.example.json`을 복사해 `episodes/NN-슬러그/episode.json`을 만든다.
   - 스레드 본문 `thread`: **500자 이하**. 3인칭 이름 시점, 대사 앞 공백 한 칸, 속말은 작은따옴표, 결말은 해석 없이 대사·동작으로 끊는다.
   - 카드 4장 문구: 1 표지(회차·제목·"만약 ~라면?"·장면 장치), 2 가상 법률 공포문(조항+부칙), 3 인물 어필 말풍선(이름 없이 직업·나이대만), 4 질문+"댓글로 판결해 주세요."+다음 화 예고.
   - 카드 3 말풍선: 대사는 한 줄(`one_line: true`). 마지막 인물처럼 넘치는 대사만 `one_line: false`로 두어 **단어 단위** 줄바꿈(`word-break: keep-all`).
   - 인스타 캡션 `instagram_caption`(페이스북에도 같은 캡션 사용): 첫 줄 훅 + 본문 + 질문 + 해시태그 3~5개(`#그림형제의만약에스토리` 필수).
3. **렌더링·검사.**
   ```
   python scripts/render.py episodes/NN-슬러그
   python scripts/check.py episodes/NN-슬러그
   ```
   `check.py`가 실패하면 고쳐서 다시 돌린다. 디자인(색·크기·글꼴)은 임의로 바꾸지 않는다: 종이색 #F3EEE3, 초록 #239B47, 빨간 도장 #C23A2B.
4. **작가 승인 요청.** 본문 전문, `out/NN/card1~4.png`, 인스타 캡션을 보여 주고 "승인"을 기다린다. 수정 요청이 오면 2~3을 반복한다. **승인 전에는 5 이후를 하지 않는다.**

## 승인 후 절차 (게시 예약)
5. **카드 업로드.** 별도의 공개 이미지 저장소 `HosungKim-Michael/grimm-whatif-media`에 **작가가 승인한 회차의 카드 JPEG만** 올린다. 미승인 회차의 이미지·원고는 절대 올리지 않는다. 이 저장소의 로컬 클론은 `grimm-whatif` 폴더 옆의 `grimm-whatif-media`에 둔다(다른 위치면 환경변수 `MEDIA_DIR`).
   ```
   python scripts/publish_media.py NN
   ```
6. **URL 확인.** 4장 모두 HTTP 200이어야 다음으로 넘어간다. 이어서 승인본을 고정하고 검증한다.
   ```
   python scripts/urls.py NN
   python scripts/approve.py NN --scheduled "YYYY-MM-DDTHH:MM:00+09:00"
   python scripts/approve.py NN --verify
   ```
7. **노션에 승인본 작성.** 해당 회차 페이지 **본문 맨 위**에 아래 형식으로 쓴다. 본문·캡션·URL은 `approved.json`과 **한 글자도 다르지 않게** 넣고, 작성 후 페이지를 다시 읽어 대조한다. 이미 섹션이 있으면(재승인) 새로 덧붙이지 말고 그 섹션을 교체한다.
   ````
   ## 게시 승인본
   승인: 김호성 YYYY-MM-DD
   ### 스레드 본문
   (approved.json의 thread 그대로, 코드 블록)
   ### 인스타·페북 캡션
   (approved.json의 instagram_caption 그대로, 코드 블록)
   ### 이미지 URL
   1. (카드1 JPEG URL)
   2. (카드2 JPEG URL)
   3. (카드3 JPEG URL)
   4. (카드4 JPEG URL)
   ````
8. **상태 변경.** 노션 행의 `상태 = 게시 예약`으로 바꾸고, `업로드 예정일`이 예약 시각(KST)과 같은지 확인해 작가에게 보고한다. 승인 후 내용이 바뀌면 다시 승인받고 5~8을 반복한다.

`상태` 선택지: 아이디어 / 승인 대기 / 게시 예약 / 게시 완료 / 보류.

## 게시와 성과 수집 (Claude Code는 하지 않음)
게시, `게시 완료` 처리, 게시물 ID·링크 기록, 조회수·좋아요·댓글 수집은 모두 클라우드 예약 작업의 몫이다. Claude Code에서는 Windsor 게시 기능을 호출하지 않고, Windows 작업 스케줄러나 `claude -p`로 게시를 예약하지도 않는다(중복 게시 방지).

## 하지 말 것
- 승인 없는 업로드·게시 예약.
- Claude Code에서의 게시(재게시 포함).
- 실제 정부 로고·문장·부처명 사용 (카드는 항상 허구 표시 유지).
- 원고·이미지·비밀값 커밋.
