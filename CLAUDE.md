# 「그림형제의 "만약에" 스토리」 제작·게시 운영 절차서

작가: 김호성(필명 그림형제). 매 화를 작가가 **승인한 뒤에만** 스레드·인스타그램·페이스북에 게시하고, 노션 콘텐츠 목록을 갱신한다. 모든 설명·커밋 메시지는 한국어 존댓말.

## 저장소 원칙 (중요)
- 이 저장소는 **공개**이며 **코드·템플릿·절차서만** 담는다.
- 회차 원고(`episodes/NN-슬러그/episode.json`)와 카드 이미지(`public/`, `out/`)는 **절대 커밋하지 않는다** (`.gitignore`로 제외, 내 PC에만 보관). 커밋 전 `git status`로 확인한다.
- 비밀값(API 키 등)은 채팅에 받지 말고 `.env`에만 둔다. `.env`는 커밋 금지.

## 구조
```
CLAUDE.md                    이 문서
templates/card.html          카드 공통 틀 (1080×1350, Pretendard)
templates/episode.example.json  episode.json 작성 예시(가상 내용)
scripts/render.py            episode.json → out/NN/*.png, public/NN/*.jpg
scripts/check.py             글자 수·이미지 규격·허구 표시·실제 기관명 검사
scripts/urls.py              카드 4장의 업로드 URL 목록·접속 확인
fonts/                       Pretendard(OFL) + 라이선스
episodes/NN-슬러그/episode.json   (로컬 전용) 회차 원고
```
환경: Python 3.12 + Pillow(`pip install pillow`), Chrome 또는 Edge(헤드리스 스크린샷).

## 매 회차 절차
1. **오늘 회차 찾기.** 노션 데이터베이스 「그림형제의 "만약에" 스토리 콘텐츠 목록」에서 `업로드 예정일 = 오늘` 그리고 `상태 ≠ 게시 완료`인 행을 찾는다 (Notion MCP 사용). 없으면 작가에게 알리고 멈춘다.
2. **초안 작성.** `templates/episode.example.json`을 복사해 `episodes/NN-슬러그/episode.json`을 만든다.
   - 스레드 본문 `thread`: **500자 이하**. 3인칭 이름 시점, 대사 앞 공백 한 칸, 속말은 작은따옴표, 결말은 해석 없이 대사·동작으로 끊는다.
   - 카드 4장 문구: 1 표지(회차·제목·"만약 ~라면?"·장면 장치), 2 가상 법률 공포문(조항+부칙), 3 인물 어필 말풍선(이름 없이 직업·나이대만), 4 질문+"댓글로 판결해 주세요."+다음 화 예고.
   - 카드 3 말풍선: 대사는 한 줄(`one_line: true`). 마지막 인물처럼 넘치는 대사만 `one_line: false`로 두어 **단어 단위** 줄바꿈(`word-break: keep-all`).
   - 인스타 캡션 `instagram_caption`: 첫 줄 훅 + 본문 + 질문 + 해시태그 3~5개(`#그림형제의만약에스토리` 필수).
3. **렌더링·검사.**
   ```
   python scripts/render.py episodes/NN-슬러그
   python scripts/check.py episodes/NN-슬러그
   ```
   `check.py`가 실패하면 고쳐서 다시 돌린다. 디자인(색·크기·글꼴)은 임의로 바꾸지 않는다: 종이색 #F3EEE3, 초록 #239B47, 빨간 도장 #C23A2B.
4. **작가 승인 요청.** 본문 전문, `out/NN/card1~4.png`, 인스타 캡션을 보여 주고 "승인"을 기다린다. **승인 없이 절대 게시하지 않는다.** 수정 요청이 오면 2~3을 반복한다.
5. **승인 후 이미지 URL 확보.** 인스타그램은 공개 URL의 JPEG만 받는다. 저장소가 이미지를 공개하지 않으므로 Windsor `upload_files`(또는 작가가 허락한 다른 호스팅)로 `public/NN/card1~4.jpg`를 올린다. 올리기 전에 "외부로 업로드됩니다"라고 알리고 작가의 승인을 이미 받은 회차인지 확인한다. 결과 URL을 `public/NN/urls.json`(`{"card1": "...", ...}`)에 저장하고 `python scripts/urls.py NN`으로 4장 모두 HTTP 200인지 확인한다.
6. **게시** (Windsor.ai 커넥터). 쓰기 동작이므로 승인된 최종본만 사용한다.
   - 스레드: `create_image_post` (카드 1 + 본문). 스레드에는 이미지 1장만 올릴 수 있다.
   - 인스타그램: `create_carousel_post` (카드 4장 JPEG + 캡션)
   - 페이스북 페이지: `create_multi_photo_post` (카드 4장 + 캡션)
   - 각 게시물 ID를 기록한다. 한 곳이 실패해도 나머지는 진행하고 실패 내역을 보고한다. 같은 게시를 재시도하기 전에는 **중복 게시 여부를 먼저 확인**한다.
7. **노션 갱신.** `실제 업로드일 = 오늘`, `상태 = 게시 완료`, 게시물 ID·링크 기록.
8. **성과 수집 (주 1회, 월요일).** Windsor `get_fields`로 필드를 확인한 뒤 `get_data`로 스레드·인스타·페북 게시물별 조회 수·좋아요·댓글을 읽어 노션에 기록한다. 숫자를 추정하거나 지어내지 않고, 읽지 못한 값은 빈칸으로 둔다.

## 하지 말 것
- 승인 없는 게시, 임의 재게시.
- 실제 정부 로고·문장·부처명 사용 (카드는 항상 허구 표시 유지).
- 원고·이미지·비밀값 커밋.
