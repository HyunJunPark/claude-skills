# ai-study-noter

AI 관련 자료(YouTube 영상, 블로그, 웹페이지)를 분석하고 Obsidian 노트로 정리하여 GitHub에 자동으로 저장하는 Claude Code 스킬.

## 동작 방식

1. YouTube URL → 자막 추출 (3단계 폴백: transcript-api → yt-dlp → Gemini 오디오 전사)
2. 블로그/웹페이지 URL → WebFetch로 본문 추출
3. AI 에이전트 종류 및 콘텐츠 목적 분석 → 태그 자동 분류
4. Obsidian vault에 구조화된 마크다운 노트 저장
5. GitHub에 자동 커밋 & 푸시
6. Claude 메모리에 핵심 인사이트 저장

## 설치

### 1. 스킬 파일 배치

```bash
git clone https://github.com/HyunJunPark/claude-skills.git
cp -r claude-skills/ai-study-noter ~/.claude/skills/
```

### 2. Python 패키지 설치

```bash
pip install yt-dlp youtube-transcript-api google-generativeai
```

### 3. 환경변수 설정

```bash
# ~/.zshrc 또는 ~/.bashrc에 추가
export GEMINI_API_KEY="your-api-key-here"
```

Gemini API 키는 [Google AI Studio](https://aistudio.google.com/)에서 발급.

### 4. SKILL.md 경로 수정

`SKILL.md` 내부의 하드코딩된 경로를 본인 환경에 맞게 수정:

```
# 수정 필요한 항목
- Obsidian Vault 경로: /Users/jun/Documents/ai-study/ → 본인 경로
- GitHub Remote: git@github.com:HyunJunPark/ai-study.git → 본인 repo
- 메모리 경로: /Users/jun/.claude/projects/... → 본인 경로
- 스크립트 경로: /Users/jun/.claude/skills/... → 본인 경로
```

### 5. Obsidian vault GitHub 연결

```bash
cd <your-obsidian-vault>
git init
git remote add origin <your-github-repo>
```

## 사용법

Claude Code에서 URL을 붙여넣으면 자동으로 스킬이 트리거됩니다:

```
이 유튜브 영상 정리해줘: https://youtube.com/watch?v=...
이 블로그 글 옵시디언에 저장해줘: https://...
이 URL 분석해서 노트 만들어줘: https://...
```

## 파일 구조

```
ai-study-noter/
├── SKILL.md                    # 스킬 정의 (Claude가 읽는 지시서)
├── scripts/
│   └── get_transcript.py       # YouTube 자막 추출 스크립트
└── README.md
```

## 생성되는 노트 폴더 구조

```
<obsidian-vault>/
├── tutorials/
│   ├── claude/
│   ├── general/
│   └── ...
├── features/
├── techniques/
├── agents/
└── tools/
```

## 의존성

| 도구 | 용도 |
|------|------|
| `yt-dlp` | YouTube 자막/오디오 다운로드 |
| `youtube-transcript-api` | YouTube 자막 추출 |
| `google-generativeai` | Gemini API (자막 없는 영상 오디오 전사) |
| `git` | Obsidian vault GitHub 동기화 |
