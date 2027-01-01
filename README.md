<img align="right" src="./assets/app/images/mascot/chibi_cloud.webp" width="132" alt="坐在云上操作电脑的三月七">

# 三月七小助手 · 网易云游戏适配版

**简体中文** · [繁體中文](README_TW.md) · [English](README_EN.md) · [日本語](README_JA.md) · [한국어](README_KR.md)

本项目基于 [moesnow/March7thAssistant](https://github.com/moesnow/March7thAssistant)，为桌面版新增了 **网易云游戏**。你可以在浏览器里完成《崩坏：星穹铁道》的日常任务，无需在电脑上安装游戏，也不用连接手机。

[从源码启动](#从源码启动) · [试刷一次花萼](#试刷一次花萼) · [按星期安排任务](#按星期安排任务) · [网易云游戏详细指南](assets/docs/NeteaseCloud.md)

## 两种云游戏怎么选

| 在「设置 → 运行方式」中选择 | 游戏界面 | 适合的任务 |
| --- | --- | --- |
| **网易云游戏**（实验性） | 普通区安卓版，触屏操作 | 清体力、每日实训、领取奖励、历战余响、国服兑换码 |
| **云·星穹铁道**（米哈游官方） | 桌面版，键鼠操作 | 日常，以及货币战争、差分宇宙、混沌回忆等周常 |

网易模式通过浏览器截取画面、模拟点按和滑动，与安卓设备共用 `touch_720` 任务流程。小助手会自动设置 1280 × 720 的横屏画面，无需调整桌面分辨率。**货币战争、差分宇宙等桌面任务在网易模式下不可用。**

本地客户端、安卓设备（ADB）和 PlayCover 也可以继续使用，详见[通用设置](assets/docs/Reference.md)。

## 从源码启动

这个分支暂未发布安装包。下面的命令会把源码下载到独立文件夹，原版小助手可以继续保留。

准备好 [Git](https://git-scm.com/downloads)、[uv](https://docs.astral.sh/uv/getting-started/installation/) 和 Chrome 或 Chromium。项目支持 Python 3.12 至 3.14，下面用 uv 准备 Python 3.12 环境。

```sh
git clone --recurse-submodules https://github.com/silverwolf-lv9999/March7thAssistant.git March7thAssistant-netease
cd March7thAssistant-netease
uv sync --locked --python 3.12
uv run python -m tools.i18n compile
uv run python app.py --data-dir ../m7a-netease
```

最后一行打开图形界面。示例把设置、登录态和运行记录放在源码目录旁的 `m7a-netease` 文件夹里。下次从源码目录执行最后一行即可，记得保留 `--data-dir` 参数。

### 首次登录

1. 完成首次使用确认，在向导或「设置 → 运行方式」选择「网易云游戏」，点「打开浏览器准备登录」。
2. 手动登录网易账号。输入手机号后点 **「密码登录」**，不要点会发送短信验证码的「下一步」。
3. 小助手会进入普通区，**从这时起就会消耗免费时长**。如游戏要求登录米哈游账号，请在游戏内完成登录。进入主界面后核对角色，并把游戏语言设为简体中文。
4. 回到小助手，点「完成并关闭浏览器」。等登录态保存完毕，再启动任务。

### 试刷一次花萼

第一次建议保留浏览器窗口，亲自看一轮。下面的操作会实际消耗开拓力。

1. 在「任务 → 清体力 → 体力计划」里只放一项 **拟造花萼（金）· 回忆之蕾 × 1**，取消勾选「完成计划后继续清体力」。
2. 关闭「使用燃料」和「使用后备开拓力」。在总览单独启动「清体力」。
3. 打开「运行 → 运行记录」，确认只完成了 1 次挑战并正常退出。体力计划默认会移除已完成的项目，**再次运行前先检查计划和默认副本**。

试跑成功后，在「任务」里选好每天要做的项目，再点「开始完整运行」。如需隐藏浏览器窗口，在「设置 → 运行方式」勾选「启用无窗口模式（后台运行）」。

## 按星期安排任务

同一角色可以周一用官方云打周常，周二到周日用网易云做日常。每个数据目录保存一种运行方式，用两条计划分别启动。

**周一用官方云。** 退出小助手，用单独的数据目录打开图形界面。

```sh
uv run python app.py --data-dir ../m7a-official
```

选择「云·星穹铁道」，登录同一角色并启用所需周常。在「运行 → 定时计划」添加「完整运行」，只勾周一。小助手要在触发前启动，可以最小化到托盘。

**周二到周日用网易云。** 沿用上面准备好的 `../m7a-netease`。在系统计划任务中把工作目录设为源码目录，只勾周二到周日，执行以下命令。

```sh
uv run python main.py main --data-dir ../m7a-netease --non-interactive --after-finish None --scheduled
```

两个目录各自记录进度。历战余响和自动兑换码建议只在一边启用。检查两条计划的下次运行时间，避免同时操作同一角色。Windows 上如需显示浏览器，请在任务计划程序中选择「仅当用户登录时运行」。

## 运行中遇到问题

| 现象 | 小助手的处理和下一步 |
| --- | --- |
| 排队一直没进游戏 | 默认最多等 10 分钟。可以在「运行方式」调整「网易最大排队时间（秒）」 |
| 免费时长读不到或不足 1 分钟 | 停止进入游戏，不会自动购买时长。先在网易普通区确认余额 |
| 左侧悬浮球或网页菜单遮挡画面 | 小助手会隐藏悬浮球。其他弹窗挡住落点时会停止点击，看到 `input_obstructed` 可切回有窗口模式检查 |
| 视频卡住或掉线 | 最多尝试重连两次。若副本中途断线，重试前先核对运行记录和剩余开拓力 |
| 无窗口模式提示登录失效 | 回到「打开浏览器准备登录」重新登录。换电脑可用「登录态迁移」导出和导入 |

**登录态文件可以直接用于登录账号。** 只在自己的设备间私下传输。请勿把登录态、浏览器资料、完整配置或含账号信息的截图上传到 GitHub。

## 实测范围与部署

在 Linux 上，无窗口运行的 Chromium 已完成一次「回忆之蕾」挑战。2027-01-01，Windows 有窗口 Chrome 单次完整运行完成了 6 次侵蚀隧洞、每日实训 500/500 和领奖，并正常退出。长期定时运行的稳定性、实际排队、时长耗尽和副本中途断线恢复仍待验证。

- [实测记录](assets/docs/NeteaseCloud.md#本次验证)包含副本结算、悬浮球防误触和兑换码输入的验证结果。
- [Docker 部署](assets/docs/NeteaseCloud.md#docker-部署)使用本仓库的 [Compose 文件](docker-compose.netease.yml) 从源码构建。先在桌面完成登录。完整镜像和 macOS 上的网易模式尚未实机验证。
- [配置示例](assets/config/config.example.yaml)列出了浏览器、超时和任务参数。运行 `uv run python main.py --data-dir ../m7a-netease --list` 可以查看当前配置支持的命令。

## 更新与切回

程序内的更新渠道仍指向上游。要保留这个分支的功能，请在源码目录更新，随后用原来的 `--data-dir` 启动。

```sh
git pull --ff-only
git submodule update --init --recursive
uv sync --locked
uv run python -m tools.i18n compile
```

想改回官方云游戏，先停用网易的定时计划，等当前任务结束后，在「设置 → 运行方式」选择「云·星穹铁道」。如果已经按星期分开配置，直接使用官方云的数据目录即可。

## 项目来源

感谢 [moesnow 和原项目贡献者](https://github.com/moesnow/March7thAssistant/graphs/contributors) 提供桌面界面、识别资源和自动化任务。本分支沿用 [GNU GPL v3](LICENSE)。网易云游戏适配的上游讨论见 [PR #1770](https://github.com/moesnow/March7thAssistant/pull/1770)。
