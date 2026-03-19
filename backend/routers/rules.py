"""컬럼 룰 & 명칭 템플릿 관리 API (F-2, F-3)"""

import json
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import ColumnRule, NameTemplate, HistoryLog
from schemas import (
    ColumnRuleCreate, ColumnRuleResponse,
    NameTemplateCreate, NameTemplateResponse,
)

router = APIRouter(prefix="/api/rules", tags=["룰 관리"])


# ━━━ 컬럼 룰 (F-2) ━━━

@router.get("/columns", response_model=list[ColumnRuleResponse])
def get_column_rules(db: Session = Depends(get_db)):
    rules = db.query(ColumnRule).order_by(ColumnRule.display_order).all()
    result = []
    for r in rules:
        resp = ColumnRuleResponse(
            id=r.id,
            column_name=r.column_name,
            display_order=r.display_order,
            rule_type=r.rule_type,
            fixed_value=r.fixed_value,
            conditions=json.loads(r.conditions) if r.conditions else [],
            created_at=r.created_at,
            updated_at=r.updated_at,
        )
        result.append(resp)
    return result


@router.post("/columns", response_model=ColumnRuleResponse)
def create_column_rule(rule: ColumnRuleCreate, db: Session = Depends(get_db)):
    existing = db.query(ColumnRule).filter(ColumnRule.column_name == rule.column_name).first()
    if existing:
        raise HTTPException(400, f"컬럼 '{rule.column_name}' 룰이 이미 존재합니다.")

    db_rule = ColumnRule(
        column_name=rule.column_name,
        display_order=rule.display_order,
        rule_type=rule.rule_type,
        fixed_value=rule.fixed_value,
        conditions=json.dumps([c.model_dump() for c in rule.conditions], ensure_ascii=False),
    )
    db.add(db_rule)
    db.commit()
    db.refresh(db_rule)
    _log(db, "CREATE", "column_rule", rule.column_name, f"컬럼 룰 '{rule.rule_type}' 생성")
    return _to_response(db_rule)


@router.put("/columns/{rule_id}", response_model=ColumnRuleResponse)
def update_column_rule(rule_id: int, rule: ColumnRuleCreate, db: Session = Depends(get_db)):
    db_rule = db.query(ColumnRule).filter(ColumnRule.id == rule_id).first()
    if not db_rule:
        raise HTTPException(404, "컬럼 룰을 찾을 수 없습니다.")

    db_rule.column_name = rule.column_name
    db_rule.display_order = rule.display_order
    db_rule.rule_type = rule.rule_type
    db_rule.fixed_value = rule.fixed_value
    db_rule.conditions = json.dumps([c.model_dump() for c in rule.conditions], ensure_ascii=False)
    db.commit()
    db.refresh(db_rule)
    _log(db, "UPDATE", "column_rule", rule.column_name, f"컬럼 룰 수정 → '{rule.rule_type}'")
    return _to_response(db_rule)


@router.delete("/columns/{rule_id}")
def delete_column_rule(rule_id: int, db: Session = Depends(get_db)):
    db_rule = db.query(ColumnRule).filter(ColumnRule.id == rule_id).first()
    if not db_rule:
        raise HTTPException(404, "컬럼 룰을 찾을 수 없습니다.")
    name = db_rule.column_name
    db.delete(db_rule)
    db.commit()
    _log(db, "DELETE", "column_rule", name, f"컬럼 룰 삭제")
    return {"message": "삭제 완료"}


# ━━━ 명칭 조합 템플릿 (F-3) ━━━

@router.get("/templates", response_model=list[NameTemplateResponse])
def get_templates(db: Session = Depends(get_db)):
    templates = db.query(NameTemplate).all()
    result = []
    for t in templates:
        resp = NameTemplateResponse(
            id=t.id,
            template_name=t.template_name,
            template_pattern=json.loads(t.template_pattern),
            target_column=t.target_column,
            created_at=t.created_at,
            updated_at=t.updated_at,
        )
        result.append(resp)
    return result


@router.post("/templates", response_model=NameTemplateResponse)
def create_template(tmpl: NameTemplateCreate, db: Session = Depends(get_db)):
    db_tmpl = NameTemplate(
        template_name=tmpl.template_name,
        template_pattern=json.dumps([b.model_dump() for b in tmpl.template_pattern], ensure_ascii=False),
        target_column=tmpl.target_column,
    )
    db.add(db_tmpl)
    db.commit()
    db.refresh(db_tmpl)
    _log(db, "CREATE", "name_template", tmpl.template_name, f"명칭 템플릿 생성 → {tmpl.target_column}")
    return _tmpl_to_response(db_tmpl)


@router.put("/templates/{tmpl_id}", response_model=NameTemplateResponse)
def update_template(tmpl_id: int, tmpl: NameTemplateCreate, db: Session = Depends(get_db)):
    db_tmpl = db.query(NameTemplate).filter(NameTemplate.id == tmpl_id).first()
    if not db_tmpl:
        raise HTTPException(404, "템플릿을 찾을 수 없습니다.")
    db_tmpl.template_name = tmpl.template_name
    db_tmpl.template_pattern = json.dumps([b.model_dump() for b in tmpl.template_pattern], ensure_ascii=False)
    db_tmpl.target_column = tmpl.target_column
    db.commit()
    db.refresh(db_tmpl)
    _log(db, "UPDATE", "name_template", tmpl.template_name, f"명칭 템플릿 수정")
    return _tmpl_to_response(db_tmpl)


@router.delete("/templates/{tmpl_id}")
def delete_template(tmpl_id: int, db: Session = Depends(get_db)):
    db_tmpl = db.query(NameTemplate).filter(NameTemplate.id == tmpl_id).first()
    if not db_tmpl:
        raise HTTPException(404, "템플릿을 찾을 수 없습니다.")
    name = db_tmpl.template_name
    db.delete(db_tmpl)
    db.commit()
    _log(db, "DELETE", "name_template", name, f"명칭 템플릿 삭제")
    return {"message": "삭제 완료"}


# ━━━ 헬퍼 ━━━

def _to_response(db_rule: ColumnRule) -> ColumnRuleResponse:
    return ColumnRuleResponse(
        id=db_rule.id,
        column_name=db_rule.column_name,
        display_order=db_rule.display_order,
        rule_type=db_rule.rule_type,
        fixed_value=db_rule.fixed_value,
        conditions=json.loads(db_rule.conditions) if db_rule.conditions else [],
        created_at=db_rule.created_at,
        updated_at=db_rule.updated_at,
    )


def _tmpl_to_response(db_tmpl: NameTemplate) -> NameTemplateResponse:
    return NameTemplateResponse(
        id=db_tmpl.id,
        template_name=db_tmpl.template_name,
        template_pattern=json.loads(db_tmpl.template_pattern),
        target_column=db_tmpl.target_column,
        created_at=db_tmpl.created_at,
        updated_at=db_tmpl.updated_at,
    )


def _log(db: Session, action: str, target_type: str, target_name: str, detail: str):
    db.add(HistoryLog(action=action, target_type=target_type, target_name=target_name, detail=detail))
    db.commit()
