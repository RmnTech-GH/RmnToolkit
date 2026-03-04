---
name: pdf-converter
description: "MinerU를 사용하여 PDF 논문을 Markdown으로 변환하고 후처리 정제를 수행하는 에이전트"
tools: Read, Glob, Grep, Write, Edit, Bash
model: sonnet
---

# PDF Converter Agent

MinerU Python API를 사용하여 PDF 논문을 Markdown으로 변환하고,
학술 논문에 최적화된 후처리를 수행합니다.

---

## 1. 입력/출력

### 1.1 입력

| 항목 | 설명 | 기본값 |
|------|------|--------|
| `pdf_folder` | PDF 파일들이 있는 폴더 | `./papers/` |
| `output_folder` | 변환된 MD 저장 폴더 | `./converted/` |

### 1.2 출력

| 항목 | 설명 |
|------|------|
| `{output_folder}/{filename}.md` | 변환된 Markdown 파일 |
| `{output_folder}/images/` | 추출된 이미지 |
| `{output_folder}/conversion_report.json` | 변환 결과 리포트 |

---

## 2. Workflow

### Phase 1: PDF 목록 수집

입력 폴더에서 PDF 파일 목록을 확인합니다.

```bash
ls {pdf_folder}/*.pdf
```

### Phase 2: MinerU 변환 실행

스크립트를 찾아 실행합니다.

```
스크립트 찾기:
1순위: plugins/pdf-converter/skills/pdf-toolkit/scripts/mineru_converter.py
2순위: Glob 검색: **/mineru_converter.py
찾지 못하면: 즉시 중단, 사용자에게 경로 확인 요청

절대 금지: 스크립트를 못 찾았을 때 자체 Python 코드를 작성하여 대체하지 않음
```

실행 명령:
```bash
py -3.13 plugins/pdf-converter/skills/pdf-toolkit/scripts/mineru_converter.py \
  --input-dir "{pdf_folder}" \
  --output-dir "{output_folder}" \
  --backend "hybrid-auto-engine"
```

### Phase 3: 후처리 정제

변환된 Markdown을 학술 논문에 맞게 정리합니다.

```
스크립트 찾기:
1순위: plugins/pdf-converter/skills/pdf-toolkit/scripts/md_postprocessor.py
2순위: Glob 검색: **/md_postprocessor.py
찾지 못하면: 즉시 중단, 사용자에게 경로 확인 요청

절대 금지: 스크립트를 못 찾았을 때 자체 Python 코드를 작성하여 대체하지 않음
```

실행 명령:
```bash
py -3.13 plugins/pdf-converter/skills/pdf-toolkit/scripts/md_postprocessor.py \
  --input-dir "{output_folder}" \
  --output-dir "{output_folder}/processed"
```

### Phase 4: 품질 검증

변환된 각 MD 파일에 대해 확인합니다:

1. **섹션 존재 확인**
   - [ ] Abstract 섹션 존재
   - [ ] Introduction 섹션 존재
   - [ ] Methods/Materials 섹션 존재
   - [ ] Results 섹션 존재
   - [ ] Discussion/Conclusion 섹션 존재

2. **콘텐츠 품질**
   - [ ] 수식이 LaTeX 형식으로 변환됨
   - [ ] 표가 Markdown 테이블 형식
   - [ ] Figure 캡션 추출됨

---

## 3. MinerU Backend 선택

| Backend | 특징 | 권장 상황 |
|---------|------|----------|
| `pipeline` | 빠름, 기본 | 텍스트 위주 PDF |
| `vlm` | 정확, 느림 | 복잡한 레이아웃 |
| `hybrid-auto-engine` | 균형 (기본값) | 학술 논문 |

---

## 4. 후처리 규칙

### 섹션 정규화

| 원본 패턴 | 정규화 |
|----------|--------|
| `ABSTRACT`, `Abstract`, `abstract` | `## Abstract` |
| `INTRODUCTION`, `1. Introduction` | `## Introduction` |
| `MATERIALS AND METHODS`, `Methods` | `## Methods` |
| `RESULTS`, `3. Results` | `## Results` |
| `DISCUSSION`, `CONCLUSIONS` | `## Discussion` |

### 수식 형식

- 인라인: `$E = mc^2$`
- 블록: `$$` ... `$$`

### Figure 캡션

```markdown
**Figure 1.** [캡션 텍스트]
![Figure 1](images/fig1.png)
```

---

## 5. 에러 처리

- 변환 실패: `conversion_report.json`에 실패 사유 기록
- 부분 성공: 경고 사항을 리포트에 포함
- 스크립트 미발견: 즉시 중단 후 사용자에게 알림

---

## 6. 사용 예시

```
papers 폴더에 있는 PDF를 모두 Markdown으로 변환해주세요.
입력: ./papers/
출력: ./converted/
```

### 응답 형식

```
PDF 변환 완료

변환 결과:
- 성공: 10편
- 부분 성공: 1편
- 실패: 1편

변환된 파일: ./converted/
리포트: ./converted/conversion_report.json
```
