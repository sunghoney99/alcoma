"""엑셀 파일 업로드/다운로드 처리 (openpyxl 기반)"""

import io
import logging
from openpyxl import load_workbook, Workbook
from openpyxl.styles import PatternFill
from fastapi import UploadFile, HTTPException

logger = logging.getLogger(__name__)


# 셀 배경색 정의
RED_FILL = PatternFill(start_color="FFB3B3", end_color="FFB3B3", fill_type="solid")        # F-8: 에러 → 붉은색
BLUE_FILL = PatternFill(start_color="B3D9FF", end_color="B3D9FF", fill_type="solid")       # F-5: 50자 절삭 → 연한 하늘색


def _read_workbook(file: UploadFile):
    """엑셀 파일을 읽어 workbook 반환 (.xlsx, .xls 모두 지원)"""
    contents = file.file.read()
    if not contents:
        raise HTTPException(400, "빈 파일입니다.")
    logger.info(f"파일 수신: {file.filename}, 크기: {len(contents)} bytes")
    try:
        return load_workbook(io.BytesIO(contents), read_only=True)
    except Exception:
        raise HTTPException(400, f"엑셀 파일을 열 수 없습니다. .xlsx 형식인지 확인해주세요. (파일명: {file.filename})")


def parse_upload_excel(file: UploadFile) -> list[dict]:
    """
    작업자가 업로드한 엑셀 파싱.
    열1 = 품목코드(item_code), 열2 = 색상코드(color_code)
    """
    try:
        wb = _read_workbook(file)
        ws = wb.active

        rows = []
        for i, row in enumerate(ws.iter_rows(min_row=2, values_only=True)):  # 1행은 헤더
            if not row or not row[0]:
                continue
            rows.append({
                "item_code": str(row[0]).strip(),
                "color_code": str(row[1]).strip() if len(row) > 1 and row[1] else "",
            })
        wb.close()
        return rows
    except Exception as e:
        raise HTTPException(400, f"엑셀 파일 읽기 실패: {str(e)}")


def parse_master_excel(file: UploadFile, master_type: str) -> list[dict]:
    """
    마스터 데이터 일괄 업로드용 엑셀 파싱.
    한글/영문 헤더 모두 자동 인식. 헤더 없이 순서만으로도 동작.
    """
    # 한글 헤더 → 영문 필드명 매핑
    HEADER_MAP_ITEM = {
        "품목코드": "item_code", "item_code": "item_code",
        "단품명칭(한)": "item_name_kr", "단품명칭(한글)": "item_name_kr", "단품명(한)": "item_name_kr", "item_name_kr": "item_name_kr",
        "단품명칭(영)": "item_name_en", "단품명칭(영문)": "item_name_en", "단품명(영)": "item_name_en", "item_name_en": "item_name_en",
        "시리즈코드": "series_code", "series_code": "series_code",
        "시리즈명(한)": "series_name_kr", "시리즈명(한글)": "series_name_kr", "series_name_kr": "series_name_kr",
        "시리즈명(영)": "series_name_en", "시리즈명(영문)": "series_name_en", "series_name_en": "series_name_en",
        "품목그룹": "item_group", "item_group": "item_group",
    }
    HEADER_MAP_COLOR = {
        "색상코드": "color_code", "color_code": "color_code",
        "색상명(한)": "color_name_kr", "색상명(한글)": "color_name_kr", "color_name_kr": "color_name_kr",
        "색상명(영)": "color_name_en", "색상명(영문)": "color_name_en", "color_name_en": "color_name_en",
        "마감재코드": "material_code", "material_code": "material_code",
        "마감재명(한)": "material_name_kr", "마감재명(한글)": "material_name_kr", "material_name_kr": "material_name_kr",
        "마감재명(영)": "material_name_en", "마감재명(영문)": "material_name_en", "material_name_en": "material_name_en",
    }
    # 헤더 없을 때 열 순서 기본값
    DEFAULT_ITEM_COLS = ["item_code", "item_name_kr", "item_name_en", "series_code", "series_name_kr", "series_name_en", "item_group"]
    DEFAULT_COLOR_COLS = ["color_code", "color_name_kr", "color_name_en", "material_code", "material_name_kr", "material_name_en"]

    header_map = HEADER_MAP_ITEM if master_type == "item" else HEADER_MAP_COLOR
    default_cols = DEFAULT_ITEM_COLS if master_type == "item" else DEFAULT_COLOR_COLS

    try:
        wb = _read_workbook(file)
        ws = wb.active

        # 1행에서 헤더 읽기
        raw_headers = []
        for cell in next(ws.iter_rows(min_row=1, max_row=1, values_only=True)):
            raw_headers.append(str(cell).strip() if cell else "")

        # 헤더 매핑 시도
        mapped_headers = []
        has_valid_header = False
        for h in raw_headers:
            field = header_map.get(h) or header_map.get(h.lower())
            if field:
                has_valid_header = True
            mapped_headers.append(field)

        # 헤더를 인식 못하면 열 순서 기본값 사용 (1행도 데이터로 취급)
        if not has_valid_header:
            mapped_headers = default_cols
            start_row = 1  # 1행부터 데이터
        else:
            start_row = 2  # 2행부터 데이터

        rows = []
        for row in ws.iter_rows(min_row=start_row, values_only=True):
            if not row or not row[0]:
                continue
            row_dict = {}
            for j, val in enumerate(row):
                if j < len(mapped_headers) and mapped_headers[j]:
                    row_dict[mapped_headers[j]] = str(val).strip() if val is not None else ""
            # 필수 키가 있는지 확인
            pk_field = "item_code" if master_type == "item" else "color_code"
            if pk_field in row_dict and row_dict[pk_field]:
                rows.append(row_dict)

        wb.close()
        return rows
    except Exception as e:
        raise HTTPException(400, f"마스터 엑셀 파일 읽기 실패: {str(e)}")


def create_result_excel(
    processed_rows: list[dict],
    columns: list[str],
) -> io.BytesIO:
    """
    처리 결과를 ERP 전용 엑셀 파일로 생성.
    - F-5: 50자 절삭 컬럼 → 연한 하늘색 배경
    - F-8: 에러 있는 행 → 붉은색 배경
    """
    wb = Workbook()
    ws = wb.active
    ws.title = "ERP_Export"

    # 헤더 작성
    for col_idx, col_name in enumerate(columns, 1):
        ws.cell(row=1, column=col_idx, value=col_name)

    # 데이터 작성
    for row_idx, row_info in enumerate(processed_rows, 2):
        data = row_info["data"]
        errors = row_info.get("errors", [])
        truncated = row_info.get("truncated", [])
        has_error = len(errors) > 0

        for col_idx, col_name in enumerate(columns, 1):
            cell = ws.cell(row=row_idx, column=col_idx, value=data.get(col_name, ""))

            # F-8: 에러 행 → 값이 비어있는 셀에 붉은색 하이라이트
            if has_error and data.get(col_name, "") == "":
                cell.fill = RED_FILL

            # F-5: 50자 절삭된 컬럼 → 연한 하늘색 하이라이트
            if col_name in truncated:
                cell.fill = BLUE_FILL

    # 컬럼 너비 자동 조정
    for col_idx, col_name in enumerate(columns, 1):
        ws.column_dimensions[ws.cell(row=1, column=col_idx).column_letter].width = max(len(col_name) + 4, 12)

    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    return output
