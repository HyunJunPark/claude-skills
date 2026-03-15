---
name: chart-trading-learner
description: YouTube 영상 URL을 받아 해당 영상에서 설명하는 차트 매매법(기술적 분석, 매수/매도 신호, 지표 활용법, 캔들 패턴, 이동평균선, RSI/MACD 등)을 분석하고 구조화하여 메모리에 저장하는 스킬. "이 유튜브 영상에서 매매법 학습해줘", "이 URL 차트 분석법 저장해줘", "영상에서 배운 매매법 기억해줘", "유튜브 링크 분석해서 매매 전략 저장" 등의 요청에 반드시 사용. YouTube URL이 포함된 경우 차트/매매/주식 관련 내용이면 무조건 이 스킬 적용.
---

# Chart Trading Learner

YouTube 영상에서 차트 매매법을 추출하고 구조화하여 저장하는 스킬.

## 목표

영상 트랜스크립트에서 실제로 실천 가능한 차트 매매 전략을 추출하여, 이후 특정 주식 분석에 재사용할 수 있도록 메모리에 저장한다.

## 저장 위치

학습된 매매법은 다음 경로에 저장:
- 메서드 파일: `/Users/jun/.claude/projects/-Users-jun-work-stock-recommend/memory/chart_trading/`
- 인덱스: `/Users/jun/.claude/projects/-Users-jun-work-stock-recommend/memory/chart_trading/methods_index.json`
- 메모리 포인터: `/Users/jun/.claude/projects/-Users-jun-work-stock-recommend/memory/MEMORY.md`

## 실행 절차

### Step 1: 자막 추출

스크립트를 실행하여 영상의 자막/트랜스크립트를 가져온다:

```bash
python3 /Users/jun/.claude/skills/chart-trading-learner/scripts/get_transcript.py "<youtube_url>"
```

스크립트는 다음 순서로 자막 추출을 시도한다:
1. **youtube-transcript-api**: YouTube에 등록된 자막(수동/자동 생성) 우선 사용
2. **yt-dlp 자막 파일**: VTT/SRT 파일 다운로드
3. **Gemini API 오디오 전사**: 위 두 방법 모두 실패 시, 오디오를 다운로드하여 Gemini가 직접 전사

> Gemini API 사용을 위해 `GEMINI_API_KEY` 또는 `GOOGLE_API_KEY` 환경변수가 필요하다.
> 키가 없으면 사용자에게 안내: "Gemini API 키가 없어 자동 전사가 불가합니다. `export GEMINI_API_KEY=...`로 설정해주세요."

스크립트가 완전히 실패하면:
1. WebFetch로 YouTube 페이지 설명(description) 활용
2. 사용자에게 영상 내용을 직접 설명해달라고 요청

### Step 2: 매매법 분석 및 구조화

트랜스크립트에서 다음 요소들을 추출하여 구조화한다:

**반드시 파악할 항목:**
- **전략명**: 이 매매법의 이름이나 핵심 개념 (없으면 직접 명명)
- **적용 대상**: 어떤 주식/시장/타임프레임에 적합한지
- **핵심 원리**: 이 매매법의 근거와 논리

**매수 조건 (Entry Rules):**
- 어떤 상황/신호에서 매수하는가
- 사용하는 지표와 설정값 (예: RSI 30 이하, 이동평균선 골든크로스)
- 캔들 패턴이나 차트 형태

**매도 조건 (Exit Rules):**
- 익절 조건 (목표 수익률 또는 신호)
- 손절 조건 (손실 한도 또는 신호)
- 추세 전환 신호

**사용 지표:**
- 지표명, 설정값, 해석 방법

**리스크 관리:**
- 포지션 크기, 분할 매수/매도, 손절 기준

**주의사항:**
- 이 매매법이 통하지 않는 시장 조건
- 흔한 실수나 함정

### Step 3: 메모리 파일 생성

분석한 내용을 다음 형식으로 저장한다:

파일명: `method_[YYYYMMDD]_[간단한_전략명].json`

```json
{
  "id": "[고유ID]",
  "source_url": "[YouTube URL]",
  "video_title": "[영상 제목]",
  "channel": "[채널명]",
  "learned_date": "[YYYY-MM-DD]",
  "strategy_name": "[매매법 이름]",
  "summary": "[한 문장으로 요약]",
  "applicable_markets": ["KOSPI", "KOSDAQ", "US stocks", ...],
  "timeframes": ["일봉", "주봉", "60분봉", ...],
  "core_principle": "[핵심 원리 설명]",
  "indicators": [
    {
      "name": "[지표명]",
      "settings": "[설정값]",
      "interpretation": "[해석 방법]"
    }
  ],
  "entry_rules": [
    {
      "condition": "[매수 조건]",
      "details": "[상세 설명]"
    }
  ],
  "exit_rules": {
    "take_profit": "[익절 조건]",
    "stop_loss": "[손절 조건]",
    "other": "[기타 청산 조건]"
  },
  "chart_patterns": ["[패턴명 및 설명]"],
  "risk_management": "[리스크 관리 원칙]",
  "best_market_conditions": "[이 전략이 잘 통하는 시장 조건]",
  "avoid_conditions": "[이 전략을 피해야 하는 조건]",
  "key_insights": ["[핵심 인사이트 1]", "[핵심 인사이트 2]"],
  "raw_notes": "[추가로 기억할 내용]"
}
```

### Step 4: 인덱스 업데이트

`methods_index.json`에 새 항목 추가 (없으면 생성):

```json
{
  "methods": [
    {
      "id": "[ID]",
      "file": "[파일명]",
      "strategy_name": "[전략명]",
      "summary": "[한 줄 요약]",
      "learned_date": "[날짜]",
      "source_url": "[URL]"
    }
  ]
}
```

### Step 5: MEMORY.md 업데이트

`/Users/jun/.claude/projects/-Users-jun-work-stock-recommend/memory/MEMORY.md`에 포인터 추가.
파일이 없으면 새로 생성한다.

### Step 6: 학습 결과 MD 파일 저장 (필수)

학습 내용을 현재 작업 디렉토리에 MD 파일로 저장한다:

- **파일명 형식**: `학습_[전략명]_[YYYYMMDD].md`
- **저장 위치**: 현재 작업 디렉토리 (pwd 기준)
- **예시**: `학습_컵위드핸들_20260314.md`

**MD 파일 내용 형식:**
```markdown
# [전략명] 학습 노트

**출처**: [영상 제목] — [채널명]
**학습일**: [날짜]
**영상 URL**: [URL]

## 핵심 원리
...

## 매수 조건
...

## 매도/청산 조건
...

## 사용 지표
...

## 리스크 관리
...

## 주의사항
...

## 핵심 인사이트
...
```

### Step 7: 학습 결과 보고

사용자에게 다음을 알려준다:
1. 어떤 매매법을 학습했는지 (전략명, 핵심 원리)
2. 주요 매수/매도 신호 요약
3. 사용 지표 목록
4. 저장된 파일 위치 (메모리 JSON + 현재 디렉토리 MD)
5. "이제 `chart-trading-advisor` 스킬로 특정 주식에 적용할 수 있습니다" 안내

## 품질 기준

- 단순히 영상 내용을 요약하는 것이 아니라 **실제 실행 가능한 규칙**으로 구조화해야 한다
- 모호한 표현("좋을 때 사라", "떨어지면 팔아라")은 구체적인 조건으로 변환
- 지표 설정값이 언급되면 반드시 기록
- 영상에서 명시적으로 언급하지 않은 내용은 추측하지 말고 "영상에서 미언급" 표시
