"""在独立进程内复用任务页，编辑草稿不会接触主窗口的配置与登录资料。"""
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace

from PySide6.QtCore import QObject, QProcess, QProcessEnvironment, Signal
from PySide6.QtWidgets import QApplication, QDialog, QHBoxLayout, QTabWidget, QVBoxLayout
from qfluentwidgets import BodyLabel, PrimaryPushButton, PushButton

from module.localization import tr
from module.scheduled_settings import new_settings, plan_snapshot, read_settings, task_settings, write_settings
from utils import paths


def edit_task_settings(parent, config, task):
    """返回保存的草稿，关闭或取消返回 None。临时目录不包含用户配置副本。"""
    from module.accounts.files import write_yaml
    from module.scheduled_connection import schedule_run_config

    previous = task_settings(task)
    view = schedule_run_config(config, task)
    seed = previous or new_settings(plan_snapshot(view))
    with tempfile.TemporaryDirectory(prefix="m7a-task-settings-") as directory:
        root = Path(directory)
        output = root / "saved.json"
        data = root / "data"
        values = dict(seed["values"])
        for key in ("control_backend", "cloud_game_enable", "ui_profile", "ui_language", "ui_theme"):
            values[key] = view.get_value(key)
        values.update(auto_set_game_path_enable=False, auto_update=False, after_finish="None")
        write_yaml(paths.select(paths.layout().install, override=data).path(paths.CONFIG), values)
        command = ([paths.gui_executable_path()] if getattr(sys, "frozen", False)
                   else [sys.executable, str(paths.resource_dir() / "app.py")])
        command += ["--data-dir", str(data), "--edit-task-settings", str(output)]
        waiting = QDialog(parent)
        waiting.setWindowTitle(tr("独立任务设置"))
        layout = QVBoxLayout(waiting)
        layout.addWidget(BodyLabel(tr("请在任务设置窗口中编辑，保存后会返回这条计划。"), waiting))
        cancel = PushButton(tr("取消"), waiting)
        layout.addWidget(cancel)
        cancel.clicked.connect(waiting.reject)
        process = QProcess(waiting)
        env = QProcessEnvironment.systemEnvironment()
        # 独立数据目录、连接设置与外观都由白名单种子提供。
        for key in env.keys():
            if key.startswith("MARCH7TH_") or key in (paths.SESSION_ENV, "M7A_DATA_DIR", paths.RECOVERY_ENV):
                env.remove(key)
        env.insert("M7A_DISABLE_TELEMETRY", "1")
        process.setProcessEnvironment(env)
        process.setWorkingDirectory(str(paths.resource_dir()))
        process.setProcessChannelMode(QProcess.MergedChannels)
        process.setStandardOutputFile(str(root / "editor.log"))
        result = {"code": None, "error": False}

        def finished(code, status):
            result.update(code=code, error=status != QProcess.NormalExit)
            waiting.accept()

        def failed(error):
            if error == QProcess.FailedToStart:
                result["error"] = True
                waiting.accept()

        process.finished.connect(finished)
        process.errorOccurred.connect(failed)
        process.start(command[0], command[1:])
        accepted = waiting.exec() == QDialog.Accepted
        if process.state() != QProcess.NotRunning:
            process.terminate()
            if not process.waitForFinished(2000):
                process.kill()
                process.waitForFinished(1000)
        waiting.deleteLater()
        if not accepted:
            return None
        if result["error"] or result["code"] not in (0, 2):
            raise RuntimeError(tr("独立任务设置窗口未能启动或异常退出"))
        if result["code"] == 2:
            return None
        if not output.exists():
            raise RuntimeError(tr("无法保存独立任务设置，请检查数据目录是否可写。"))
        return new_settings(read_settings(output)["values"], previous)


class _DraftOverview(QObject):
    changed = Signal(object)

    def __init__(self, config, parent):
        super().__init__(parent)
        self.config = config
        self.snapshot = SimpleNamespace(plan=())

    def request_refresh(self, *_):
        self.changed.emit(self.snapshot)


class _DraftAccounts(QObject):
    changed = Signal()

    def editing(self):
        return None


class TaskSettingsEditor(QDialog):
    def __init__(self, output, parent=None):
        super().__init__(parent)
        from app.content.task_model import TaskModel
        from app.content.special_model import SpecialModel
        from app.task_interface import TaskInterface
        from app.special_interface import SpecialInterface
        from module.config import cfg
        from module.task_catalog import TaskStatus

        class DraftTaskModel(TaskModel):
            editing_only = True

            def status(self, task_id):
                if not self.available(task_id):
                    return TaskStatus("unsupported", tr("当前运行方式不支持"))
                return TaskStatus("pending" if self.enabled(task_id) else "disabled",
                                  tr("已开启") if self.enabled(task_id) else tr("未开启"))

            def can_run(self, *_):
                return False

            def edit_progress(self, *_):
                return False

            def reset_progress(self, *_):
                return False

        class DraftSpecialModel(SpecialModel):
            editing_only = True

            def can_run(self, *_):
                return False

            def set_done(self, *_):
                return False

        self.output = output
        self.config = cfg
        self.setWindowTitle(tr("独立任务设置"))
        self.resize(1180, 780)
        self.accountModel = _DraftAccounts(self)
        overview = _DraftOverview(cfg, self)
        self.taskModel = DraftTaskModel(self, overview)
        self.specialModel = DraftSpecialModel(self, overview)
        self.tabs = QTabWidget(self)
        self.taskInterface = TaskInterface(self)
        self.specialInterface = SpecialInterface(self)
        self.taskInterface.subtitleLabel.setText(tr("这些设置仅对当前计划生效，保存后返回计划编辑。"))
        self.tabs.addTab(self.taskInterface, tr("任务"))
        self.tabs.addTab(self.specialInterface, tr("专项任务"))
        layout = QVBoxLayout(self)
        layout.addWidget(self.tabs, 1)
        buttons = QHBoxLayout()
        buttons.addStretch(1)
        self.cancelButton = PushButton(tr("取消"), self)
        self.saveButton = PrimaryPushButton(tr("保存"), self)
        buttons.addWidget(self.cancelButton)
        buttons.addWidget(self.saveButton)
        layout.addLayout(buttons)
        self.cancelButton.clicked.connect(self.reject)
        self.saveButton.clicked.connect(self.accept)

    def accept(self):
        from qfluentwidgets import MessageBox
        try:
            write_settings(self.output, new_settings(plan_snapshot(self.config)))
        except (OSError, ValueError, TypeError):
            box = MessageBox(tr("保存失败"), tr("无法保存独立任务设置，请检查数据目录是否可写。"), self)
            box.cancelButton.hide()
            box.exec()
            return
        super().accept()

    def navigate(self, link):
        from app.navigation import navigate
        if link.startswith("doc:") and not hasattr(self, "helpInterface"):
            from app.help_interface import HelpInterface
            self.helpInterface = HelpInterface(self)
            self.tabs.addTab(self.helpInterface, tr("帮助"))
        return navigate(self, link)

    def switchTo(self, page):
        self.tabs.setCurrentWidget(page)


def run_editor(output):
    from module.localization import load_language
    load_language()
    app = QApplication.instance() or QApplication(sys.argv[:1])
    from app.tools.check_theme_change import applyTheme
    applyTheme(None)
    window = TaskSettingsEditor(output)
    if screen := app.primaryScreen():
        available = screen.availableGeometry()
        window.resize(min(window.width(), available.width() - 48), min(window.height(), available.height() - 64))
    # 编辑器窗口不运行游戏，也不启动主 GUI 的调度器。
    return 0 if window.exec() == QDialog.Accepted else 2
