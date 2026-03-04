# RmnToolkit

AI Agent 도구 모음 — 연구 및 업무 자동화를 위한 Claude Code 플러그인 마켓플레이스

## 플러그인 목록

| 플러그인 | 설명 | 버전 |
|----------|------|------|
| [pdf-converter](./plugins/pdf-converter/) | MinerU 기반 PDF→Markdown 변환 | 1.0.0 |

## 구조

```
RmnToolkit/
├── plugins/              ← 플러그인 모음
│   └── pdf-converter/    ← PDF 변환 플러그인
│       ├── agents/       ← 에이전트 (작업 수행자)
│       ├── skills/       ← 스킬 (도구 매뉴얼)
│       └── commands/     ← 커맨드 (호출 진입점)
├── AGENTS.md             ← 전체 에이전트 공통 규칙
└── marketplace.json      ← 플러그인 목록 관리
```

## 요구사항

- Python 3.10 ~ 3.13
- MinerU >= 2.7.0 (`pip install mineru`)
