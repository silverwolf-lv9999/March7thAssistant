"""定时计划的任务参数快照。只接受 PLAN 设置，不携带账号、凭据或完成记录。"""
from copy import deepcopy
from functools import lru_cache
import json
from pathlib import Path
from uuid import UUID, uuid4


_active_settings = None
MAX_SETTINGS_BYTES = 2 * 1024 * 1024


@lru_cache
def plan_keys():
    from module.accounts.layers import SCOPES
    from module.settings_registry import Scope
    return frozenset(key for key, scope in SCOPES.items() if scope == Scope.PLAN)


def validate_settings(settings):
    if not isinstance(settings, dict) or set(settings) != {"id", "values"}:
        raise ValueError("无效的计划任务设置")
    try:
        UUID(settings["id"])
    except (ValueError, TypeError, AttributeError):
        raise ValueError("无效的计划任务设置编号") from None
    values = settings["values"]
    if not isinstance(values, dict) or values.keys() - plan_keys():
        raise ValueError("计划只能覆盖任务参数，不能覆盖登录、连接或完成记录")
    # JSON 同时去掉 YAML 容器元数据，并拒绝 NaN、对象与过大的输入。
    encoded = json.dumps(settings, ensure_ascii=False, allow_nan=False)
    if len(encoded.encode("utf-8")) > MAX_SETTINGS_BYTES:
        raise ValueError("计划任务设置过大")
    return json.loads(encoded)


def task_settings(task):
    if not isinstance(task, dict) or str(task.get("program", "self")).strip().lower() not in ("self", "workflow"):
        return None
    settings = task.get("task_settings")
    return validate_settings(settings) if settings is not None else None


def plan_snapshot(config):
    return {key: config.get_value(key) for key in sorted(plan_keys())}


def new_settings(values, previous=None):
    """仅重新编排体力计划时换进度编号，调整其他任务参数保留剩余次数。"""
    previous = validate_settings(previous) if previous is not None else None
    same_power = previous and previous["values"].get("power_plan") == values.get("power_plan")
    return validate_settings({"id": previous["id"] if same_power else uuid4().hex, "values": values})


def read_settings(path):
    with Path(path).open("rb") as source:
        raw = source.read(MAX_SETTINGS_BYTES + 1)
    if len(raw) > MAX_SETTINGS_BYTES:
        raise ValueError("计划任务设置过大")
    return validate_settings(json.loads(raw))


def write_settings(path, settings):
    from module.accounts.files import write_bytes
    settings = validate_settings(settings)
    write_bytes(Path(path), json.dumps(settings, ensure_ascii=False, allow_nan=False).encode("utf-8"))


def activate_settings(settings):
    """CLI 在加载 cfg 之前调用；独立编辑器不启用运行覆盖。"""
    global _active_settings
    _active_settings = validate_settings(settings) if settings is not None else None


def active_settings():
    return deepcopy(_active_settings)
