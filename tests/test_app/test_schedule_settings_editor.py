"""用真实隔离子进程打开现有任务页；不启动游戏或主界面调度器。"""
from pathlib import Path

import pytest
from PySide6.QtCore import QProcess
from PySide6.QtWidgets import QWidget

from app.schedule_settings_editor import edit_task_settings
from module.scheduled_settings import plan_keys


EDITOR_DRIVER = r'''
import runpy
import sys
import traceback
from pathlib import Path
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication
app = QApplication([])
action, *argv = sys.argv[1:]

def finish():
    try:
        from app.schedule_settings_editor import TaskSettingsEditor
        from module.config import cfg
        window = next((w for w in app.topLevelWidgets() if isinstance(w, TaskSettingsEditor)), None)
        if window is None:
            QTimer.singleShot(100, finish)
            return
        assert cfg.control_backend == 'netease'
        assert cfg.last_run_timestamp == 0
        assert 'fictional-secret' not in Path(cfg.config_path).read_text(encoding='utf-8')
        for name in window.taskInterface.pages:
            page = window.taskInterface.ensurePage(name)
            assert page.header.runButton.isHidden()
            assert not page.header.progressRows
        for name in window.specialInterface.pages:
            page = window.specialInterface.ensurePage(name)
            assert page.header.runButton.isHidden() and page.header.markButton.isHidden()
        page = window.taskInterface.ensurePage('power')
        page.host.useFuelEnableCard.switchButton.setChecked(True)
        window.taskModel.set_enabled('power', False)
        cfg.set_value('power_plan', [['花萼（金）', '回忆之蕾', 3]])
        cfg.set_value('instance_team_number', 4)
        cfg.set_value('last_run_timestamp', 999)
        window.accept() if action == 'save' else window.reject()
    except BaseException:
        traceback.print_exc()
        sys.exit(8)

QTimer.singleShot(100, finish)
QTimer.singleShot(40000, lambda: sys.exit(9))
sys.argv = argv
runpy.run_path(argv[0], run_name='__main__')
'''


@pytest.mark.parametrize("action", ["save", "cancel"])
def test_real_editor_process_isolates_save_and_cancel(qtbot, page_config, monkeypatch, action):
    import sys
    config = page_config('control_backend: cloud\npower_enable: true\nuse_fuel: false\n'
                         'github_token: fictional-secret\nlast_run_timestamp: 123\n')
    parent = QWidget()
    qtbot.addWidget(parent)
    before = Path(config.config_path).read_bytes()
    original = QProcess.start

    def start(process, executable, arguments):
        assert Path(arguments[0]).name == 'app.py'
        return original(process, sys.executable, ['-c', EDITOR_DRIVER, action, *arguments])

    monkeypatch.setattr(QProcess, 'start', start)
    result = edit_task_settings(parent, config, {'program': 'self', 'run_mode': 'netease'})
    assert Path(config.config_path).read_bytes() == before
    assert config.power_enable and not config.use_fuel and config.last_run_timestamp == 123
    if action == 'save':
        assert result['values']['power_enable'] is False
        assert result['values']['use_fuel'] is True
        assert result['values']['instance_team_number'] == 4
        assert result['values']['power_plan'][0][2] == 3
        assert result['values'].keys() == plan_keys()
    else:
        assert result is None
