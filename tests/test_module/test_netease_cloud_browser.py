"""显式指定 MARCH7TH_DRIVER_PATH 时，用离线 Chromium 验证悬浮窗与触摸命中。"""
import os
from types import SimpleNamespace
from urllib.parse import quote

import pytest
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service

from module.game import netease_cloud as netease


@pytest.fixture(scope="module")
def browser():
    driver_path = os.getenv("MARCH7TH_DRIVER_PATH")
    if not driver_path:
        pytest.skip("离线浏览器验证需显式指定 MARCH7TH_DRIVER_PATH，不自动下载驱动")
    options = Options()
    options.add_argument("--headless=new")
    options.add_argument("--disable-background-networking")
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        options.add_argument("--no-sandbox")
    if binary := os.getenv("MARCH7TH_BROWSER_PATH"):
        options.binary_location = binary
    driver = netease.webdriver.Chrome(options=options, service=Service(driver_path))
    try:
        yield driver
    finally:
        driver.quit()


@pytest.fixture
def player(browser):
    # 复现已验证的播放器、浮球和独立提示层；不访问网易或导入登录态。
    html = """<!doctype html><meta charset="utf-8"><style>
        body {margin:0} .video, video {position:absolute;inset:0;width:100%;height:100%}
        .flyme {position:absolute;left:0;top:340px;width:100px;height:80px;z-index:10}
        .flyme span {display:block;width:100%;height:100%;visibility:visible;pointer-events:auto}
        .confirm-shade {position:absolute;left:700px;top:100px;width:300px;height:100px;z-index:20}
        </style><div id="app"><div class="video"><video></video></div>
        <div class="flyme move new left"><span>礼包角标</span></div>
        <div class="confirm-shade">剩余免费时长不足2分钟</div></div>
        <script>window.hits=[];document.addEventListener('touchstart', e=>hits.push(e.target.tagName));</script>"""
    browser.get("data:text/html;charset=utf-8," + quote(html))
    cfg = SimpleNamespace(get_value=lambda _key, default=None: default)
    controller = netease.NeteaseCloudController(cfg)
    controller.driver = browser
    controller._mode(True)
    controller._geometry = {"x": 0, "y": 0, "w": 1920, "h": 1080}
    try:
        yield controller
    finally:
        controller.driver = None


def test_float_and_badge_become_transparent_to_touch(player):
    driver = player.driver
    assert driver.execute_script("return document.elementFromPoint(8,370).tagName") == "SPAN"
    driver.execute_script(netease._FLOAT_GUARD_SCRIPT)
    player._touch("down", 5, 247)
    player._touch("move", 35, 247)
    player._touch("up")
    assert driver.execute_script("return hits") == ["VIDEO"]
    assert driver.execute_script("return getComputedStyle(document.querySelector('.flyme span')).visibility") == "hidden"
    assert driver.execute_script("return document.elementFromPoint(8,370).tagName") == "VIDEO"


def test_new_or_moved_float_remains_hidden(player):
    driver = player.driver
    driver.execute_script(netease._FLOAT_GUARD_SCRIPT)
    driver.execute_script("""
        const previous=document.querySelector('.flyme'), next=previous.cloneNode(true);
        previous.remove(); next.style.left='500px'; document.querySelector('#app').appendChild(next);
    """)
    assert driver.execute_script("return document.elementFromPoint(508,370).tagName") == "VIDEO"
    # 前端删除样式后再次应用也不产生重复节点。
    driver.execute_script("document.getElementById('m7a-netease-float-guard').remove()")
    driver.execute_script(netease._FLOAT_GUARD_SCRIPT)
    driver.execute_script(netease._FLOAT_GUARD_SCRIPT)
    assert driver.execute_script("return document.querySelectorAll('#m7a-netease-float-guard').length") == 1
    assert driver.execute_script("return document.elementFromPoint(508,370).tagName") == "VIDEO"


def test_time_and_disconnect_dialogs_remain_visible_and_block_touch(player):
    driver = player.driver
    driver.execute_script(netease._FLOAT_GUARD_SCRIPT)
    assert "不足2分钟" in driver.find_element("css selector", ".confirm-shade").text
    driver.execute_script("document.querySelector('.confirm-shade').textContent='网络连接中断，请重新连接'")
    assert driver.find_element("css selector", ".confirm-shade").is_displayed()
    with pytest.raises(netease.NeteaseCloudError) as caught:
        player._touch("down", 500, 100)
    assert caught.value.code == "input_obstructed"
    assert driver.execute_script("return hits") == []


def test_guard_is_scoped_to_netease_player(player):
    player._protect_player()
    assert player.driver.execute_script("return document.getElementById('m7a-netease-float-guard')") is None
    assert player.driver.execute_script("return document.elementFromPoint(8,370).tagName") == "SPAN"
