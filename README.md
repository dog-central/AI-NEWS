# AI Playbook

[활용 가이드](https://dog-central.github.io/AI-NEWS/) · [해외 원문 자료](https://dog-central.github.io/AI-NEWS/#resource/) · [RSS](https://dog-central.github.io/AI-NEWS/feed.xml) · [배포 기록](https://github.com/dog-central/AI-NEWS/actions/workflows/news.yml)

게임을 제작하고 소프트웨어를 개발할 때 AI를 어떻게 활용할지 모아 둡니다. 상황에 맞는 가이드를 고르고 프롬프트를 수정해 복사한 뒤 결과를 예시와 비교하세요.

## 읽기와 검색

- 활용 가이드는 직접 작성한 한국어 실습 노트입니다. 프롬프트와 출력 예시는 설명용입니다. 참고 자료 링크는 기법이나 배경을 확인할 때 사용하세요.
- 원문 자료에는 해외 공식 문서와 기술 블로그를 모았습니다. 원문을 열거나, 작업 환경을 입력한 프롬프트를 복사해 AI 도구에서 사용하세요. 개별 자료에 작성한 적용 팁은 원문을 바탕으로 시도해 볼 연습입니다.
- 게임·개발 분야, 태그와 기간으로 찾을 수 있습니다. 날짜는 한국 시간 기준이며 가이드는 작성일, 원문은 발행일을 사용합니다.
- 보관함은 현재 브라우저에 저장됩니다. 프롬프트 편집 내용은 화면을 새로 고침하면 사라집니다. 복사 버튼은 다른 서비스에 내용을 전송하지 않습니다.

## 선별 기준과 배포

- 게임을 만들거나 개발할 때 바로 시도할 수 있는 구체적인 AI 사용법을 고릅니다. 제품 발표, 투자 소식, 순위와 홍보 글은 제외합니다.
- 해외 개발자 커뮤니티에서 개인 경험과 반론을 확인하고, 기술적 내용은 공식 문서나 구현 사례와 대조합니다. 오래된 글도 지금 적용할 수 있으면 검토합니다.
- 이미 소개한 주제, 작업 방법과 출력 형식을 비교하고 도구 이름만 바꾼 글은 추가하지 않습니다. 같은 ID, 정규화된 제목 또는 같은 프롬프트는 빌드에서 검사합니다.
- GitHub Actions는 main 푸시와 수동 실행 때 테스트, 정적 사이트 빌드, Pages 배포를 수행합니다. 시간별 기사 자동 수집은 중단했습니다. RSS는 가이드를 구독하는 용도로 계속 제공합니다.
- 원본 메타데이터는 한국 시간 기준 `archive/YYYY/MM/DD/HH.json`에 저장합니다. 기존 뉴스는 저장소에 보존하고 새 사이트에는 `kind`가 `resource`인 자료만 게시합니다.
- Pages 빌드는 가이드와 원문 목록을 `guides.json`, `library.json`으로 내보냅니다. `resources/YYYY-MM-DD.json`은 일별 원문, `recent.json`은 최근 원문 100건, `feed.xml`은 가이드와 원문을 합친 최근 50건입니다.

## 편집

- 새 가이드는 [첫 가이드 파일](guides/2026-12-25.json)을 참고해 `guides/YYYY-MM-DD-morning.json`에 배열 형태로 추가합니다. [커뮤니티 가이드 예시](guides/2026-12-25-evening.json)처럼 source와 url에 최초 출처를 적고 references 배열에 추가로 확인한 문서를 적습니다. 각 단계에서 제목과 설명은 |로 구분합니다. 고유 ID는 공유 링크와 보관함에 쓰이므로 유지합니다.
- 원문별 한국어 제목과 적용 팁은 `annotations.json`에 원문 ID를 키로 추가합니다. 별도 편집 전에는 원제와 작업용 프롬프트가 표시됩니다.
- 과거 원문 수집을 재현하는 `python news.py collect`는 수동 도구입니다. 실행하면 archive에 자료가 추가될 수 있습니다. 새 가이드를 게시할 때는 실행할 필요가 없습니다.

## 로컬 실행

Python 3.11 이상이 필요합니다.

```sh
python -m unittest -v
python news.py build
python -m http.server 8181 --bind 127.0.0.1 --directory public
```
