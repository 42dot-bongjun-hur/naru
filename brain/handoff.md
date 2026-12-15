# 인계

갱신: 2026-12-15 / 저장소: `C:\Users\A13582\Documents\GitHub\naru`
(fork 42dot-bongjun-hur/naru, 원본 bjnhur/naru)

## 현재 상태

- fork main은 5fbadf7이다. 아래 작업 트리 변경은 커밋하지 않았다. 시작할 때 `git status`로 확인하고 보존한다.
- fork 미리보기 https://42dot-bongjun-hur.github.io/naru/ 는 fork main push마다 `examples/prompt-library`를
  배포한다(Pages Source GitHub Actions, 저장소 변수 `NARU_PAGES_SITE`). 변수를 지우면 배포를 건너뛴다.
- 원본 PR bjnhur/naru#3은 fork main을 head로 쓴다(프롬프트 예제, 검색, 복사 버튼, YouTube 카드).
- Pages 표준은 원본 main 기반 브랜치 feat/pages-deploy-standard(2870549, 작업 트리 `..\naru-pages`)에 있고
  원본 PR은 열지 않았다. 필요 없어지면 `git worktree remove ..\naru-pages`로 정리한다.

## 커밋하지 않은 변경

1. 기본 테마 개편: `src/naru/defaults/`의 naru.css, search.css, youtube.css, `src/naru/theme.py`의
   `DEFAULT_TOKENS`, `examples/prompt-library/assets/copy-code.css`, `docs/themes.md`, `tests/test_build_config.py`.
   - 근거: basic, prompt, casper 예제와 테마 설정이 없는 basic 사본을 변경 전후로 빌드해 비교했다.
     CSS 파일만 달랐고 HTML은 `?v=` 해시와 base URL을 빼면 같았다. Ruff와 unittest 93개가 통과했다.
     Edge로 데스크톱과 모바일 화면을 확인했다.
2. 작업 절차 정리: `AGENTS.md`, `brain/`, `taste.md`를 줄이고 과거 기록을 지웠다. 이유와 복구 방법은
   [결정](decisions.md)의 2026-12-15 항목에 있다.

## 남은 판단

- 커밋과 push 여부. fork main에 push하면 미리보기가 새 테마로 다시 배포되고 bjnhur/naru#3에도 들어간다.
- 원본 기여 방식. Pages 표준과 테마 개편은 각각 원본 main 기반 브랜치로 따로 PR을 여는 편이 검토하기 쉽다.
  `brain/`, `taste.md` 같은 개발 기록은 원본 PR에 넣지 않는다.
- Pages 표준 미검증: 원본 저장소에서의 실제 실행, 다른 저장소에서
  `bjnhur/naru/.github/workflows/pages.yml@ref` 호출과 PyPI 설치 경로.
- 테마 미검증: Edge 외 브라우저. 다크 모드는 없다.
- 구형 메타 필드(desc, date, keywords, last_checked, updated_note)는 지금도 거절한다. 실제 과거 자료에 대한 영향은 미확인이다.
- 후보(필요성 미확인): 태그로 프롬프트 좁혀 보기, 다크 모드.

## 실행

- 검증: `python -m ruff check src tests`, `python -m unittest discover -s tests -v`
  (설치 없이 돌릴 때는 `$env:PYTHONPATH="$PWD\src"`).
- 미리보기: `python -m naru serve --site-root examples/prompt-library --port 8765`
