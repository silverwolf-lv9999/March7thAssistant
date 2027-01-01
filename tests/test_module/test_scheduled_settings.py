"""独立计划只覆盖任务参数，真实完成记录照常落盘。"""
from copy import deepcopy
import json
from pathlib import Path

import pytest
from ruamel.yaml import YAML

from module import scheduled_settings as settings
from module.config.config import Config
from module.scheduled_connection import schedule_run_config
from module.config.platform import InvalidGameConnection


@pytest.fixture
def config_factory(tmp_path, monkeypatch):
    path = tmp_path / "config.yaml"
    path.write_text("power_enable: true\npower_plan: [[花萼（金）, 回忆之蕾, 8]]\n", encoding="utf-8")

    def create(snapshot=None):
        monkeypatch.setattr(settings, "_active_settings", snapshot)
        instance = object.__new__(Config)
        Config.__init__(instance, "assets/config/version.txt", "assets/config/config.example.yaml", str(path))
        return instance

    return create


def test_snapshot_contains_only_task_parameters(config_factory):
    config = config_factory()
    config.set_values({"github_token": "fictional-secret", "last_run_timestamp": 123})
    values = settings.plan_snapshot(config)
    assert values.keys() == settings.plan_keys()
    assert {"power_enable", "power_plan", "instance_teams", "currencywars_enable"} <= values.keys()
    assert not {"control_backend", "github_token", "last_run_timestamp", "scheduled_tasks"} & values.keys()
    snapshot = settings.new_settings(values)
    assert "fictional-secret" not in json.dumps(snapshot)
    assert settings.new_settings(values, snapshot) == snapshot
    assert settings.new_settings(dict(values, power_enable=False), snapshot)["id"] == snapshot["id"]
    assert settings.new_settings(dict(values, power_plan=[]), snapshot)["id"] != snapshot["id"]


@pytest.mark.parametrize("key", ["control_backend", "github_token", "last_run_timestamp", "scheduled_power_progress"])
def test_non_task_settings_are_rejected(key):
    with pytest.raises(ValueError):
        settings.new_settings({key: "fictional"})
    with pytest.raises(InvalidGameConnection):
        schedule_run_config(object(), {"program": "self", "task_settings": {"id": "x", "values": {key: True}}})


def test_effective_values_and_writes_never_replace_defaults(config_factory):
    snapshot = settings.new_settings({"power_enable": False, "power_plan": [["花萼（金）", "回忆之蕾", 3]]})
    config = config_factory(snapshot)
    assert not config.power_enable and config.shared_value("power_enable")
    copy = config.power_plan
    copy.clear()
    assert config.power_plan == snapshot["values"]["power_plan"]
    config.set_values({"power_enable": True, "last_run_timestamp": 123})
    config.set_value("instance_type", "凝滞虚影")
    config.save_config()
    saved = YAML(typ="safe").load(Path(config.config_path).read_text(encoding="utf-8"))
    assert saved["power_enable"] and saved["last_run_timestamp"] == 123
    assert saved["instance_type"] != "凝滞虚影"
    assert saved["power_plan"] == [["花萼（金）", "回忆之蕾", 8]]
    assert config.instance_type == "凝滞虚影"
    with config.standalone_switches(["power_enable"]):
        assert config.power_enable
    plain = config_factory()
    assert plain.power_enable and plain.last_run_timestamp == 123
    assert plain.power_plan == [["花萼（金）", "回忆之蕾", 8]]


def test_remaining_power_survives_restart_and_is_independent(config_factory):
    base = [["花萼（金）", "回忆之蕾", 3]]
    first = settings.new_settings({"power_plan": base})
    second = settings.new_settings({"power_plan": base})
    config = config_factory(first)
    config.consume_power_plan([["花萼（金）", "回忆之蕾", 1]], base=base)
    assert config_factory(first).remaining_power_plan() == [["花萼（金）", "回忆之蕾", 1]]
    assert config_factory(second).remaining_power_plan() == base
    config = config_factory(first)
    config.consume_power_plan([], base=base)
    assert config_factory(first).remaining_power_plan() == []
    assert config_factory().remaining_power_plan() == [["花萼（金）", "回忆之蕾", 8]]
    changed = deepcopy(first)
    changed["values"]["power_plan"][0][2] = 5
    assert config_factory(changed).remaining_power_plan()[0][2] == 5


def test_settings_files_are_validated_before_activation(tmp_path):
    path = tmp_path / "settings.json"
    snapshot = settings.new_settings({"instance_type": "凝滞虚影"})
    settings.write_settings(path, snapshot)
    assert settings.read_settings(path) == snapshot
    path.write_text('{"id": "bad", "values": {}}', encoding="utf-8")
    with pytest.raises(ValueError):
        settings.read_settings(path)


def test_preview_uses_independent_task_parameters(config_factory):
    config = config_factory()
    view = schedule_run_config(config, {"program": "self", "run_mode": "netease",
                                       "task_settings": settings.new_settings({"power_enable": False})})
    assert not view.power_enable and not view.get_value("power_enable")
    assert view.control_backend == "netease" and config.power_enable
