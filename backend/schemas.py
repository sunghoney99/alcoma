"""Pydantic 스키마 (API 요청/응답 데이터 검증용)"""

from pydantic import BaseModel
from datetime import datetime


# ── 품목 (Item) ──
class ItemBase(BaseModel):
    item_code: str
    item_name_kr: str
    item_name_en: str = ""
    series_code: str = ""
    series_name_kr: str = ""
    series_name_en: str = ""
    item_group: str = ""


class ItemCreate(ItemBase):
    pass


class ItemResponse(ItemBase):
    id: int
    created_at: datetime | None = None
    updated_at: datetime | None = None

    class Config:
        from_attributes = True


# ── 색상/마감재 (Color) ──
class ColorBase(BaseModel):
    color_code: str
    color_name_kr: str
    color_name_en: str = ""
    material_code: str = ""
    material_name_kr: str = ""
    material_name_en: str = ""


class ColorCreate(ColorBase):
    pass


class ColorResponse(ColorBase):
    id: int
    created_at: datetime | None = None
    updated_at: datetime | None = None

    class Config:
        from_attributes = True


# ── 컬럼 룰 (Column Rule) ──
class ConditionItem(BaseModel):
    field: str           # 조건 대상 필드 ("item_code", "color_code" 등)
    operator: str        # 연산자 ("starts_with", "ends_with", "contains", "equals")
    value: str           # 비교값
    result: str          # 매칭 시 넣을 값


class ColumnRuleBase(BaseModel):
    column_name: str
    display_order: int = 0
    rule_type: str                          # "blank", "fixed", "conditional"
    fixed_value: str = ""
    conditions: list[ConditionItem] = []


class ColumnRuleCreate(ColumnRuleBase):
    pass


class ColumnRuleResponse(ColumnRuleBase):
    id: int
    created_at: datetime | None = None
    updated_at: datetime | None = None

    class Config:
        from_attributes = True


# ── 명칭 템플릿 (Name Template) ──
class TemplateBlock(BaseModel):
    type: str    # "field" 또는 "text"
    value: str   # field명 또는 직접 입력 텍스트


class NameTemplateBase(BaseModel):
    template_name: str
    template_pattern: list[TemplateBlock]
    target_column: str


class NameTemplateCreate(NameTemplateBase):
    pass


class NameTemplateResponse(NameTemplateBase):
    id: int
    created_at: datetime | None = None
    updated_at: datetime | None = None

    class Config:
        from_attributes = True


# ── 히스토리 (History Log) ──
class HistoryLogResponse(BaseModel):
    id: int
    action: str
    target_type: str
    target_name: str
    detail: str
    created_at: datetime | None = None

    class Config:
        from_attributes = True


# ── 엔진 처리 결과 ──
class ProcessingResultRow(BaseModel):
    row_index: int
    data: dict[str, str]
    errors: list[str] = []        # 에러 메시지 목록
    truncated: list[str] = []     # 50자 절삭된 컬럼명 목록
