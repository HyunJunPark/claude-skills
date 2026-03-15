# chart-trading-learner

YouTube 영상에서 차트 매매법(기술적 분석, 매수/매도 신호, 지표 활용법 등)을 추출하고 구조화하여 Claude 메모리에 저장하는 Claude Code 스킬.

## 동작 방식

1. YouTube URL에서 자막 추출 (3단계 폴백: transcript-api → yt-dlp → Gemini 오디오 전사)
2. 매매법 핵심 요소 분석 (진입/청산 조건, 지표, 리스크 관리 등)
3. 구조화된 매매 전략으로 정리
4. Claude 메모리에 저장 (chart-trading-advisor가 이후에 활용)

## 설치

### 1. 스킬 파일 배치

```bash
git clone https://github.com/HyunJunPark/claude-skills.git
cp -r claude-skills/chart-trading-learner ~/.claude/skills/
```

### 2. Python 패키지 설치

```bash
pip install yt-dlp youtube-transcript-api google-generativeai
```

### 3. 환경변수 설정

```bash
export GEMINI_API_KEY="your-api-key-here"
```

### 4. SKILL.md 경로 수정

`SKILL.md` 내부의 메모리 경로를 본인 환경에 맞게 수정:

```
# 수정 필요한 항목
- 스크립트 경로: /Users/jun/.claude/skills/... → 본인 경로
- 메모리 경로: /Users/jun/.claude/projects/... → 본인 경로
```

## 사용법

```
이 유튜브 영상에서 매매법 학습해줘: https://youtube.com/watch?v=...
이 URL 차트 분석법 저장해줘: https://youtube.com/watch?v=...
```

## 파일 구조

```
chart-trading-learner/
├── SKILL.md                    # 스킬 정의
├── scripts/
│   └── get_transcript.py       # YouTube 자막 추출 스크립트
└── README.md
```

## 관련 스킬

- **chart-trading-advisor**: 이 스킬로 저장한 매매법을 특정 주식에 적용하여 분석 제공
