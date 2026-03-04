# /convert-pdf

PDF 논문을 Markdown으로 변환합니다.

## 사용법

```
/convert-pdf [입력폴더] [출력폴더]
```

- 입력폴더 기본값: `./papers/`
- 출력폴더 기본값: `./converted/`

## 실행 절차

pdf-converter 에이전트를 호출하여 다음을 수행하세요:

1. 입력 폴더의 PDF 목록을 수집합니다
2. MinerU로 PDF를 Markdown으로 변환합니다
3. 변환된 Markdown을 후처리합니다
4. 변환 품질을 검증하고 결과를 보고합니다

반드시 `pdf-converter` 에이전트에 위임하세요. 직접 변환을 수행하지 마세요.
