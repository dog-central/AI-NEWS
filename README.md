# AI NEWS

[뉴스 피드](https://dog-central.github.io/AI-NEWS/) · [RSS](https://dog-central.github.io/AI-NEWS/feed.xml) · [자동 수집 실행 내역](https://github.com/dog-central/AI-NEWS/actions/workflows/news.yml)

게임과 개발 분야의 AI 기사를 모읍니다. 기본 화면은 최근 7일입니다. 분야와 태그를 선택하고 제목·출처를 검색하거나 날짜 범위를 지정할 수 있습니다. 보관함은 이 브라우저에만 저장됩니다.

## 수집과 배포

- GitHub Actions가 매시 17분과 main 푸시, 수동 실행 시 수집합니다. GitHub 사정에 따라 실행은 늦어질 수 있습니다.
- 게임메카, GitHub Changelog, GeekNews와 한국어 Google 뉴스 검색 3개를 읽습니다. 기사 제목, 매체, 원문 또는 뉴스 중계 링크와 발행 시각을 저장합니다. 본문을 복제하지 않습니다.
- 발행 시각 기준으로 최근 31일 이내 피드 항목을 수집합니다. 과거 기록은 보존합니다. 일부 피드 실패는 Actions 경고에 표시됩니다.
- 추적 매개변수를 제거한 URL과 정규화한 제목을 전체 기록과 대조합니다. 같은 분야 내 발행일 차이가 3일 이내면 제목의 글자 조합과 핵심 단어·수치도 비교합니다. 유사도 판정에는 오탐과 누락이 생길 수 있습니다.
- 원본은 한국 시간 기준 `archive/YYYY/MM/DD/HH.json`으로 분할합니다. Pages 빌드 시 `public/data/YYYY-MM-DD.json`으로 묶고 `index.json`에 일별 건수를 기록합니다. `recent.json`은 최신 100건, `feed.xml`은 최신 50건을 제공합니다.
- 수집 작업은 저장소 내장 토큰으로 새 기사만 커밋합니다. 배포 작업에는 Pages와 OIDC 권한만 부여합니다. 외부 API 키는 필요 없습니다.

## 외부 작업에서 뉴스 추가

저장소 쓰기 권한이 있는 작업은 main에 `inbox/YYYY-MM-DD-출처.json` 파일 하나를 새로 추가합니다. 한 파일은 최대 20건의 JSON 배열입니다. 이미 처리한 파일은 덮어쓰지 않습니다. 공개 가능한 기사 정보만 넣고 발행일에 시간대까지 명시합니다. 다음은 형식을 보여주는 예시입니다.

```json
[
  {
    "category": "dev",
    "title": "AI 개발 도구 업데이트 예시",
    "source": "Example",
    "url": "https://example.org/news/123",
    "published": "2026-01-01T15:00:00+09:00",
    "tags": ["AI 코딩", "에이전트"]
  }
]
```

`category`는 `game` 또는 `dev`입니다. 태그를 생략하면 제목에서 추출합니다. 입력 파일과 RSS에 동일한 중복 검사를 적용합니다. 외부 작업은 archive나 배포물을 직접 수정할 필요가 없습니다. 새 분야는 news.py의 CATEGORIES, 분류 규칙, 피드를 확장하면 화면에 탭이 추가됩니다.

## 로컬 실행

Python 3.11 이상과 표준 라이브러리만 사용합니다. 기존 기록을 보려면 수집 단계를 생략할 수 있습니다.

```sh
python -m unittest -v
python news.py collect
python news.py build
python -m http.server 8181 --bind 127.0.0.1 --directory public
```

[로컬 피드 열기](http://127.0.0.1:8181/)
