"""룰 엔진: 컬럼별 추출 타입에 따라 값을 결정 (F-2, F-4, F-7)"""

import json
from models import ColumnRule, Item, Color


def apply_rules(
    rule: ColumnRule,
    item_code: str,
    color_code: str,
    item: Item | None,
    color: Color | None,
) -> tuple[str, str]:
    """
    하나의 컬럼 룰을 적용하여 (값, 에러메시지) 반환.
    F-7 No Guessing: 매칭 안 되면 빈칸 + 에러 메시지
    """
    # Type 1: 공란 유지
    if rule.rule_type == "blank":
        return "", ""

    # Type 2: 단일 고정값
    if rule.rule_type == "fixed":
        return rule.fixed_value, ""

    # Type 3: 조건부 추출
    if rule.rule_type == "conditional":
        conditions = json.loads(rule.conditions) if rule.conditions else []

        for cond in conditions:
            field = cond.get("field", "")
            operator = cond.get("operator", "")
            compare_value = cond.get("value", "")
            result_value = cond.get("result", "")

            # 비교 대상 값 결정
            target = _get_field_value(field, item_code, color_code, item, color)

            if _match(target, operator, compare_value):
                return result_value, ""

        # F-7: 어떤 조건에도 매칭 안 됨 → 빈칸 + 에러
        return "", f"[{rule.column_name}] 조건 룰 없음 (품목:{item_code}, 색상:{color_code})"

    return "", ""


def _get_field_value(
    field: str,
    item_code: str,
    color_code: str,
    item: Item | None,
    color: Color | None,
) -> str:
    """필드명으로 실제 값을 가져오기"""
    if field == "item_code":
        return item_code
    if field == "color_code":
        return color_code
    if item and hasattr(item, field):
        return getattr(item, field, "") or ""
    if color and hasattr(color, field):
        return getattr(color, field, "") or ""
    return ""


def _match(target: str, operator: str, value: str) -> bool:
    """조건 매칭 연산"""
    if operator == "starts_with":
        return target.startswith(value)
    if operator == "ends_with":
        return target.endswith(value)
    if operator == "contains":
        return value in target
    if operator == "equals":
        return target == value
    if operator == "not_equals":
        return target != value
    return False
