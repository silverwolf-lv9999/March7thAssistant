"""单条计划的云游戏连接覆写，不修改 GUI 或磁盘中的当前运行方式。"""
import os
from copy import deepcopy

from module.config.platform import InvalidGameConnection
from module.localization import tr


def schedule_run_mode(task):
    if not isinstance(task, dict) or str(task.get("program", "self")).strip().lower() not in ("self", "workflow"):
        return None
    value = task.get("run_mode")
    if value in (None, ""):
        return None
    if not isinstance(value, str) or value not in ("cloud", "netease"):
        raise InvalidGameConnection(tr("无效的计划运行方式：{value}").format(value=value))
    if os.environ.get("MARCH7TH_DESKTOP_TWIN"):
        raise InvalidGameConnection(tr("桌面分身内的计划只能沿用本地客户端"))
    return value


def schedule_connection_values(task):
    mode = schedule_run_mode(task)
    return ({"control_backend": mode, "cloud_game_enable": mode == "cloud",
             "ui_profile": "touch_720" if mode == "netease" else "pc_1080"} if mode else {})


class _ConnectionView:
    def __init__(self, config, values):
        self._config, self._values = config, values

    def __getattr__(self, key):
        return self._values[key] if key in self._values else getattr(self._config, key)

    def get_value(self, key, default=None):
        if key in self._values:
            return self._values[key]
        getter = getattr(self._config, "get_value", None)
        return getter(key, default) if getter else getattr(self._config, key, default)


def schedule_run_config(config, task):
    values = schedule_connection_values(task)
    from module.scheduled_settings import task_settings
    try:
        settings = task_settings(task)
    except (ValueError, TypeError) as exc:
        raise InvalidGameConnection(tr("无法读取这条计划的独立任务设置")) from exc
    if settings:
        values.update(deepcopy(settings["values"]))
    return _ConnectionView(config, values) if values else config


def schedule_run_environment(task):
    return {"MARCH7TH_" + key.upper(): str(value).lower() if isinstance(value, bool) else value
            for key, value in schedule_connection_values(task).items()}
