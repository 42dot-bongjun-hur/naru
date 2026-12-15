# GitHub Pages 배포

Naru 저장소는 사이트를 빌드해 GitHub Pages에 배포하는 재사용 워크플로
[pages.yml](../.github/workflows/pages.yml)을 제공합니다. 사이트 저장소에는 이
워크플로를 호출하는 짧은 파일만 두면 됩니다.

워크플로는 `actions/configure-pages`가 알려 주는 게시 주소를
`naru build --site-origin`과 `--base-url`에 전달합니다. 사용자 지정 도메인이면
`https://example.com`과 루트 경로로, 프로젝트 사이트면
`https://계정.github.io`와 `/저장소/` 경로로 빌드합니다. 이 값은 배포 빌드에서만
`naru.yml`의 `site_origin`, `base_url`을 덮어쓰므로, 같은 사이트를 원본 저장소와
포크 또는 다른 도메인에 배포해도 `naru.yml`을 고칠 필요가 없습니다.

## 사이트 저장소에서 사용하기

1. 저장소의 **Settings → Pages**에서 **Source**를 **GitHub Actions**로 바꿉니다.
2. `.github/workflows/pages.yml`을 만들고 아래 내용을 넣습니다.

```yaml
name: Deploy site to GitHub Pages

on:
  push:
    branches:
      - main
  workflow_dispatch:

permissions:
  contents: read

# 진행 중인 배포는 끝까지 마치고, 대기 중인 실행만 최신 것으로 바꿉니다.
concurrency:
  group: github-pages
  cancel-in-progress: false

jobs:
  pages:
    permissions:
      contents: read
      pages: write
      id-token: write
    uses: bjnhur/naru/.github/workflows/pages.yml@main
    with:
      site-root: .
      naru-package: naru-sitegen==0.2.1
```

3. `main`에 push하거나 **Actions** 탭에서 워크플로를 수동 실행합니다. 배포가
   끝나면 실행 요약과 `github-pages` 환경에 사이트 주소가 표시됩니다.

`naru.yml`이 저장소 루트가 아닌 폴더에 있다면 `site-root`에 그 폴더를 지정합니다.
빌드 결과는 `site-root` 아래 `_site`에 생성되어 업로드되므로 이 폴더는 커밋하지
않도록 `.gitignore`에 추가하세요.

| 입력 | 기본값 | 설명 |
| --- | --- | --- |
| `site-root` | `.` | `naru.yml`이 있는 폴더입니다. 저장소 루트 기준 상대 경로만 허용합니다. |
| `naru-package` | `naru-sitegen` | Naru를 설치할 pip 요구사항입니다. 예: `naru-sitegen==0.2.1` |
| `python-version` | `3.11` | 빌드에 사용할 Python 버전입니다. |

호출한 워크플로에서는 `page-url` 출력으로 배포된 주소를 받을 수 있습니다.
`site-root`가 저장소 밖을 가리키거나 그 폴더에 `naru.yml`이 없으면 빌드 전에
원인을 표시하고 실패합니다.

### 버전 고정

`@main`은 Naru 저장소의 최신 워크플로를 따릅니다. 이 워크플로가 포함된 릴리스
이후에는 `@v0.2.2`처럼 릴리스 태그나 커밋 SHA를 지정해 원하는 시점에만
갱신하세요. `naru-package`도 사용하는 Naru 버전으로 고정하면 같은 콘텐츠가 같은
결과로 빌드됩니다.

### 사용자 지정 도메인

도메인은 저장소의 **Settings → Pages → Custom domain**에서 설정합니다.
GitHub Actions로 배포하면 사이트에 생성되는 `CNAME` 파일은 도메인 설정에
사용되지 않습니다. 도메인을 설정하면 다음 배포부터 그 주소로 빌드됩니다.

## 포크에서 미리보기

Naru에 기여할 때 자신의 포크에서 예제 사이트를 GitHub Pages로 확인할 수
있습니다. [예제 배포 워크플로](../.github/workflows/deploy-example.yml)는 위
재사용 워크플로를 호출하며, 저장소 종류와 설정에 따라 다음처럼 동작합니다.

- 원본 저장소는 기존처럼 `examples/basic-site`를 배포합니다.
- 포크는 기본적으로 배포를 건너뛰고 실행 요약에 안내를 남깁니다. 따라서 Pages를
  켜지 않은 포크에서도 실패한 실행이 쌓이지 않습니다.

포크에서 미리보기를 켜려면 다음을 설정합니다. 두 설정은 포크 저장소에만 저장되므로
원본 저장소와 PR에는 영향을 주지 않습니다.

1. 포크의 **Settings → Pages**에서 **Source**를 **GitHub Actions**로 바꿉니다.
2. **Settings → Secrets and variables → Actions → Variables**에서 저장소 변수
   `NARU_PAGES_SITE`를 추가하고 배포할 사이트 폴더를 값으로 지정합니다. 예:
   `examples/basic-site`
3. 포크의 `main`에 push하거나 **Actions → Deploy Naru example to GitHub Pages →
   Run workflow**로 실행합니다.

미리보기 주소는 `https://계정.github.io/naru/`입니다. 프로젝트 경로 `/naru/`
아래에 배포되므로 하위 경로 링크도 함께 확인할 수 있습니다.

| `NARU_PAGES_SITE` | 포크의 Pages 설정 | 결과 |
| --- | --- | --- |
| 없음 | 상관없음 | 배포를 건너뛰고 변수 설정 방법을 안내합니다. |
| 있음 | 꺼짐 | 배포를 건너뛰고 Pages 설정 방법을 안내합니다. |
| 있음 | Source가 GitHub Actions | 지정한 사이트를 배포합니다. |
| 있음 | Source가 브랜치 | Source를 GitHub Actions로 바꾸라는 오류로 실패합니다. |

작업 브랜치를 수동 실행으로 배포할 때 `github-pages` 환경의 배포 브랜치 규칙에
막히면 **Settings → Environments → github-pages**에서 그 브랜치를 허용하세요.
원본 저장소에서도 `NARU_PAGES_SITE`를 지정하면 기본 예제 대신 그 사이트를
배포합니다.
