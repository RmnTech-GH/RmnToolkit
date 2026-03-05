---
name: hwpx-doc-core
description: "HWPX 문서 분석, 생성, 편집을 위한 핵심 스크립트 및 참조 자료 모음"
---

# HWPX Document Core

HWPX Document Generator의 에이전트들이 사용하는 스크립트 도구 모음입니다.
honeypot의 hwpx-generator/hwpx-core를 기반으로 범용 문서 생성에 맞게 구성하였습니다.

## 사용 가능한 스크립트

### 1. analyze_template.py

HWPX 양식의 구조를 분석하여 스타일 ID, 표 구조, 레이아웃 패턴을 추출합니다.

```bash
python scripts/analyze_template.py <양식.hwpx> \
  --extract-header <header_출력.xml> \
  --extract-section <section_출력.xml>
```

| 옵션 | 설명 |
|------|------|
| `<양식.hwpx>` | 분석할 HWPX 파일 (필수) |
| `--extract-header` | header.xml 추출 경로 |
| `--extract-section` | section0.xml 추출 경로 |

### 2. build_hwpx.py

header.xml과 section0.xml로 새 HWPX 파일을 조립합니다.

```bash
python scripts/build_hwpx.py \
  --header <header.xml> \
  --section <section0.xml> \
  --output <결과.hwpx>
```

### 3. text_extract.py

HWPX 문서에서 텍스트를 추출합니다.

```bash
python scripts/text_extract.py <문서.hwpx>
```

### 4. validate.py

생성된 HWPX의 ZIP/XML 무결성을 검증합니다.

```bash
python scripts/validate.py <문서.hwpx>
```

### 5. page_guard.py

레퍼런스 대비 페이지 드리프트(페이지 수 변동)를 검사합니다.

```bash
python scripts/page_guard.py \
  --reference <원본.hwpx> \
  --output <결과.hwpx>
```

### 6. cell_writer.py

HWPX 표의 특정 셀에 텍스트를 작성합니다.

```bash
python scripts/cell_writer.py <문서.hwpx> --table <표번호> --row <행> --col <열> --text <텍스트>
```

### 7. unpack.py

HWPX 파일을 디렉토리로 해제합니다.

```bash
python scripts/office/unpack.py <문서.hwpx> --output-dir <출력_디렉토리>
```

### 8. pack.py

디렉토리를 HWPX 파일로 재패키징합니다.

```bash
python scripts/office/pack.py <디렉토리> --output <결과.hwpx>
```

### 9. fix_namespaces.py

ZIP-level 치환 후 XML 네임스페이스를 정규화합니다.
ZIP-level 치환 워크플로우에서 **필수** 실행합니다.

```bash
python scripts/fix_namespaces.py <문서.hwpx>
```

주의: 정규표현식 기반으로 의도적 설계됨. lxml으로 재작성하지 마세요.

## 스크립트 찾기 규칙

1순위: 위에 명시된 상대경로로 직접 참조
2순위: Glob 검색 (`**/hwpx-doc-core/scripts/{script_name}`)
3순위: 확장 Glob 검색 (`**/{script_name}`)
찾지 못할 경우: 즉시 중단, 사용자에게 경로 확인 요청

**절대 금지**: 스크립트를 찾지 못했을 때 자체적으로 Python 코드를 작성하지 마세요.

## HWPX 단위 변환 참고

| 변환 | 값 |
|------|-----|
| 1pt | 100 HWPUNIT |
| 1mm | 283.5 HWPUNIT |
| 1cm | 2835 HWPUNIT |
| A4 폭 | 59528 HWPUNIT (210mm) |

## 예약 인라인 서식 ID

| charPrIDRef | 서식 |
|-------------|------|
| 30 | 볼드 |
| 31 | 이탤릭 |
| 32 | 볼드+이탤릭 |
| 33 | 밑줄 |
| 34 | 취소선 |

## 디렉토리 구조

```
hwpx-doc-core/
├── SKILL.md          # 이 파일
├── references/       # 분석된 양식 리포트, 추출된 XML
├── assets/           # 원본 양식 파일, 필드 매핑 JSON
└── scripts/          # Python 실행 스크립트
```
