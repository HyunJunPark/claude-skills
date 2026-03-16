---
name: stock-video-analyst
description: 주식 관련 YouTube 영상을 분석하여 출연자(패널/게스트/진행자)별 인사이트를 추출하고 Obsidian vault와 메모리에 누적 저장하는 스킬. 같은 게스트가 다른 영상에 다시 등장하면 기존 프로필에 인사이트를 중첩 학습한다. "이 유튜브 영상 분석해줘", "주식 영상 정리해줘", "이 영상에서 게스트 의견 추출해줘", "주식 패널 분석", "증권 방송 영상 학습", "주식 유튜버 인사이트 저장해줘" 등의 요청에 반드시 사용. 주식/투자/증권 관련 YouTube URL이 포함되면 무조건 이 스킬 적용.
---

# Stock Video Analyst

주식 관련 YouTube 영상에서 출연자별 인사이트를 추출하고, 같은 출연자의 인사이트를 여러 영상에 걸쳐 누적 학습하는 스킬.

## 저장 위치

- **Obsidian Vault**: `~/Documents/stock-notes/주식영상분석/`
  - 영상 분석 노트: `videos/[YYYYMMDD]_[제목].md`
  - 게스트 프로필 노트: `guests/[게스트명].md`
- **GitHub**: `stock-notes` 저장소 — `주식영상분석/` 폴더
- **게스트 메모리**: `/Users/jun/.claude/projects/-Users-jun-work-stock-insight/memory/guests/`
  - 인덱스: `guests_index.json`
  - 개별 프로필: `guest_[이름].json`

---

## 실행 절차

### Step 0: 중복 영상 체크

이미 분석한 영상인지 먼저 확인한다.

```bash
grep -rl "<입력된_URL>" ~/Documents/stock-notes/주식영상분석/videos/ 2>/dev/null
```

중복 발견 시 사용자에게 알리고 덮어쓰기/건너뛰기를 선택하게 한다.
중복 없으면 조용히 Step 1로 진행.

---

### Step 1: 자막 추출

```bash
python3 /Users/jun/.claude/skills/ai-study-noter/scripts/get_transcript.py "<youtube_url>"
```

스크립트는 다음 순서로 시도한다:
1. youtube-transcript-api (기존 자막, 한국어 우선)
2. yt-dlp 자막 파일 (VTT/SRT)
3. Gemini API 오디오 전사 (`GEMINI_API_KEY` 또는 `GOOGLE_API_KEY` 필요)

모두 실패 시: "자막 추출에 실패했습니다. 영상 내용을 직접 설명해주세요." 안내 후 중단.

---

### Step 2: 출연자 파악

트랜스크립트에서 다음을 파악한다:

- **진행자(Host)**: 영상을 이끄는 메인 진행자
- **게스트(Guest)**: 초대된 전문가, 애널리스트, 투자자 등
- **패널(Panel)**: 토론 참여자

각 출연자에 대해:
- 이름 (성함)
- 소속 기관/직함 (애널리스트, 펀드매니저, 유튜버, 증권사 등)
- 역할 (진행자/게스트/패널)

출연자를 명확히 식별하기 어려우면 문맥(발언 스타일, 소개 멘트)을 통해 최대한 파악한다.

---

### Step 3: 출연자별 인사이트 추출

각 출연자마다 다음을 추출한다:

**시장 전망:**
- 현재 시장 상황에 대한 견해
- 단기/중기/장기 전망

**종목 의견:**
- 언급한 종목명과 의견 (매수/매도/관망 등)
- 근거와 목표가 (언급된 경우)

**투자 전략:**
- 현재 추천하는 투자 접근법
- 섹터/테마 선호도

**핵심 발언:**
- 인상적이거나 독창적인 발언을 원문 그대로 또는 요약하여 기록

**리스크 요인:**
- 언급한 리스크나 주의사항

---

### Step 4: 기존 게스트 프로필 확인 및 병합

각 출연자에 대해 기존 프로필이 있는지 확인한다:

```bash
cat /Users/jun/.claude/projects/-Users-jun-work-stock-insight/memory/guests/guests_index.json 2>/dev/null
```

**기존 프로필이 있는 경우:**
기존 게스트 JSON 파일을 읽고 새 인사이트를 누적 병합한다:
- 기존 의견과 새 의견을 날짜별로 구분하여 보존
- 의견이 바뀌었다면 변화 추이를 기록
- 반복적으로 언급하는 종목/테마는 강조 표시

**새 게스트인 경우:**
새 프로필을 생성한다.

---

### Step 5: 게스트 메모리 파일 저장

게스트마다 다음 형식으로 JSON 파일을 저장한다:

파일명: `guest_[이름_공백_언더스코어].json`
저장 위치: `/Users/jun/.claude/projects/-Users-jun-work-stock-insight/memory/guests/`

```json
{
  "name": "[이름]",
  "affiliation": "[소속/직함]",
  "role_type": "게스트|진행자|패널",
  "first_seen": "YYYY-MM-DD",
  "last_updated": "YYYY-MM-DD",
  "appearance_count": 1,
  "appearances": [
    {
      "date": "YYYY-MM-DD",
      "video_title": "[영상 제목]",
      "source_url": "[YouTube URL]",
      "market_outlook": "[시장 전망 요약]",
      "stock_picks": [
        {
          "name": "[종목명]",
          "ticker": "[티커/코드 (알 경우)]",
          "opinion": "매수|매도|관망|중립",
          "reason": "[근거]",
          "target_price": "[목표가 (언급된 경우)]"
        }
      ],
      "strategy": "[투자 전략 요약]",
      "key_quotes": ["[핵심 발언 1]", "[핵심 발언 2]"],
      "risk_warnings": ["[리스크 요인]"]
    }
  ],
  "recurring_themes": ["[반복 언급 테마/종목]"],
  "overall_style": "[투자 성향 요약: 공격적/보수적/성장주/가치주 등]"
}
```

`guests_index.json` 업데이트 (없으면 생성):
```json
{
  "guests": [
    {
      "name": "[이름]",
      "affiliation": "[소속]",
      "file": "guest_[이름].json",
      "appearance_count": 1,
      "last_updated": "YYYY-MM-DD"
    }
  ]
}
```

---

### Step 6: Obsidian 노트 저장

**6-1. 영상 분석 노트 저장**

파일명: `videos/[YYYYMMDD]_[간결한_제목].md`

```markdown
---
title: "[영상 제목]"
date: YYYY-MM-DD
source: "[YouTube URL]"
channel: "[채널명]"
tags:
  - 주식영상분석
  - [관련 태그: 시장전망|종목분석|매매전략|경제지표 등]
guests: ["[게스트1]", "[게스트2]"]
---

# [영상 제목]

> **출처**: [채널명]([URL])
> **분석일**: YYYY-MM-DD
> **출연자**: [진행자: 이름] | [게스트: 이름1, 이름2]

## 영상 요약

[2~4문장으로 영상 전체 주제와 핵심 논점 요약]

## 출연자별 인사이트

### [게스트1 이름] — [소속/직함]

**시장 전망:**
[내용]

**주목 종목:**
- **[종목명]**: [의견] — [근거]

**투자 전략:**
[내용]

**핵심 발언:**
> "[발언 내용]"

---

### [게스트2 이름] — [소속/직함]

[동일 구조]

---

## 영상 주요 논점

[출연자들 간의 의견 일치/충돌 지점, 공통 키워드 등]

## 관련 게스트 프로필

- [[guests/[게스트1명]]] — [게스트1 누적 출연 횟수]회 출연
- [[guests/[게스트2명]]] — [게스트2 누적 출연 횟수]회 출연
```

**6-2. 게스트 프로필 노트 저장 (업데이트)**

파일명: `guests/[게스트명].md`
기존 파일이 있으면 새 출연 내용을 추가(append)한다.

```markdown
---
title: "[게스트명] 인사이트 프로필"
affiliation: "[소속/직함]"
tags:
  - 게스트프로필
  - [소속기관명]
last_updated: YYYY-MM-DD
appearance_count: [총 출연 횟수]
---

# [게스트명] — [소속/직함]

## 출연 이력

| 날짜 | 영상 | 주요 의견 |
|------|------|----------|
| YYYY-MM-DD | [[videos/파일명]] | [한 줄 요약] |

## 반복 언급 테마 / 선호 종목

[여러 영상에 걸쳐 반복적으로 언급되는 내용]

## 투자 성향

[보수적/공격적/가치주/성장주/테마주 등 종합 판단]

---

## 출연별 상세 인사이트

### [YYYY-MM-DD] — [영상 제목]

**시장 전망:** [내용]

**주목 종목:**
- **[종목명]**: [의견] — [근거]

**투자 전략:** [내용]

**핵심 발언:**
> "[발언]"

---
```

폴더가 없으면 생성:
```bash
mkdir -p ~/Documents/stock-notes/주식영상분석/videos
mkdir -p ~/Documents/stock-notes/주식영상분석/guests
```

---

### Step 7: GitHub 푸시

```bash
cd ~/Documents/stock-notes
git add "주식영상분석/"
git commit -m "docs: [영상 제목] 분석 추가 및 게스트 프로필 업데이트"
git push origin main
```

브랜치명이 `main`이 아닐 경우 `git branch --show-current`로 확인 후 해당 브랜치로 푸시.

---

### Step 8: 결과 보고

사용자에게 다음을 알린다:
1. 분석한 영상 제목과 채널
2. 파악된 출연자 목록 (이름, 소속, 역할)
3. 각 출연자의 핵심 의견 요약
4. 신규 게스트 vs 기존 게스트 (누적 학습 횟수 포함)
5. 저장된 파일 목록 (Obsidian 경로)
6. GitHub 푸시 결과

---

## 누적 학습 원칙

- 같은 게스트가 재등장하면 **새 인사이트를 기존 프로필에 추가**하되 기존 내용은 절대 덮어쓰지 않는다.
- 의견 변화(예: 이전엔 매수 → 이번엔 매도)가 있으면 변화 추이를 날짜와 함께 명확히 기록한다.
- 게스트 프로필이 3회 이상 누적되면 `overall_style`(투자 성향)을 종합적으로 업데이트한다.
- 트랜스크립트에서 출연자를 확실히 특정할 수 없는 발언은 "불명확" 처리하고 추측하지 않는다.
