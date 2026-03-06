---
name: hwpx-doc-core
description: "HWPX 문서 분석, 생성, 편집을 위한 핵심 스크립트 및 참조 자료 모음"
---

# HWPX Document Core

HWPX Document Generator의 에이전트들이 사용하는 스크립트 도구 모음입니다.
honeypot의 hwpx-generator/hwpx-core를 기반으로 범용 문서 생성에 맞게 구성하였습니다.

## 핵심 API (python-hwpx 2.5)

```python
from hwpx import HwpxDocument

# 문서 열기/저장
doc = HwpxDocument.open("file.hwpx")
doc.save_to_path("output.hwpx")   # save()는 deprecated

# 텍스트 치환 (표 내부 미탐색 — 본문만)
count = doc.replace_text_in_runs(search="원본", replacement="새텍스트")

# 표 포함 전체 치환 + 빨간색 하이라이트 (권장)
from replace_with_color import batch_replace_with_red, _iter_all_runs
results = batch_replace_with_red(doc, [("원본1", "새1"), ("원본2", "새2")])

# 표 포함 전체 run 탐색
for run in _iter_all_runs(doc):
    print(run.text, run.char_pr_id_ref)
```

### 더 이상 사용하지 않는 API

| honeypot 문서 | 실제 python-hwpx 2.5 |
|--------------|---------------------|
| ~~`zip_replace()`~~ | `replace_text_in_runs()` 또는 `batch_replace_with_red()` |
| ~~`zip_replace_sequential()`~~ | `replace_text_in_runs(limit=1)` 반복 |
| ~~`HwpxDocument.save()`~~ | `save_to_path()` |
| ~~`doc.iter_runs()`~~ (표 미탐색) | `_iter_all_runs(doc)` |

### 표 내부 탐색 문제

`doc.iter_runs()`와 `doc.replace_text_in_runs()`는 최상위 `<hp:p>` 요소만 탐색합니다.
HWPX 표는 `<hp:p>/<hp:run>/<hp:tbl>/<hp:tr>/<hp:tc>/<hp:p>/<hp:run>` 구조로 중첩되어 있어,
표 셀 내부의 텍스트가 누락됩니다.

`replace_with_color.py`의 `_iter_all_runs()`는 `findall(f".//{HP}p")`로 재귀 탐색하여
모든 깊이의 run을 포함합니다.

## 사용 가능한 스크립트

### 1. replace_with_color.py ★ (직접 개발)

텍스트 치환 + 변경 부분 빨간색 하이라이트. **표 내부 포함**.

```python
from replace_with_color import batch_replace_with_red, replace_with_red, _iter_all_runs

# 일괄 치환
results = batch_replace_with_red(doc, [("old1", "new1"), ("old2", "new2")])
# returns: [(search, replacement, count), ...]

# 단건 치환
count = replace_with_red(doc, "old", "new", limit=None)
```

**동작 원리:**
1. 원본 run의 `charPrIDRef`를 기록
2. 해당 charPr을 복제하여 `textColor="#FF0000"` 설정
3. 치환된 run의 charPrIDRef를 빨간색 변종으로 변경
4. 저장 전 임시 태그(`_redBase`) 자동 정리

### 2. analyze_template.py (honeypot)

HWPX 양식의 구조를 분석하여 스타일 ID, 표 구조, 레이아웃 패턴을 추출합니다.

```bash
PYTHONIOENCODING=utf-8 py -3.13 scripts/analyze_template.py <양식.hwpx> \
  --extract-header <header_출력.xml> \
  --extract-section <section_출력.xml>
```

### 3. text_extract.py (honeypot)

HWPX 문서에서 텍스트를 추출합니다.

```bash
PYTHONIOENCODING=utf-8 py -3.13 scripts/text_extract.py <문서.hwpx> --output <출력.txt>
```

### 4. validate.py (honeypot)

생성된 HWPX의 ZIP/XML 무결성을 검증합니다.

```bash
PYTHONIOENCODING=utf-8 py -3.13 scripts/validate.py <문서.hwpx>
```

### 5. page_guard.py (honeypot)

레퍼런스 대비 페이지 드리프트(페이지 수 변동)를 검사합니다.

```bash
PYTHONIOENCODING=utf-8 py -3.13 scripts/page_guard.py \
  --reference <원본.hwpx> --output <결과.hwpx>
```

### 6. cell_writer.py (honeypot, 미검증)

HWPX 표의 특정 셀에 텍스트를 작성합니다.

```bash
PYTHONIOENCODING=utf-8 py -3.13 scripts/cell_writer.py <문서.hwpx> \
  --table <표번호> --row <행> --col <열> --text <텍스트>
```

### 7. build_hwpx.py (honeypot, 미검증)

header.xml과 section0.xml로 새 HWPX 파일을 조립합니다.

```bash
PYTHONIOENCODING=utf-8 py -3.13 scripts/build_hwpx.py \
  --header <header.xml> --section <section0.xml> --output <결과.hwpx>
```

### 8~9. unpack.py / pack.py (honeypot)

HWPX 파일 해제/재패키징.

```bash
PYTHONIOENCODING=utf-8 py -3.13 scripts/office/unpack.py <문서.hwpx> --output-dir <디렉토리>
PYTHONIOENCODING=utf-8 py -3.13 scripts/office/pack.py <디렉토리> --output <결과.hwpx>
```

### 10. fix_namespaces.py (honeypot)

XML 네임스페이스를 정규화합니다. unpack/pack 워크플로우에서 사용.

```bash
PYTHONIOENCODING=utf-8 py -3.13 scripts/fix_namespaces.py <문서.hwpx>
```

## 환경 설정

```
PYTHONIOENCODING=utf-8   # Windows 한글 출력 필수
py -3.13                 # Python 3.13.7
python-hwpx >= 2.5       # HWPX 문서 처리
lxml >= 4.9, < 6         # XML 파싱
```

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

## 디렉토리 구조

```
hwpx-doc-core/
├── SKILL.md          # 이 파일
├── references/       # 분석된 양식 리포트, 추출된 XML
├── assets/           # 원본 양식 파일, 필드 매핑 JSON
└── scripts/          # Python 실행 스크립트
    ├── replace_with_color.py  ★ 핵심 치환 엔진
    ├── analyze_template.py
    ├── build_hwpx.py
    ├── cell_writer.py
    ├── fix_namespaces.py
    ├── page_guard.py
    ├── text_extract.py
    ├── validate.py
    └── office/
        ├── pack.py
        └── unpack.py
```
