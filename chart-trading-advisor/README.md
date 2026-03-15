# chart-trading-advisor

chart-trading-learner로 학습하고 저장된 차트 매매법을 특정 주식에 적용하여 상세한 매매 분석 및 시그널을 제공하는 Claude Code 스킬.

## 동작 방식

1. Claude 메모리에서 저장된 매매 전략 로드
2. 주식 데이터 수집 (종목 코드, 현재가, OHLCV 등)
3. 저장된 매매법 기준으로 현재 차트 상태 분석
4. 매수/매도/관망 시그널 및 근거 제공
5. (선택) Telegram으로 분석 결과 전송

## 설치

### 1. 스킬 파일 배치

```bash
git clone https://github.com/HyunJunPark/claude-skills.git
cp -r claude-skills/chart-trading-advisor ~/.claude/skills/
```

### 2. Python 패키지 설치

```bash
pip install yfinance pykrx requests
```

### 3. 환경변수 설정 (Telegram 알림 사용 시)

```bash
export TELEGRAM_BOT_TOKEN="your-bot-token"
export TELEGRAM_CHAT_ID="your-chat-id"
```

### 4. SKILL.md 경로 수정

```
# 수정 필요한 항목
- 스크립트 경로: /Users/jun/.claude/skills/... → 본인 경로
- 메모리 경로: /Users/jun/.claude/projects/... → 본인 경로
```

## 사용법

> **선행 조건**: chart-trading-learner로 먼저 매매법을 학습해야 합니다.

```
삼성전자 차트 분석해줘
AAPL에 배운 매매법 적용해줘
학습된 매매법으로 카카오 분석
```

## 파일 구조

```
chart-trading-advisor/
├── SKILL.md                    # 스킬 정의
├── scripts/
│   ├── get_stock_data.py       # 주식 데이터 수집 스크립트
│   └── send_telegram.py        # Telegram 알림 스크립트
└── README.md
```

## 관련 스킬

- **chart-trading-learner**: 매매법 학습 및 메모리 저장 (이 스킬의 선행 조건)
