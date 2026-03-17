---
name: ai-study-noter
description: AI 관련 자료(YouTube URL, 블로그 URL 등)를 받아 내용을 분석하고 정리하여 Obsidian vault에 마크다운 노트로 저장한 뒤 GitHub에 자동으로 푸시하는 스킬. "이 유튜브 영상 정리해줘", "이 블로그 글 옵시디언에 저장해줘", "이 URL 분석해서 노트 만들어줘", "AI 자료 공부하고 싶어" 등의 요청에 반드시 사용. YouTube URL 또는 블로그/웹페이지 URL이 포함되고 AI 학습/정리/저장 의도가 있으면 무조건 이 스킬 적용.
---

# AI Study Noter

AI 관련 자료를 분석하고 Obsidian 노트로 정리하여 GitHub에 저장하는 스킬.

## 저장 위치

- **Obsidian Vault**: `/Users/jun/Documents/ai-study/`
- **GitHub Remote**: `git@github.com:HyunJunPark/ai-study.git`
- **메모리**: `/Users/jun/.claude/projects/-Users-jun-work-ai-study/memory/`

---

## 실행 절차

### Step 0: 중복 URL 체크

콘텐츠를 추출하기 전에 **이미 저장된 노트인지 먼저 확인**한다.

```bash
grep -rl "<입력된_URL>" /Users/jun/Documents/ai-study/ 2>/dev/null
```

**중복이 발견된 경우:**
1. 사용자에게 아래 형식으로 알린다:

   ```
   ⚠️ 이 URL은 이미 저장된 노트입니다.

   📄 기존 노트: <발견된 파일 경로>
   🔗 URL: <입력된 URL>

   어떻게 할까요?
   1. 덮어쓰기 (overwrite) — 기존 노트를 새 내용으로 교체
   2. 건너뛰기 (skip) — 작업 중단
   ```

2. 사용자의 응답을 기다린다.
   - **"덮어쓰기" / "overwrite" / "1"** → 기존 파일을 삭제하고 Step 1부터 정상 진행
   - **"건너뛰기" / "skip" / "2" / 그 외** → 작업을 중단하고 종료

**중복이 없는 경우:** 아무 안내 없이 Step 1로 진행한다.

---

### Step 1: 콘텐츠 추출

**YouTube URL인 경우:**

```bash
python3 /Users/jun/.claude/skills/ai-study-noter/scripts/get_transcript.py "<youtube_url>"
```

스크립트는 다음 순서로 자막을 시도한다:
1. youtube-transcript-api (기존 자막)
2. yt-dlp 자막 파일
3. Gemini API 오디오 전사 (`GEMINI_API_KEY` 또는 `GOOGLE_API_KEY` 필요)

모두 실패하면 사용자에게 "자막 추출에 실패했습니다. 수동으로 내용을 제공해주세요." 메시지를 출력하고 작업을 중단한다.

**블로그/웹페이지 URL인 경우:**

WebFetch로 페이지 전체 내용을 읽는다. 내용이 불충분하면 WebSearch로 추가 컨텍스트를 보완한다.

WebFetch로 본문을 가져오지 못한 경우(구독/로그인 제한 등):
1. 사용자에게 명확히 알린다: "원문이 구독 제한으로 전체 내용을 가져올 수 없습니다. 본문 내용을 직접 붙여넣어 주시면 완전한 노트를 작성할 수 있습니다."
2. 가져올 수 있는 요약(GeekNews, HN 등 큐레이션 페이지)이 있다면 그것을 활용하되, 노트에 `> ⚠️ 원문 접근 제한으로 요약본 기반으로 작성됨` 경고를 추가한다.

---

### Step 2: 내용 분석

다음 항목을 파악한다:

**AI Agent 종류 식별:**
- 어떤 AI 에이전트/모델이 주제인가? (Claude, GPT, Gemini, LLaMA, 등 — 또는 AI Agent 개념 일반)
- 특정 에이전트 고유 기능인가, 범용 개념인가?

**콘텐츠 목적 분류 (태그 결정의 핵심):**

| 목적 | 태그 |
|------|------|
| 특정 AI 에이전트 소개/비교 | `ai-agent` |
| 신규 기능 발표 또는 소개 | `기능소개` |
| 토큰 절약, 비용 최적화 기법 | `토큰효율화` |
| 스킬/플러그인/익스텐션 소개 | `스킬소개` |
| 에이전트 사용법, 튜토리얼 | `사용법` |
| MCP (Model Context Protocol) | `MCP` |
| 프롬프트 엔지니어링 기법 | `프롬프트엔지니어링` |
| AI 뉴스, 업데이트, 릴리즈 | `AI뉴스` |
| 논문, 연구 결과 | `연구` |
| Claude Code 관련 | `ClaudeCode` |
| 자동화, 워크플로우 | `자동화` |
| Notion 사용법/기능 | `Notion` |
| Obsidian 사용법/기능 | `Obsidian` |
| Google Workspace/CLI | `GoogleWorkspace` |
| AI와 연동 가능한 기타 툴 | `tools` |

여러 태그가 해당하면 모두 붙인다.

**추가로 파악할 항목:**
- 소개하는 새 기능이 있다면: 기능명, 사용법, 장점, 주의사항
- 핵심 인사이트 3~5개
- 실습 가능한 명령어나 코드가 있다면 그대로 보존
- **aliases 후보** (Obsidian 검색 강화용): 주제의 핵심 키워드, 약어, 한글/영문 변형 명칭, 관련 개념어를 2~4개 추출. 예: "CLAUDE.md" → ["클로드 메모리 파일", "컨텍스트 엔지니어링", "Claude MD"]

---

### Step 3: 연관 노트 탐색

노트를 작성하기 전에 vault의 기존 노트들을 읽어 연관성을 파악한다.

```bash
ls /Users/jun/Documents/ai-study/*.md
```

각 기존 노트의 YAML frontmatter(`tags`, `title`)와 본문 첫 부분을 훑어보고, 현재 새 노트와 **주제·태그·AI 모델이 겹치는** 노트를 연관 노트 후보로 선정한다. 연관성 판단 기준:
- 같은 AI 모델(Claude, GPT 등)을 다루는가
- 공통 태그가 1개 이상 있는가
- 내용상 이어서 읽으면 도움이 되는 관계인가 (예: 기능 소개 → 사용법, 토큰 비용 → 토큰 효율화)

연관 노트가 없으면 해당 섹션을 생략한다.

---

### Step 4: 저장 폴더 결정

저장 경로는 **태그 폴더 / AI agent 폴더** 2단계로 결정한다.

**1단계: 태그 → 상위 폴더** (우선순위 순, 여러 태그면 가장 위 항목 선택)

| 태그 | 상위 폴더 |
|------|-----------|
| `Notion`, `Obsidian`, `GoogleWorkspace`, `tools` | `tools/` |
| `사용법`, `ClaudeCode`, `스킬소개`, `MCP`, `자동화` | `tutorials/` |
| `토큰효율화`, `프롬프트엔지니어링`, `연구` | `techniques/` |
| `기능소개`, `AI뉴스` | `features/` |
| `ai-agent` | `agents/` |

**2단계: 주제 → 하위 폴더**

AI agent 또는 툴 이름을 기준으로 결정한다.

| 주제 | 하위 폴더 |
|------|-----------|
| Claude (Anthropic) | `claude/` |
| GPT (OpenAI) | `gpt/` |
| Gemini (Google) | `gemini/` |
| LLaMA / Meta | `llama/` |
| Notion | `notion/` |
| Obsidian | `obsidian/` |
| Google Workspace / CLI | `google/` |
| 여러 agent/툴 비교 또는 범용 개념 | `general/` |

최종 경로 예시: `tools/notion/`, `features/claude/`, `tutorials/general/`

폴더가 없으면 자동 생성한다:
```bash
mkdir -p /Users/jun/Documents/ai-study/<상위폴더>/<하위폴더>
```

---

### Step 5: Obsidian 노트 작성

파일명 규칙: `[YYYYMMDD]_[간결한_제목].md`

예시:
- `tutorials/claude/20260316_Claude_MCP_사용법.md`
- `features/gpt/20260316_GPT4o_새기능_소개.md`
- `techniques/general/20260316_토큰_절약_프롬프트_기법.md`

**노트 형식:**

```markdown
---
title: "[제목]"
date: YYYY-MM-DD
source: "[원본 URL]"
source_type: youtube | blog | article
tags:
  - ai-agent
  - 기능소개
  - [기타 해당 태그들]
aliases:
  - "[핵심 키워드 또는 약어]"
  - "[한글/영문 변형 명칭]"
  - "[관련 개념어]"
---

# [제목]

> **원본 출처**: [제목 또는 사이트명]([URL])
> **작성일**: YYYY-MM-DD
> **채널/저자**: [채널명 또는 저자] (YouTube/블로그의 경우)

## 요약

[2~4문장으로 핵심 내용 요약]

## 주요 내용

### [소주제 1]

...

### [소주제 2]

...

## 핵심 인사이트

- [인사이트 1]
- [인사이트 2]
- [인사이트 3]

## 새 기능 / 사용법 (해당하는 경우)

### [기능명]

**사용법:**
...

**장점:**
...

**주의사항:**
...

## 코드 / 명령어 (해당하는 경우)

```[언어]
[코드 내용]
```

## 관련 노트

- [[연관_노트_파일명_확장자_제외]] — [한 줄 연관성 설명]
- [[또_다른_연관_노트]] — [한 줄 연관성 설명]

## 관련 자료

- [관련 링크 1]
- [관련 링크 2]
```

`관련 노트` 섹션에는 Step 3에서 선정한 연관 노트만 `[[파일명]]` 형식으로 추가한다. 연관 노트가 없으면 섹션 자체를 생략한다.

---

### Step 6: 파일 저장 및 GitHub 푸시

```bash
# Obsidian vault에 저장 (폴더 포함 경로)
[Write tool로 /Users/jun/Documents/ai-study/<폴더>/<파일명>.md 작성]

# GitHub에 푸시
cd /Users/jun/Documents/ai-study
git add "<폴더>/<파일명>.md"
git commit -m "docs: [제목] 노트 추가"
git push origin main
```

브랜치명이 `main`이 아닐 경우 `git branch --show-current`로 확인 후 해당 브랜치로 푸시한다.

---

### Step 7: 메모리에 학습 내용 기록

분석한 내용 중 나중에 참고할 만한 핵심 개념이나 기능은 메모리에 저장한다.

**저장 경로**: `/Users/jun/.claude/projects/-Users-jun-work-ai-study/memory/`
**인덱스 파일**: `/Users/jun/.claude/projects/-Users-jun-work-ai-study/memory/MEMORY.md`

메모리 파일 형식 (`[주제명].md`):

```markdown
---
name: [주제명]
description: [한 줄 설명 — 나중에 관련성 판단에 쓰임]
type: project
---

[핵심 내용 요약]

**Why:** [왜 이게 중요한가]
**How to apply:** [언제 이 지식을 활용할 수 있는가]
```

MEMORY.md에 포인터를 추가한다. 파일이 없으면 새로 생성한다.

저장 기준:
- 새로운 AI 기능이나 개념을 소개한 경우
- 실용적인 사용법이나 팁이 있는 경우
- 나중에 다른 작업에 활용 가능한 인사이트인 경우

단순 뉴스나 반복적인 내용은 메모리 저장을 생략해도 된다.

---

### Step 8: 결과 보고

사용자에게 다음을 알려준다:
1. 저장된 파일명과 경로
2. 붙인 태그 목록과 이유
3. 핵심 인사이트 요약 (3~5개)
4. GitHub 푸시 결과
5. 메모리에 저장한 내용 (저장한 경우)
