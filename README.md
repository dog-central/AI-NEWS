# AI Playbook

[활용 가이드](https://dog-central.github.io/AI-NEWS/) · [해외 원문 자료](https://dog-central.github.io/AI-NEWS/#resource/) · [RSS](https://dog-central.github.io/AI-NEWS/feed.xml) · [수집 기록](https://github.com/dog-central/AI-NEWS/actions/workflows/news.yml)

게임을 제작하고 소프트웨어를 개발할 때 AI를 어떻게 활용할지 모아 둡니다. 상황에 맞는 가이드를 고르고 프롬프트를 수정해 복사한 뒤 결과를 예시와 비교하세요.

## 읽기와 검색

- 활용 가이드는 직접 작성한 한국어 실습 노트입니다. 프롬프트와 출력 예시는 설명용입니다. 참고 자료 링크는 기법이나 배경을 확인할 때 사용하세요.
- 원문 자료에는 해외 공식 문서와 기술 블로그를 모읍니다. 원문을 열거나, 작업 환경을 입력한 프롬프트를 복사해 AI 도구에서 사용하세요. 개별 자료에 작성한 적용 팁은 원문을 바탕으로 시도해 볼 연습입니다.
- 게임·개발 분야, 태그와 기간으로 찾을 수 있습니다. 날짜는 한국 시간 기준이며 가이드는 작성일, 원문은 발행일을 사용합니다.
- 보관함은 현재 브라우저에 저장됩니다. 프롬프트 편집 내용은 화면을 새로 고침하면 사라집니다. 복사 버튼은 다른 서비스에 내용을 전송하지 않습니다.

## 자동 수집

GitHub Actions가 매시 17분, main 푸시, 수동 실행 때 수집합니다. 실행 시각은 GitHub 사정에 따라 달라질 수 있습니다.

- OpenAI Developers, OpenAI의 게임 제작 사례, AWS for Games, Game Developer, GitHub Blog, Simon Willison, JetBrains, VS Code, NVIDIA, Hugging Face의 공개 피드를 확인합니다.
- 최근 365일 내 글 중 제목에서 AI 기법과 구체적 작업을 찾습니다. 피드별로 조건을 통과한 최신 15건까지 검토합니다. 일반 발표나 홍보성 행사는 제외하며 제목만으로 판별하므로 누락과 오분류가 있을 수 있습니다.
- 전체 기록에서 정규화한 URL과 제목을 대조하고 같은 분야에서 발행일 차이가 3일 이하인 유사 제목도 비교합니다.
- 원본 메타데이터는 한국 시간 기준 `archive/YYYY/MM/DD/HH.json`에 저장합니다. 기존 뉴스는 저장소에 보존하고 새 사이트에는 `kind`가 `resource`인 자료만 게시합니다.
- Pages 빌드는 가이드와 원문 목록을 `guides.json`, `library.json`으로 내보냅니다. `resources/YYYY-MM-DD.json`은 일별 원문, `recent.json`은 최근 원문 100건, `feed.xml`은 가이드와 원문을 합친 최근 50건입니다.

## 편집

- 새 가이드는 [첫 가이드 파일](guides/2026-12-25.json)을 참고해 `guides/YYYY-MM-DD.json`에 배열 형태로 추가합니다. 각 단계에서 제목과 설명은 |로 구분합니다. 고유 ID는 공유 링크와 보관함에 쓰이므로 유지합니다.
- 원문별 한국어 제목과 적용 팁은 `annotations.json`에 원문 ID를 키로 추가합니다. 별도 편집 전에는 원제와 작업용 프롬프트가 표시됩니다.
- 외부 작업은 `inbox/YYYY-MM-DD-출처.json`에 최대 20개의 객체로 구성된 배열을 넣습니다. 각 객체에 `kind` (resource), `category` (game 또는 dev), `title`, `url`, `source`, 시간대가 있는 ISO 8601 `published`, 선택 사항인 `tags` 배열을 넣습니다.
- 가이드 작성과 번역은 자동 수집과 분리했습니다. 자동 수집은 API 키를 사용하지 않습니다.

## 로컬 실행

Python 3.11 이상이 필요합니다. 기존 기록으로 빌드하려면 collect 단계는 생략하세요.

```sh
python -m unittest -v
python news.py collect
python news.py build
python -m http.server 8181 --bind 127.0.0.1 --directory public
```
