"""单条计划的连接检查不依赖 GUI 当前后端，也不写入全局配置。"""
from copy import deepcopy
from types import SimpleNamespace

import pytest

from module.config.platform import InvalidGameConnection, get_control_backend, get_ui_profile
from module.scheduled_connection import schedule_run_config, schedule_run_environment


@pytest.mark.parametrize('current', ['local', 'cloud', 'netease'])
@pytest.mark.parametrize('mode,profile', [('cloud', 'pc_1080'), ('netease', 'touch_720')])
def test_connection_override_is_local_to_one_launch(current, mode, profile):
    config = SimpleNamespace(control_backend=current, ui_profile='pc_1080', cloud_game_enable=False,
                             power_enable=True)
    before = deepcopy(vars(config))
    task = {'program': 'self', 'args': 'main', 'run_mode': mode}
    view = schedule_run_config(config, task)
    assert get_control_backend(view) == view.get_value('control_backend') == mode
    assert get_ui_profile(view).name == profile
    assert view.power_enable and view.get_value('power_enable')
    assert schedule_run_environment(task) == {
        'MARCH7TH_CONTROL_BACKEND': mode,
        'MARCH7TH_CLOUD_GAME_ENABLE': str(mode == 'cloud').lower(),
        'MARCH7TH_UI_PROFILE': profile,
    }
    assert vars(config) == before
    assert schedule_run_config(config, {'program': 'self'}) is config
    assert schedule_run_environment({'program': '/external', 'run_mode': mode}) == {}


@pytest.mark.parametrize('invalid', ['local', 'invalid', [], True, 1])
def test_invalid_mode_cannot_fall_back_to_the_current_provider(invalid):
    with pytest.raises(InvalidGameConnection):
        schedule_run_environment({'program': 'self', 'run_mode': invalid})


def test_desktop_twin_keeps_legacy_plans_and_blocks_cloud_override(monkeypatch):
    monkeypatch.setenv('MARCH7TH_DESKTOP_TWIN', '1')
    assert schedule_run_environment({'program': 'self'}) == {}
    with pytest.raises(InvalidGameConnection):
        schedule_run_environment({'program': 'self', 'run_mode': 'netease'})
