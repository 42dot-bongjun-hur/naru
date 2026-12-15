# 팀 프롬프트 라이브러리

Markdown과 Git으로 에이전트 작업 틀과 프롬프트를 관리하고 공유하는 예제입니다.
실제 조직의 규정이 아닌, 작업에 맞게 수정해 사용할 시작용 예시입니다.
웹 프론트엔드뿐 아니라 백엔드, 펌웨어, 데이터 작업에도 같은 틀을 쓰는 방법을 함께 담았습니다.

## 실행

Python 3.11 이상이 필요합니다. Naru 저장소 루트에서
[개발 환경](../../CONTRIBUTING.md)을 준비한 후 실행합니다.

```powershell
python -m naru check --site-root examples/prompt-library
python -m naru build --site-root examples/prompt-library --output _site
python -m naru serve --site-root examples/prompt-library --port 8000
```

브라우저에서 http://127.0.0.1:8000/ 을 엽니다.
`serve`는 저장 시 자동 재빌드합니다. 브라우저는 직접 새로 고치며 종료는 Ctrl+C입니다.
상대 출력 경로는 사이트 루트 기준으로 `examples/prompt-library/_site/`입니다.

## 사용과 문서 추가

처음이라면 가이드 분류에서 시작합니다.

- [공통 작업 틀](content/posts/guide/project-framework.md): 정리 → 실행 → 보고와 도메인별로 바꿔 끼울 부분
- [기억 파일 템플릿](content/posts/guide/project-memory-files.md): 지침, 판단 기준, 인계, 결정 파일
- [펌웨어 적용 가이드](content/posts/guide/firmware-guide.md): 검증 사다리와 하드웨어 행동의 경계
- [작업 인사이트](content/posts/guide/lessons-learned.md): 절차를 줄이며 배운 점

준비 / 실행 / 검토 분류 또는 검색에서 프롬프트를 선택합니다.
사용 시점과 필요한 입력을 읽고 코드 블록의 본문을 복사해 사용합니다.
문서 본문의 각 코드 블록에는 JavaScript가 켜져 있으면 `코드 복사` 버튼이 나타납니다.
복사 완료 / 실패 안내를 확인하세요. 권한이 없거나 버튼이 없으면 내용을 직접 선택해 복사합니다.
버튼은 이 예제의 템플릿과 자산에서 제공하며 기존 Markdown을 수정할 필요가 없습니다.
기본 예시로 요구사항 정리, 작업 계획, 실행 지시, 결과 검토, 작업 인계가 있습니다.
모든 단계를 거칠 필요 없이 아래처럼 필요한 작업만 골라 사용할 수도 있습니다.

- 준비: [포크 동기화 점검](content/posts/preparation/fork-sync.md),
  [버그 재현과 원인 좁히기](content/posts/preparation/bug-reproduction.md)
- 실행: [테마 화면 개선](content/posts/execution/theme-refinement.md),
  [펌웨어 변경 실행](content/posts/execution/firmware-change.md)
- 검토: [GitHub Pages 배포 확인](content/posts/review/pages-preview.md),
  [펌웨어 변경 검토](content/posts/review/firmware-review.md)

각 Markdown에는 기존 Naru 메타헤더를 그대로 사용하며,
목적, 사용 시점, 필요한 입력, 프롬프트 본문, 기대 결과, 검수 기준은 본문에 적습니다.
새 필수 메타 필드나 별도 문법은 없습니다.
기존 문서를 복사해 새 slug로 작성하고 상대 문서 링크와 날짜를 확인하세요.

Git 공유 전에는 status, 기존 파일 diff와 추적하지 않는 새 파일 본문도 확인합니다.
생성된 `_site/`는 직접 수정하거나 커밋하지 않습니다.
커밋, 푸시와 자동 배포는 이번 로컬 실습에 포함하지 않습니다.

## 검색과 검수

설정의 `search: true`로 제목과 본문의 연속 문자열을 검색합니다.
어느 글에서든 상단 검색창에 `하위 경로`를 입력하고 Enter를 누르면 배포 확인 예시를 찾을 수 있습니다.
예를 들어 `요구사항`, `되돌릴 수 있는 변경`, `Git`과 `git`을 입력해 봅니다.
영문 대소문자는 구분하지 않으며 여러 단어는 입력한 순서와 공백대로 일치해야 합니다.
입력 앞뒤 공백은 무시합니다. 초성, 형태소와 유사어 검색은 제공하지 않습니다.
검색은 브라우저에서 동작하므로 JavaScript를 켜야 합니다.

각 문서의 링크와 제목 앵커를 눌러 보고 Markdown의 문장을 수정한 뒤
미리보기와 검색에 반영되는지 확인합니다. 연습 변경은 검수 후 복원합니다.
이 README와 brain은 사이트 콘텐츠에 포함되지 않습니다.
게시 주소와 접근 제한은 실제 배포 시 별도로 정합니다.

## 유튜브 참고 자료

단독 문단에 아래 링크를 작성하면 썸네일과 제목을 표시하고, 재생을 누를 때 문서 안에서 엽니다.

```markdown
[YouTube 썸네일: 참고 영상](https://youtu.be/VIDEO_ID?t=1m30s)
```

`VIDEO_ID`는 실제 영상 ID로 바꿉니다. 기존 `YouTube 미리보기:` 문법은 플레이어를 바로
표시하는 방식으로 유지합니다. 일반 링크와 코드 블록 안 문법 예시는 바꾸지 않습니다.
이미지나 재생이 안 되면 `YouTube에서 열기`를 사용하세요. 기능 사용에는 브라우저의 외부
이미지 / 영상 연결이 필요하지만 빌드에는 네트워크나 새 필수 설정이 필요하지 않습니다.
