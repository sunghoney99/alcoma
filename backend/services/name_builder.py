"""명칭 자동 조합 빌더 (F-3: 태그 블록 기반 텍스트 조합)"""

from models import Item, Color


# 필드명 → 마스터 데이터 속성 매핑
FIELD_MAP = {
    # 품목 마스터 필드
    "item_code": lambda item, color: getattr(item, "item_code", "") if item else "",
    "item_name_kr": lambda item, color: getattr(item, "item_name_kr", "") if item else "",
    "item_name_en": lambda item, color: getattr(item, "item_name_en", "") if item else "",
    "series_code": lambda item, color: getattr(item, "series_code", "") if item else "",
    "series_name_kr": lambda item, color: getattr(item, "series_name_kr", "") if item else "",
    "series_name_en": lambda item, color: getattr(item, "series_name_en", "") if item else "",
    "item_group": lambda item, color: getattr(item, "item_group", "") if item else "",
    # 색상/마감재 마스터 필드
    "color_code": lambda item, color: getattr(color, "color_code", "") if color else "",
    "color_name_kr": lambda item, color: getattr(color, "color_name_kr", "") if color else "",
    "color_name_en": lambda item, color: getattr(color, "color_name_en", "") if color else "",
    "material_code": lambda item, color: getattr(color, "material_code", "") if color else "",
    "material_name_kr": lambda item, color: getattr(color, "material_name_kr", "") if color else "",
    "material_name_en": lambda item, color: getattr(color, "material_name_en", "") if color else "",
}


def build_name(pattern: list[dict], item: Item | None, color: Color | None) -> str:
    """
    템플릿 패턴(블록 배열)을 조합하여 명칭 문자열 생성.

    pattern 예시:
    [
        {"type": "field", "value": "series_name_kr"},
        {"type": "text",  "value": " "},
        {"type": "field", "value": "item_name_kr"},
        {"type": "text",  "value": " _ "},
        {"type": "field", "value": "material_name_kr"},
        {"type": "text",  "value": " ㅣ "},
        {"type": "field", "value": "color_name_kr"},
    ]
    """
    parts = []
    for block in pattern:
        block_type = block.get("type", "")
        block_value = block.get("value", "")

        if block_type == "text":
            parts.append(block_value)
        elif block_type == "field":
            resolver = FIELD_MAP.get(block_value)
            if resolver:
                parts.append(resolver(item, color) or "")
            else:
                parts.append("")

    return "".join(parts)
