---
name: chart-trading-advisor
description: chart-trading-learner로 학습하고 저장된 차트 매매법을 특정 주식에 적용하여 상세한 매매 분석 및 시그널을 제공하는 스킬. "삼성전자 차트 분석해줘", "AAPL 차트 분석", "카카오 차트 분석해줘", "이 주식 차트 분석 부탁해", "배운 매매법으로 차트 분석해줘" 등 반드시 **"차트 분석"이라는 표현이 포함된 요청에만** 사용. "차트 분석" 언급 없이 단순히 주식명/티커만 언급하거나 영상 분석/게스트 의견 요청은 이 스킬을 발동하지 않는다.
---

# Chart Trading Advisor

저장된 차트 매매법을 특정 주식에 적용하여 상세한 매매 분석을 제공하는 스킬.

## 실행 원칙

- **사용자 승인 요청 금지**: 분석 과정에서 "이렇게 진행할까요?", "계속할까요?" 등 중간 확인을 절대 요청하지 않는다. Step 1~5를 사용자 개입 없이 처음부터 끝까지 자동으로 실행한다.
- **파일 읽기 전 확인 금지**: method JSON 파일 읽기, 스크립트 실행, MD 저장 등 모든 작업을 중단 없이 진행한다.

## 목표

chart-trading-learner로 학습/저장된 매매법을 기반으로, 특정 주식의 현재 상태를 분석하고 구체적인 매매 판단 근거를 제공한다. 분석 결과는 반드시 MD 파일로 저장한다.

## 저장된 매매법 위치

- 인덱스: `/Users/jun/.claude/projects/-Users-jun-work-stock-recommend/memory/chart_trading/methods_index.json`
- 상세 파일: `/Users/jun/.claude/projects/-Users-jun-work-stock-recommend/memory/chart_trading/method_*.json`

## 실행 절차

### Step 1: 학습된 매매법 전체 로드 (필수)

1. `methods_index.json` 읽기 — 저장된 모든 매매법 목록 확인
2. **인덱스의 모든 `file` 필드를 순회하여 각 `method_*.json` 파일을 전부 읽는다.**
   - 요약(summary)만 보는 것은 금지 — 반드시 각 JSON 파일의 `entry_rules`, `exit_rules`, `chart_patterns`, `avoid_conditions`, `key_insights`를 직접 읽어야 한다.
   - 파일이 많을 경우 병렬로 읽어 효율을 높인다.
3. 사용자가 특정 매매법을 지정한 경우: 해당 파일만 상세 분석에 사용하되, 나머지도 모두 읽어 교차 검토한다.
4. 사용자가 지정하지 않은 경우: 전체 매매법을 모두 적용하여 현재 종목에 해당하는 패턴을 찾는다.

저장된 매매법이 없으면:
> "아직 학습된 차트 매매법이 없습니다. YouTube URL을 공유해주시면 먼저 매매법을 학습하겠습니다."

> ⚠️ **중요**: `methods_index.json`의 summary만 보고 분석하는 것은 불완전한 분석이다. 반드시 각 method JSON 파일을 직접 읽어 `entry_rules`의 세부 조건, `avoid_conditions`, `chart_patterns`를 확인한 뒤 분석을 진행해야 한다.

### Step 2: pykrx로 주식 데이터 수집

다음 스크립트를 실행하여 주가 데이터를 가져온다:

```bash
python3 /Users/jun/.claude/skills/chart-trading-advisor/scripts/get_stock_data.py "<종목명 또는 티커>"
```

스크립트가 반환하는 주요 데이터:
- `current_price`: 현재가
- `high_52w` / `low_52w`: 52주 최고/최저 (날짜 포함)
- `prev_high` / `prev_high_date`: 전고점
- `distance_from_high_pct`: 전고점 대비 현재 위치 (%)
- `trend`: 추세 정보 (uptrend/downtrend/sideways, MA20/MA60/MA120)
- `key_highs` / `key_lows`: 최근 주요 고점/저점 리스트
- `recent_daily`: 최근 60일 일봉 OHLCV
- `recent_weekly`: 최근 26주 주봉 OHLCV

스크립트 실패 시 (상장폐지, 네트워크 오류 등) 사용자에게 직접 수치 입력 요청.

### Step 3: 매매법 적용 분석

**Step 1에서 읽은 각 method JSON 파일의 실제 필드를 기준으로** 현재 주식 상태에 대입하여 분석한다.
summary나 기억에 의존하지 말고, 로드한 JSON의 `entry_rules[].condition`, `entry_rules[].details`, `chart_patterns`, `avoid_conditions`, `key_insights`를 직접 인용하여 체크한다.

**분석 프레임워크:**

#### 현재 상태 진단
- 추세: MA 데이터 기반 (상승/하락/횡보)
- MA5/MA10/MA20/MA60/MA120/MA240 대비 현재가 위치
- 전고점 대비 현재 위치 (%)

#### 전체 매매법 스크리닝 (필수)
로드한 모든 매매법에 대해 현재 종목과의 적합도를 빠르게 스크리닝한다:
```
method_001 컵위드핸들: [적합 / 부적합 / 검토 필요] — 이유
method_002 3묶음 조정: [적합 / 부적합 / 검토 필요] — 이유
...
```
→ "적합" 또는 "검토 필요"로 분류된 매매법만 아래 상세 분석 진행

#### 상세 분석 (적합 매매법만)
각 매매법 JSON의 `entry_rules`를 하나씩 점검:
```
[매매법명]
entry_rules[0].condition: [조건 내용] → ✅충족 / ❌미충족 / ⚠️부분충족
entry_rules[0].details 기준: [실제 주가 데이터와 대조]
entry_rules[1].condition: [조건 내용] → ...
avoid_conditions: [해당 여부 확인]
```

#### 리스크 평가
- 각 매매법 JSON의 `avoid_conditions` 항목을 직접 확인하여 해당 여부 체크

### Step 4: 종합 판단 작성

아래 형식으로 분석을 작성한다:

```markdown
# [주식명]([티커]) 차트 분석

**적용 매매법**: [전략명] (학습 출처: [영상 제목])
**현재 주가**: [가격]원 | **분석 시점**: [날짜]

## 현재 상태 요약
[2-3줄]

## 주요 가격 레벨
| 구분 | 가격 | 날짜 |
...

## 컵위드핸들 패턴 분석
### 패턴 체크리스트
| 조건 | 상태 | 근거 |
| 전고점(A) 형성 | ✅/❌/⚠️ | ... |
...

## 종합 판단
**[매수 적극 고려 / 매수 대기 / 관망 / 매도 고려 / 접근 금지]**

## 구체적 시나리오
- **매수 타점**: ...
- **익절 목표**: ...
- **패턴 무효화 기준**: ...

## 주의사항
...

> ⚠️ 이 분석은 교육/참고 목적이며 투자 권유가 아닙니다.
```

### Step 5: MD 파일로 저장 (필수)

분석 결과를 반드시 Obsidian vault의 주식분석 폴더에 MD 파일로 저장한다:

- **파일명 형식**: `[종목명]_분석_[YYYYMMDD].md`
- **저장 위치**: `/Users/jun/Documents/stock-notes/주식분석/`
- **예시**: `삼성전자_분석_20260314.md`, `005930_분석_20260314.md`

저장 후 git commit + push를 실행한다:

```bash
cd ~/Documents/stock-notes && git add 주식분석/[파일명] && git commit -m "분석: [종목명] [YYYYMMDD]" && git push
```

저장 및 push 완료 후 텔레그램으로 분석 요약을 전송한다:

```bash
python3 /Users/jun/.claude/skills/chart-trading-advisor/scripts/send_telegram.py "📊 *[종목명]([티커]) 분석 완료*

📅 분석일: [YYYYMMDD]
💰 현재가: [현재가]원
📈 전고점: [전고점]원 ([전고점대비%]%)

🔍 *종합 판단*: [매수 적극 고려 / 매수 대기 / 관망 / 매도 고려]

✅ *적합 매매법*: [적합 매매법 목록]
🎯 *매수 타점*: [매수 타점]
🛑 *손절 기준*: [손절 기준]

📁 https://github.com/HyunJunPark/stock-notes/blob/main/주식분석/[파일명]"
```

전송 실패 시 무시하고 사용자에게 파일 저장 및 push 완료만 안내한다.

사용자에게 안내:
> "분석 결과를 `[파일명]`에 저장하고 GitHub에 push했습니다. 텔레그램으로도 요약을 전송했습니다."

## 복수 매매법 적용 시

여러 매매법을 동시에 적용할 경우:
1. 각 매매법별로 분석 결과를 제시
2. 신호 일치 여부 확인 → 일치하면 신뢰도 상승 표시
3. 충돌하면 각 관점 차이 설명

## 면책 안내

항상 마지막에 포함:
> ⚠️ 이 분석은 교육/참고 목적이며 투자 권유가 아닙니다. 실제 투자 결정은 본인의 판단과 책임 하에 이루어져야 합니다.
