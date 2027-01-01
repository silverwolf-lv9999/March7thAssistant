"""确认完整 Windows 包能通过 GUI 入口打开、取消独立任务设置。"""
import ctypes
from ctypes import wintypes
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time


def main():
    executable = Path(sys.argv[1]).resolve()
    api = ctypes.WinDLL("user32", use_last_error=True)
    callback_type = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
    api.EnumWindows.argtypes = [callback_type, wintypes.LPARAM]
    api.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
    api.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    api.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]
    api.PostMessageW.restype = wintypes.BOOL
    with tempfile.TemporaryDirectory(prefix="m7a-packaged-editor-") as directory:
        root = Path(directory)
        data = root / "data"
        data.mkdir()
        (data / "config.yaml").write_text(
            "control_backend: netease\nui_profile: touch_720\nui_language: zh_CN\n"
            "auto_set_game_path_enable: false\nauto_update: false\n", encoding="utf-8")
        output = root / "saved.json"
        env = {k: v for k, v in os.environ.items() if not k.startswith("MARCH7TH_")
               and k not in ("M7A_SESSION_LAYOUT", "M7A_DATA_DIR", "M7A_DATA_RECOVERY_PENDING")}
        env["M7A_DISABLE_TELEMETRY"] = "1"
        with (root / "editor.log").open("wb") as log:
            process = subprocess.Popen([str(executable), "--data-dir", str(data), "--edit-task-settings", str(output)],
                                       cwd=executable.parent, env=env, stdout=log, stderr=subprocess.STDOUT)
            found = False

            @callback_type
            def find_window(hwnd, _):
                nonlocal found
                pid = wintypes.DWORD()
                api.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
                if pid.value == process.pid:
                    title = ctypes.create_unicode_buffer(256)
                    api.GetWindowTextW(hwnd, title, len(title))
                    if title.value == "独立任务设置":
                        found = bool(api.PostMessageW(hwnd, 0x0010, 0, 0))  # WM_CLOSE，等同取消
                        return False
                return True

            try:
                deadline = time.monotonic() + 60
                while process.poll() is None and not found and time.monotonic() < deadline:
                    api.EnumWindows(find_window, 0)
                    time.sleep(0.1)
                code = process.wait(timeout=15) if found or process.poll() is not None else None
                if not found or code != 2 or output.exists():
                    raise RuntimeError(f"Packaged task settings editor failed: window={found}, exit={code}")
            finally:
                if process.poll() is None:
                    process.kill()
                    process.wait(timeout=10)
        print("Packaged task settings editor opened and canceled successfully.")


if __name__ == "__main__":
    main()
