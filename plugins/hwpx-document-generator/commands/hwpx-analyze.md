# /hwpx-analyze

HWPX 양식을 분석하여 재사용 가능한 리포트를 생성합니다.

## 사용법

```
/hwpx-analyze [양식파일.hwpx] [양식이름]
```

- 양식파일: 분석할 `.hwpx` 파일 경로 (필수)
- 양식이름: 양식 식별 이름 (필수, 예: "국외출장계획서")

## 실행 절차

`hwpx-template-analyzer` 에이전트를 호출하여 다음을 수행하세요:

1. 입력 파일의 형식을 검증합니다 (.hwpx 여부)
2. `analyze_template.py`로 구조를 분석합니다
3. 스타일 ID 체계를 정리합니다
4. 필드 매핑을 추출하여 JSON으로 저장합니다
5. 분석 리포트를 작성합니다

반드시 `hwpx-template-analyzer` 에이전트에 위임하세요. 직접 분석을 수행하지 마세요.

## 분석 결과 저장 위치

```
plugins/hwpx-document-generator/skills/hwpx-doc-core/
├── references/{양식이름}_analysis.md
├── references/{양식이름}_header.xml
├── references/{양식이름}_section.xml
└── assets/{양식이름}_fields.json
```

## 분석된 양식 목록 확인

```bash
ls plugins/hwpx-document-generator/skills/hwpx-doc-core/assets/*_fields.json
```
