# claude-skills

Claude Code 스킬 모음. 각 스킬은 독립적인 폴더로 구성되며 `~/.claude/skills/`에 배치하여 사용합니다.

## 스킬 목록

| 스킬 | 설명 |
|------|------|
| [ai-study-noter](./ai-study-noter/) | AI 관련 YouTube/블로그 자료를 분석하고 Obsidian 노트로 저장 후 GitHub 푸시 |
| [chart-trading-learner](./chart-trading-learner/) | YouTube 영상에서 차트 매매법을 추출하고 구조화하여 메모리에 저장 |
| [chart-trading-advisor](./chart-trading-advisor/) | 저장된 매매법을 특정 주식에 적용하여 매매 시그널 분석 제공 |

## 설치 방법

```bash
git clone https://github.com/HyunJunPark/claude-skills.git

# 원하는 스킬만 설치
cp -r claude-skills/ai-study-noter ~/.claude/skills/
cp -r claude-skills/chart-trading-learner ~/.claude/skills/
cp -r claude-skills/chart-trading-advisor ~/.claude/skills/
```

각 스킬의 README를 참고하여 의존성 설치 및 경로 설정을 완료하세요.
