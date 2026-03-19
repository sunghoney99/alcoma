"""마스터 데이터 CRUD API (F-1: 품목, 색상/마감재)"""

import json
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import Item, Color, HistoryLog
from schemas import ItemCreate, ItemResponse, ColorCreate, ColorResponse
from services.excel_handler import parse_master_excel

router = APIRouter(prefix="/api/master", tags=["마스터 데이터"])


# ━━━ 품목(Item) CRUD ━━━

@router.get("/items", response_model=list[ItemResponse])
def get_items(db: Session = Depends(get_db)):
    return db.query(Item).order_by(Item.item_code).all()


@router.post("/items", response_model=ItemResponse)
def create_item(item: ItemCreate, db: Session = Depends(get_db)):
    existing = db.query(Item).filter(Item.item_code == item.item_code).first()
    if existing:
        raise HTTPException(400, f"품목코드 '{item.item_code}' 이(가) 이미 존재합니다.")
    db_item = Item(**item.model_dump())
    db.add(db_item)
    db.commit()
    db.refresh(db_item)
    _log(db, "CREATE", "item", item.item_code, f"품목 '{item.item_name_kr}' 등록")
    return db_item


@router.put("/items/{item_id}", response_model=ItemResponse)
def update_item(item_id: int, item: ItemCreate, db: Session = Depends(get_db)):
    db_item = db.query(Item).filter(Item.id == item_id).first()
    if not db_item:
        raise HTTPException(404, "품목을 찾을 수 없습니다.")
    for key, val in item.model_dump().items():
        setattr(db_item, key, val)
    db.commit()
    db.refresh(db_item)
    _log(db, "UPDATE", "item", item.item_code, f"품목 '{item.item_name_kr}' 수정")
    return db_item


@router.delete("/items/{item_id}")
def delete_item(item_id: int, db: Session = Depends(get_db)):
    db_item = db.query(Item).filter(Item.id == item_id).first()
    if not db_item:
        raise HTTPException(404, "품목을 찾을 수 없습니다.")
    code = db_item.item_code
    name = db_item.item_name_kr
    db.delete(db_item)
    db.commit()
    _log(db, "DELETE", "item", code, f"품목 '{name}' 삭제")
    return {"message": "삭제 완료"}


@router.post("/items/upload")
def upload_items_excel(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """엑셀 일괄 업로드 (품목)"""
    rows = parse_master_excel(file, "item")
    created, updated = 0, 0
    for row in rows:
        existing = db.query(Item).filter(Item.item_code == row["item_code"]).first()
        if existing:
            for k, v in row.items():
                setattr(existing, k, v)
            updated += 1
        else:
            db.add(Item(**row))
            created += 1
    db.commit()
    _log(db, "UPLOAD", "item", f"엑셀 업로드", f"신규 {created}건, 수정 {updated}건")
    return {"created": created, "updated": updated}


# ━━━ 색상/마감재(Color) CRUD ━━━

@router.get("/colors", response_model=list[ColorResponse])
def get_colors(db: Session = Depends(get_db)):
    return db.query(Color).order_by(Color.color_code).all()


@router.post("/colors", response_model=ColorResponse)
def create_color(color: ColorCreate, db: Session = Depends(get_db)):
    existing = db.query(Color).filter(Color.color_code == color.color_code).first()
    if existing:
        raise HTTPException(400, f"색상코드 '{color.color_code}' 이(가) 이미 존재합니다.")
    db_color = Color(**color.model_dump())
    db.add(db_color)
    db.commit()
    db.refresh(db_color)
    _log(db, "CREATE", "color", color.color_code, f"색상 '{color.color_name_kr}' 등록")
    return db_color


@router.put("/colors/{color_id}", response_model=ColorResponse)
def update_color(color_id: int, color: ColorCreate, db: Session = Depends(get_db)):
    db_color = db.query(Color).filter(Color.id == color_id).first()
    if not db_color:
        raise HTTPException(404, "색상을 찾을 수 없습니다.")
    for key, val in color.model_dump().items():
        setattr(db_color, key, val)
    db.commit()
    db.refresh(db_color)
    _log(db, "UPDATE", "color", color.color_code, f"색상 '{color.color_name_kr}' 수정")
    return db_color


@router.delete("/colors/{color_id}")
def delete_color(color_id: int, db: Session = Depends(get_db)):
    db_color = db.query(Color).filter(Color.id == color_id).first()
    if not db_color:
        raise HTTPException(404, "색상을 찾을 수 없습니다.")
    code = db_color.color_code
    name = db_color.color_name_kr
    db.delete(db_color)
    db.commit()
    _log(db, "DELETE", "color", code, f"색상 '{name}' 삭제")
    return {"message": "삭제 완료"}


@router.post("/colors/upload")
def upload_colors_excel(file: UploadFile = File(...), db: Session = Depends(get_db)):
    """엑셀 일괄 업로드 (색상/마감재)"""
    rows = parse_master_excel(file, "color")
    created, updated = 0, 0
    for row in rows:
        existing = db.query(Color).filter(Color.color_code == row["color_code"]).first()
        if existing:
            for k, v in row.items():
                setattr(existing, k, v)
            updated += 1
        else:
            db.add(Color(**row))
            created += 1
    db.commit()
    _log(db, "UPLOAD", "color", f"엑셀 업로드", f"신규 {created}건, 수정 {updated}건")
    return {"created": created, "updated": updated}


def _log(db: Session, action: str, target_type: str, target_name: str, detail: str):
    db.add(HistoryLog(action=action, target_type=target_type, target_name=target_name, detail=detail))
    db.commit()
