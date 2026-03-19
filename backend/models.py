"""SQLAlchemy 데이터베이스 모델 정의"""

from sqlalchemy import Column, Integer, String, Text, DateTime, func
from database import Base


# ── 품목 마스터 (Item Master) ──
class Item(Base):
    __tablename__ = "items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    item_code = Column(String(50), unique=True, nullable=False, index=True)  # 품목코드 (PK 역할)
    item_name_kr = Column(String(200), nullable=False)   # 단품명칭(한글)
    item_name_en = Column(String(200), default="")       # 단품명칭(영문)
    series_code = Column(String(50), default="")         # 시리즈코드
    series_name_kr = Column(String(200), default="")     # 시리즈명(한글)
    series_name_en = Column(String(200), default="")     # 시리즈명(영문)
    item_group = Column(String(100), default="")         # 품목그룹
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


# ── 색상/마감재 마스터 (Color/Material Master) ──
class Color(Base):
    __tablename__ = "colors"

    id = Column(Integer, primary_key=True, autoincrement=True)
    color_code = Column(String(50), unique=True, nullable=False, index=True)  # 색상코드 (PK 역할)
    color_name_kr = Column(String(200), nullable=False)   # 색상명(한글)
    color_name_en = Column(String(200), default="")       # 색상명(영문)
    material_code = Column(String(50), default="")        # 마감재코드
    material_name_kr = Column(String(200), default="")    # 마감재명(한글)
    material_name_en = Column(String(200), default="")    # 마감재명(영문)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


# ── ERP 컬럼 룰 (Column Rules) ──
# type: "blank" (공란유지), "fixed" (단일고정값), "conditional" (조건부추출)
class ColumnRule(Base):
    __tablename__ = "column_rules"

    id = Column(Integer, primary_key=True, autoincrement=True)
    column_name = Column(String(100), unique=True, nullable=False)  # ERP 컬럼 헤더명
    display_order = Column(Integer, default=0)                       # 기본 정렬 순서
    rule_type = Column(String(20), nullable=False)                   # "blank", "fixed", "conditional"
    fixed_value = Column(String(500), default="")                    # type=fixed 일 때 고정값
    conditions = Column(Text, default="[]")                          # type=conditional 일 때 JSON 룰 배열
    # conditions 형식: [{"field":"item_code","operator":"starts_with","value":"A","result":"B"}, ...]
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


# ── 명칭 조합 템플릿 (Name Template) ──
class NameTemplate(Base):
    __tablename__ = "name_templates"

    id = Column(Integer, primary_key=True, autoincrement=True)
    template_name = Column(String(100), unique=True, nullable=False)  # 예: "단품명칭(한)", "단품명칭(영)"
    template_pattern = Column(Text, nullable=False)                    # 태그 조합 패턴 JSON
    # 예: [{"type":"field","value":"series_name_kr"},{"type":"text","value":" "},{"type":"field","value":"item_name_kr"},...]
    target_column = Column(String(100), nullable=False)               # 이 템플릿이 채울 ERP 컬럼명
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


# ── 변경 이력 로그 (History Log) ──
class HistoryLog(Base):
    __tablename__ = "history_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    action = Column(String(50), nullable=False)        # "CREATE", "UPDATE", "DELETE", "UPLOAD", "DOWNLOAD"
    target_type = Column(String(50), nullable=False)   # "item", "color", "column_rule", "name_template", "erp_export"
    target_name = Column(String(200), default="")      # 변경된 대상 이름
    detail = Column(Text, default="")                  # 상세 설명
    created_at = Column(DateTime, server_default=func.now())
