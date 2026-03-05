#!/usr/bin/env python3
"""
MinerU PDF to Markdown Converter

PDF 논문을 MinerU를 사용하여 Markdown으로 변환합니다.

Usage:
    py -3.13 mineru_converter.py --input-dir ./papers/ --output-dir ./converted/

Requirements:
    pip install mineru
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional


def check_mineru_installation() -> bool:
    """MinerU 설치 확인"""
    try:
        from mineru.cli.common import do_parse
        return True
    except ImportError:
        return False


def convert_pdf_to_markdown(
    pdf_path: Path,
    output_dir: Path,
    backend: str = "pipeline",
    language: str = "en"
) -> dict:
    """
    단일 PDF 파일을 Markdown으로 변환

    Args:
        pdf_path: PDF 파일 경로
        output_dir: 출력 디렉토리
        backend: MinerU 백엔드 (pipeline, vlm, hybrid-auto-engine)
        language: OCR 언어

    Returns:
        변환 결과 딕셔너리
    """
    from mineru.cli.common import do_parse

    result = {
        "input": str(pdf_path),
        "output": None,
        "status": "pending",
        "pages": 0,
        "sections_found": [],
        "figures": 0,
        "tables": 0,
        "equations": 0,
        "warnings": [],
        "error": None
    }

    try:
        # PDF 파일 읽기
        pdf_name = pdf_path.stem
        pdf_bytes = pdf_path.read_bytes()

        # MinerU do_parse로 변환
        do_parse(
            output_dir=str(output_dir / pdf_name),
            pdf_file_names=[pdf_path.name],
            pdf_bytes_list=[pdf_bytes],
            p_lang_list=[language],
            backend=backend,
            parse_method="auto",
            f_dump_md=True,
            f_dump_middle_json=False,
            f_dump_model_output=False,
            f_dump_orig_pdf=False,
            f_dump_content_list=False,
            f_draw_layout_bbox=False,
            f_draw_span_bbox=False,
        )

        # 출력된 MD 파일 찾기
        output_sub = output_dir / pdf_name
        md_files = list(output_sub.rglob("*.md"))

        if md_files:
            # 가장 큰 MD 파일을 메인 결과로 사용
            main_md = max(md_files, key=lambda f: f.stat().st_size)
            result["output"] = str(main_md)
            result["status"] = "success"

            # 변환된 MD 분석
            content = main_md.read_text(encoding="utf-8")
            result["sections_found"] = extract_sections(content)
            result["figures"] = content.lower().count("figure")
            result["tables"] = content.count("|---")
            result["equations"] = content.count("$$") // 2

            # 페이지 수 추정
            result["pages"] = max(1, len(content) // 3000)
        else:
            result["status"] = "failed"
            result["error"] = "No markdown output file created"

    except Exception as e:
        result["status"] = "failed"
        result["error"] = str(e)

    return result


def extract_sections(content: str) -> list:
    """Markdown에서 섹션 헤더 추출"""
    import re

    sections = []
    section_patterns = [
        (r"#+\s*abstract", "Abstract"),
        (r"#+\s*introduction", "Introduction"),
        (r"#+\s*(materials?\s*(and|&)?\s*)?methods?", "Methods"),
        (r"#+\s*results?", "Results"),
        (r"#+\s*discussion", "Discussion"),
        (r"#+\s*conclusion", "Conclusion"),
        (r"#+\s*references?", "References"),
    ]

    content_lower = content.lower()

    for pattern, section_name in section_patterns:
        if re.search(pattern, content_lower):
            sections.append(section_name)

    return sections


def batch_convert(
    input_dir: Path,
    output_dir: Path,
    backend: str = "pipeline",
    language: str = "en",
    min_papers: int = 1
) -> dict:
    """
    폴더 내 모든 PDF를 일괄 변환
    """
    output_dir.mkdir(parents=True, exist_ok=True)

    pdf_files = list(input_dir.glob("*.pdf"))

    if len(pdf_files) == 0:
        return {
            "error": f"No PDF files found in {input_dir}",
            "summary": {"total": 0}
        }

    if len(pdf_files) < min_papers:
        print(f"Warning: Found {len(pdf_files)} PDFs, recommended minimum is {min_papers}")

    print(f"Found {len(pdf_files)} PDF files")
    print(f"Backend: {backend}")
    print(f"Output: {output_dir}")
    print("-" * 50)

    results = []
    success_count = 0
    partial_count = 0
    failed_count = 0

    for i, pdf_path in enumerate(pdf_files, 1):
        print(f"[{i}/{len(pdf_files)}] Converting: {pdf_path.name}")

        result = convert_pdf_to_markdown(pdf_path, output_dir, backend, language)
        results.append(result)

        if result["status"] == "success":
            success_count += 1
            print(f"  OK: {len(result['sections_found'])} sections found")
        elif result["status"] == "partial":
            partial_count += 1
            print(f"  Partial: {result['warnings']}")
        else:
            failed_count += 1
            print(f"  Failed: {result['error']}")

    report = {
        "summary": {
            "total": len(pdf_files),
            "success": success_count,
            "partial": partial_count,
            "failed": failed_count
        },
        "files": results,
        "config": {
            "backend": backend,
            "language": language,
            "timestamp": datetime.now().isoformat()
        }
    }

    report_path = output_dir / "conversion_report.json"
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)

    print("-" * 50)
    print(f"Conversion complete: {success_count} success, {partial_count} partial, {failed_count} failed")
    print(f"Report saved: {report_path}")

    return report


def main():
    parser = argparse.ArgumentParser(
        description="Convert PDF papers to Markdown using MinerU"
    )
    parser.add_argument(
        "--input-dir", "-i",
        type=Path,
        required=True,
        help="Directory containing PDF files"
    )
    parser.add_argument(
        "--output-dir", "-o",
        type=Path,
        required=True,
        help="Output directory for converted Markdown files"
    )
    parser.add_argument(
        "--backend", "-b",
        type=str,
        default="pipeline",
        choices=["pipeline", "vlm", "hybrid-auto-engine"],
        help="MinerU backend (default: pipeline)"
    )
    parser.add_argument(
        "--language", "-l",
        type=str,
        default="en",
        help="OCR language (default: en)"
    )
    parser.add_argument(
        "--min-papers",
        type=int,
        default=1,
        help="Minimum recommended papers (default: 1)"
    )

    args = parser.parse_args()

    if not check_mineru_installation():
        print("Error: MinerU is not installed.")
        print("Install with: py -3.13 -m pip install mineru")
        sys.exit(1)

    if not args.input_dir.exists():
        print(f"Error: Input directory not found: {args.input_dir}")
        sys.exit(1)

    report = batch_convert(
        input_dir=args.input_dir,
        output_dir=args.output_dir,
        backend=args.backend,
        language=args.language,
        min_papers=args.min_papers
    )

    if report.get("error"):
        sys.exit(1)
    elif report["summary"]["failed"] > 0:
        sys.exit(2)
    else:
        sys.exit(0)


if __name__ == "__main__":
    main()
