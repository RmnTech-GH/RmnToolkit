---
name: pdf-toolkit
description: "PDF 변환 및 Markdown 후처리를 위한 스크립트 도구 모음"
---

# PDF Toolkit

PDF Converter Agent가 사용하는 스크립트 도구 모음입니다.

## 사용 가능한 스크립트

### 1. mineru_converter.py

PDF 파일을 MinerU를 사용하여 Markdown으로 변환합니다.

```bash
py -3.13 plugins/pdf-converter/skills/pdf-toolkit/scripts/mineru_converter.py \
  --input-dir <PDF_폴더> \
  --output-dir <출력_폴더> \
  --backend hybrid-auto-engine
```

| 옵션 | 설명 | 기본값 |
|------|------|--------|
| `--input-dir` | PDF 파일 폴더 (필수) | - |
| `--output-dir` | 출력 폴더 (필수) | - |
| `--backend` | 변환 엔진 | `hybrid-auto-engine` |
| `--lang` | 언어 설정 | `en` |

### 2. md_postprocessor.py

변환된 Markdown을 학술 논문에 맞게 후처리합니다.

```bash
py -3.13 plugins/pdf-converter/skills/pdf-toolkit/scripts/md_postprocessor.py \
  --input-dir <변환된_MD_폴더> \
  --output-dir <출력_폴더>
```

| 옵션 | 설명 |
|------|------|
| `--input-dir` | 변환된 MD 파일 폴더 (필수) |
| `--output-dir` | 후처리 결과 폴더 (필수) |

## 스크립트 찾기 규칙

1순위: 위에 명시된 상대경로로 직접 참조
2순위: Glob 검색으로 폴백
찾지 못할 경우: 즉시 중단, 사용자에게 경로 확인 요청

**절대 금지**: 스크립트를 찾지 못했을 때 자체적으로 Python 코드를 작성하지 마세요.
