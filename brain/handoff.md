# 인계

갱신: 2026-12-15 / 저장소: `C:\Users\A13582\Documents\GitHub\naru`
(fork 42dot-bongjun-hur/naru, 원본 bjnhur/naru)

## 현재 상태

- 기준은 fork main `2ba866c`(테마 개선, 상단 검색, 프롬프트 8편)이다. 재개 시 `git status`와 대조한다.
- fork 미리보기 https://42dot-bongjun-hur.github.io/naru/ 는 fork main push마다 `examples/prompt-library`를
  배포한다(Pages Source GitHub Actions, 저장소 변수 `NARU_PAGES_SITE`). 변수를 지우면 배포를 건너뛴다.
- 원본 PR bjnhur/naru#3은 fork main을 head로 쓴다(프롬프트 예제, 검색, 복사 버튼, YouTube 카드).
- Pages 표준은 원본 main 기반 브랜치 feat/pages-deploy-standard(2870549, 작업 트리 `..\naru-pages`)에 있고
  원본 PR은 열지 않았다. 필요 없어지면 `git worktree remove ..\naru-pages`로 정리한다.

## 이번 작업: 도메인 공통 가이드

`examples/prompt-library`에 `guide` 분류를 추가했다. 공통 작업 틀, 기억 파일 템플릿, 펌웨어 적용,
작업 인사이트 4편과 버그 재현, 펌웨어 변경 실행, 펌웨어 변경 검토 프롬프트 3편으로 총 15편이다.
표의 짧은 한글 열이 음절 단위로 줄바꿈되던 문제를 `th, td`의 `overflow-wrap: break-word`로 고쳤다.
`naru check`, 내부 링크 469개, Edge 1280px와 390px에서 표와 페이지 넘침, 상단 검색 `펌웨어`를 확인했다.

## 이전 작업: 테마, 검색과 프롬프트 예제 변경

1. 기본형과 문서형의 홈, 공통 본문과 목록, Casper 예제의 사진과 제목 배치를 바꿨다.
2. `search: true`이면 기본 메뉴에서 바로 검색할 수 있다. `?q=`로 검색어를 받아 결과를 표시한다.
3. `examples/prompt-library`에 포크 동기화, 테마 개선, Pages 배포 확인을 추가했다. 총 8편이다.

Ruff와 전체 테스트 94개, `naru check` 통과. 기존 입력 4종의 HTML 59개에서 출력 경로와
검색 메뉴 외 링크를 비교했다. Edge에서 확장한 예제 21개 페이지를 320~1280px의 7개 폭으로 확인했다.
모바일과 데스크톱에서 상단 검색으로 새 글 3편을 열고 복사 요청 문자열을 대조했다(모의 클립보드).

## 남은 판단

- 사용자가 이번 변경의 커밋과 fork main push를 요청했다. push 시 미리보기 자동 배포 대상이며 bjnhur/naru#3에도 들어간다.
- 원본 기여 방식. Pages 표준과 테마 개편은 각각 원본 main 기반 브랜치로 따로 PR을 여는 편이 검토하기 쉽다.
  `brain/`, `taste.md` 같은 개발 기록은 원본 PR에 넣지 않는다.
- Pages 표준 미검증: 원본 저장소에서의 실제 실행, 다른 저장소에서
  `bjnhur/naru/.github/workflows/pages.yml@ref` 호출과 PyPI 설치 경로.
- 테마 미검증: Edge 외 브라우저. 다크 모드는 없다.
- 구형 메타 필드(desc, date, keywords, last_checked, updated_note)는 지금도 거절한다. 실제 과거 자료에 대한 영향은 미확인이다.

## 실행

- 검증: `python -m ruff check src tests`, `python -m unittest discover -s tests -v`
  (설치 없이 돌릴 때는 `$env:PYTHONPATH="$PWD\src"`).
- 미리보기: `python -m naru serve --site-root examples/prompt-library --port 8765`
