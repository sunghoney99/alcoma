"""코어 엔진 API (F-4~F-8: 엑셀 업로드 → 룰 적용 → 결과 다운로드)"""

import json
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from database import get_db
from models import Item, Color, ColumnRule, NameTemplate, HistoryLog
from schemas import ProcessingResultRow
from services.rule_engine import apply_rules
from services.name_builder import build_name
from services.excel_handler import parse_upload_excel, create_result_excel

router = APIRouter(prefix="/api/engine", tags=["코어 엔진"])


@router.post("/process", response_model=list[ProcessingResultRow])
def process_excel(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """
    엑셀 파일 업로드 → 룰 적용 → 처리 결과 반환 (웹 미리보기용)
    업로드 엑셀: 열1=품목코드, 열2=색상코드
    """
    upload_rows = parse_upload_excel(file)

    # DB에서 마스터 데이터 & 룰 로드
    items = {i.item_code: i for i in db.query(Item).all()}
    colors = {c.color_code: c for c in db.query(Color).all()}
    column_rules = db.query(ColumnRule).order_by(ColumnRule.display_order).all()
    templates = db.query(NameTemplate).all()

    results: list[ProcessingResultRow] = []

    for idx, row in enumerate(upload_rows):
        item_code = row.get("item_code", "").strip()
        color_code = row.get("color_code", "").strip()

        item = items.get(item_code)
        color = colors.get(color_code)

        row_data: dict[str, str] = {"품목코드": item_code, "색상코드": color_code}
        errors: list[str] = []
        truncated: list[str] = []

        # 마스터 매칭 여부 확인
        if not item:
            errors.append(f"품목코드 '{item_code}' 가 마스터에 없음")
        if not color:
            errors.append(f"색상코드 '{color_code}' 가 마스터에 없음")

        # ── 명칭 템플릿 적용 (F-3) ──
        template_results: dict[str, str] = {}
        for tmpl in templates:
            pattern = json.loads(tmpl.template_pattern)
            name_val = build_name(pattern, item, color)
            template_results[tmpl.target_column] = name_val

        # ── 컬럼별 룰 적용 (F-2, F-4, F-7) ──
        for rule in column_rules:
            col_name = rule.column_name

            # 명칭 템플릿이 이 컬럼을 채우는 경우 우선 적용
            if col_name in template_results:
                val = template_results[col_name]
                # F-5: 영문명 50자 절삭
                if "영" in col_name or "en" in col_name.lower():
                    if len(val) > 50:
                        val = val[:50]
                        truncated.append(col_name)
                row_data[col_name] = val
                continue

            val, error = apply_rules(rule, item_code, color_code, item, color)
            row_data[col_name] = val
            if error:
                errors.append(error)

        results.append(ProcessingResultRow(
            row_index=idx,
            data=row_data,
            errors=errors,
            truncated=truncated,
        ))

    _log(db, "UPLOAD", "erp_export", f"{len(upload_rows)}건 처리", f"에러 {sum(1 for r in results if r.errors)}건")
    return results


@router.post("/download")
def download_excel(
    file: UploadFile = File(...),
    selected_columns: str = "",  # 쉼표 구분 컬럼명 (듀얼리스트에서 선택한 순서)
    db: Session = Depends(get_db),
):
    """
    처리 결과를 ERP 전용 엑셀로 다운로드
    selected_columns: 사용자가 듀얼 리스트에서 선택+정렬한 컬럼 목록 (쉼표 구분)
    """
    if not selected_columns:
        raise HTTPException(400, "다운로드할 컬럼을 선택해주세요.")

    columns = [c.strip() for c in selected_columns.split(",") if c.strip()]

    # 동일한 처리 로직 재실행
    upload_rows = parse_upload_excel(file)
    items = {i.item_code: i for i in db.query(Item).all()}
    colors = {c.color_code: c for c in db.query(Color).all()}
    column_rules = db.query(ColumnRule).order_by(ColumnRule.display_order).all()
    templates = db.query(NameTemplate).all()

    processed_rows = []
    for row in upload_rows:
        item_code = row.get("item_code", "").strip()
        color_code = row.get("color_code", "").strip()
        item = items.get(item_code)
        color = colors.get(color_code)

        row_data: dict[str, str] = {"품목코드": item_code, "색상코드": color_code}
        errors: list[str] = []
        truncated: list[str] = []

        template_results: dict[str, str] = {}
        for tmpl in templates:
            pattern = json.loads(tmpl.template_pattern)
            name_val = build_name(pattern, item, color)
            template_results[tmpl.target_column] = name_val

        for rule in column_rules:
            col_name = rule.column_name
            if col_name in template_results:
                val = template_results[col_name]
                if "영" in col_name or "en" in col_name.lower():
                    if len(val) > 50:
                        val = val[:50]
                        truncated.append(col_name)
                row_data[col_name] = val
                continue
            val, error = apply_rules(rule, item_code, color_code, item, color)
            row_data[col_name] = val
            if error:
                errors.append(error)

        processed_rows.append({"data": row_data, "errors": errors, "truncated": truncated})

    # 엑셀 파일 생성
    excel_bytes = create_result_excel(processed_rows, columns)

    _log(db, "DOWNLOAD", "erp_export", f"{len(processed_rows)}건", f"컬럼 {len(columns)}개 선택")

    return StreamingResponse(
        excel_bytes,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": "attachment; filename=alcoma_erp_export.xlsx"},
    )


def _log(db: Session, action: str, target_type: str, target_name: str, detail: str):
    db.add(HistoryLog(action=action, target_type=target_type, target_name=target_name, detail=detail))
    db.commit()
