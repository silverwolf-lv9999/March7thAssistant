# 网易云游戏（实验性）

独立后端 `netease` 使用桌面 Chromium、CDP 截图和触摸输入，复用安卓版 `touch_720` 日常任务。官方云游戏仍使用原来的 `cloud` 后端。

已在 Linux 无头 Chromium 完成一次「回忆之蕾」挑战，在 Windows 可见 Chrome 分两次完成清体力、每日实训和日常领奖。**修复后尚未连续跑完一轮完整日常。排队、自然到时和副本中断重连仍待实机验证，建议先有人看管试跑。**

## 在图形界面使用

需要运行**本 fork 的源码或本 fork 构建的安装包**。上游现成安装包、容器镜像没有网易后端。

1. 打开「设置 → 运行方式」，选择独立的「网易云游戏」卡片。首次配置向导也提供同一选项。切换后自动使用触屏任务，支持清体力、每日实训、领取奖励、历战余响和兑换码。
2. 点击「打开浏览器准备登录」。在新开的 Chrome / Chromium 中手动登录网易账号。**输入手机号后选择“密码登录”，不要点击会发送验证码的“下一步”。**小助手不输入密码，也不自动发送验证码。
3. 登录后会自动进入星铁普通区，**开始消耗免费时长**。如果游戏要求登录米哈游账号，请手动完成，并进入游戏主界面。网易账号与游戏账号是两套账号。
4. 返回准备窗口，点「完成并关闭浏览器」。之后可启用「无窗口运行」，在任务页设置副本和次数，再启动任务。

登录准备和任务不能同时使用同一浏览器资料；准备窗口关闭时会等待保存并退出浏览器。等待时间可以在网易设置中调整。网页验证码或安全验证需要本人处理。

设置页的「登录态迁移」支持选择 JSON 导入、导出；可导入本功能导出的文件或 Playwright storage state。导入会替换当前数据目录的网易登录态，下次启动生效，也可用来切换网易账号。导出文件可以登录账号，请仅在自己的设备间私密传输。界面不显示文件正文或 token。

## 兑换码

网易普通区使用国服兑换码。桌面版网易模式与 ADB 触屏模式开放相同的游戏任务。网易通过 Chromium 控制云手机，无需连接实体手机，也不提供 ADB 设备自检或国际服切换。

- 手动兑换时，打开「工具箱 → 兑换码」，每行填写一条，也可点「获取最新兑换码」。开始后会在游戏内实际提交。
- 自动兑换时，在「领取奖励」中勾选「兑换码」，并启用领取奖励。日常流程会获取有效国服码，跳过已处理记录。升级后原有开关会生效，如不希望自动提交，请先取消勾选。
- 命令行单独运行时，先在同一数据目录配置 `redemption_code` 列表，再运行 `python main.py redemption --data-dir /绝对路径/网易测试数据目录 --non-interactive --after-finish None`。

小助手只向网易星铁播放器传入当前兑换码，支持中文、英文字母和数字。它不读取本机剪贴板，也不将云手机内容复制回本机。检测到反向复制提示时会点背景关闭。网易网页改版、剪贴板更新未确认、输入框文字无法核对时，会跳过当前码并保留重试机会。每条码每次尝试最多点击一次提交。只有游戏给出明确结果才会记录为已处理，兑换成功后会尝试领取邮件奖励。

## 源码与命令行运行

使用项目要求的 Python 3.12+ 和运行依赖，安装 Chromium/Chrome；Selenium 需要匹配版本的驱动。可用环境变量 `MARCH7TH_BROWSER_PATH`、`MARCH7TH_DRIVER_PATH` 指定浏览器和驱动路径。

在独立数据目录的 `config.yaml` 中设置：

```yaml
control_backend: netease
ui_profile: touch_720
browser_headless_enable: true
netease_cloud_state_path: /绝对路径/state.json
netease_cloud_start_timeout: 180
netease_cloud_queue_timeout: 600

# 只验证一次花萼，不继续清空体力。
power_plan:
  - ["拟造花萼（金）", "回忆之蕾", 1]
power_plan_continue: false
use_fuel: false
use_reserved_trailblaze_power: false
prefer_fuel_tickets: false
borrow_enable: false
instance_team_enable: false
relic_bag_cleanup_enable: false
```

从项目根目录运行：

```bash
python main.py power --data-dir /绝对路径/网易测试数据目录 --non-interactive --after-finish None
```

按已保存的配置运行完整日常时，把命令中的 `power` 换成 `main`。如果清体力已成功，只需补做每日实训，换成 `daily`。只补查日常领奖可用 `routine --retry-step reward`。单项重试前请先看运行记录，避免重复消耗开拓力。

项目原有首次使用确认仍适用；若返回退出码 3，须由用户在图形界面完成确认。

`netease_cloud_state_path` 只用于首次导入。导入后，后端在数据目录的 `netease_cloud/` 下独立保存浏览器资料和 `state.json`（Linux/macOS 上文件权限为 `0600`）。后续优先使用自己保存的状态。登录态失效时，使用 GUI 的登录准备或导入功能更新。更换配置中的首次导入路径不会覆盖已保存的状态。

迁移时只保留 `163.com` 和 `cg.163.com` 的 Cookie，以及 `https://cg.163.com` 的本地存储。浏览器跳转到其他站点时，小助手会停止向页面写入登录态。

手机号输入后应选择“密码登录”，不要点击会发送短信的“下一步”。适配器不保存账号密码，也不自动发送验证码。网易登录与游戏内米哈游登录分别保存；若游戏仍需登录，须先手动完成。

浏览器按以下顺序选择：环境变量指定的 Chrome / Chromium 和驱动；本程序已下载的集成 Chrome 与驱动；Selenium 自动发现或下载的 Chrome。网易模式不使用官方云游戏的 WebKit、Edge、缩放、付费时长和登录重启设置。源码部署建议预先安装 Chrome，受限网络中显式指定两个路径，避免首次下载失败。

## 按星期使用不同的云游戏

在同一个 GUI、同一个数据目录里，进入「运行 → 定时计划」，每条内置计划都能选择「运行方式」：沿用当前设置、云·星穹铁道、网易云游戏。时间和星期也分别设置。例如：

| 计划 | 星期 | 时间 | 任务 | 运行方式 |
| --- | --- | --- | --- | --- |
| 周一周常与日常 | 周一 | 04:10 | 完整运行 | 云·星穹铁道 |
| 其余日期日常 | 周二至周日 | 04:10 | 完整运行 | 网易云游戏 |

1. 在设置页分别准备官方云、网易云的登录态，确认两边都是同一角色。两边登录态分别保存，之后无需每天切换设置页。
2. 配置好日常和周常开关。官方云的完整运行可以执行货币战争、差分宇宙等周常；网易完整运行只执行已支持的触屏任务，跳过桌面专属任务。选择单项任务时，不支持的组合会阻止保存和启动。
3. 新建上述两条计划，在「任务设置」选择「这条计划独立设置」，点「编辑任务设置」。在复用的任务页面中，分别设置日常、周常开关、副本、体力计划和队伍，点「保存」返回，再确认这条计划。取消编辑会丢弃草稿。
4. 核对列表中的星期、运行方式、独立任务设置和下次执行时间。也可以设置七条计划，为每天指定不同时间和任务。小助手需要保持启动，可以最小化到托盘；可见浏览器需要登录桌面。

计划中的运行方式仅对本次子进程生效，不改写设置页中的默认值。现有计划默认沿用当前设置。链式任务的每一项也可独立指定云平台，仍受原有互斥、超时和失败后继续策略管理；没有自动跨平台补跑。历史记录的重新运行保留当次显式选择的平台和任务设置，即使原计划后来修改或删除，也使用运行时保存的参数。

默认「沿用当前任务设置」会在运行时读取主界面的当前参数。「这条计划独立设置」首次复制当前任务参数，此后可分别修改，不覆盖主界面或其他计划。登录、连接参数和真实完成记录不进入独立设置。每条独立计划的体力计划剩余次数分别保存，重启和重试后继续使用；只改星期、时间或其他任务选项不重置次数，重新编排体力计划或复制计划会开始新的计数。本地多账号各自计数。周完成记录和兑换记录在同一数据目录中照常更新；多个云平台应登录同一角色。`main` 按周完成记录判断历战余响是否还要执行；单独运行 `routine` 会忽略这条记录。云游戏使用各自浏览器中已登录的账号，不使用本地多账号轮换。首次使用者无需复制其他人的配置或部署私有脚本。

使用操作系统计划任务时，也可从程序目录执行 `python main.py main --run-mode netease --data-dir /绝对路径/共用数据目录 --non-interactive --after-finish None --scheduled`；官方云改为 `--run-mode cloud`。不要与 GUI 重复安排同一任务，不能与 `--account` 同用。Windows 可见浏览器选择「仅当用户登录时运行」。已有两套目录不会自动合并，应先保留备份，选定一份作为共用数据，并重新准备缺失的登录态。

## Docker 部署

在有桌面环境的电脑上先完成 GUI 的首次使用确认、网易及游戏登录准备，导出为 `netease-state.json`。在服务器上使用本 fork 的完整源码（包括子模块）：

```bash
git submodule update --init --recursive
mkdir -p userdata
```

将桌面端已确认的 `config.yaml` 复制到 `userdata/config.yaml`，按需调整任务；将自己导出的 `netease-state.json` 私密传到仓库根目录。无需复制整个浏览器目录。确认文件存在后：

```bash
chmod 600 netease-state.json
docker compose -f docker-compose.netease.yml build
docker compose -f docker-compose.netease.yml up --abort-on-container-exit
```

独立的 [Compose 文件](../../docker-compose.netease.yml) 从当前源码构建镜像，挂载持久数据和只读登录态。容器运行一次 `main` 后退出，按数据目录中的周完成记录判断是否执行历战余响。要测试一次副本，可将 `command` 的任务名 `main` 改为 `power` 并配置上面的单次计划。定时运行由宿主机安排，避免免费时长耗尽后不断重试。

amd64 使用镜像构建时下载的集成 Chrome，arm64 使用镜像中的 Chromium 和驱动。宿主机应能访问网易和游戏服务。无头容器不能处理首次游戏登录、安全验证或过期后的重新登录。需要更新登录态时，在桌面端重新准备并导出。停止容器后替换导入文件，移走 `userdata/netease_cloud/state.json`，再启动以重新导入。

Compose 通过 `MARCH7TH_CONTROL_BACKEND`、`MARCH7TH_UI_PROFILE` 和 `MARCH7TH_NETEASE_CLOUD_STATE_PATH` 覆盖当前进程的运行方式及首次导入路径，不改写配置文件。启动、排队秒数也支持 `MARCH7TH_NETEASE_CLOUD_START_TIMEOUT`、`MARCH7TH_NETEASE_CLOUD_QUEUE_TIMEOUT`。环境变量生效期间，修改同名 GUI 设置不会覆盖环境变量。

退出码 3 表示尚未完成项目原有首次使用确认，请回桌面端完成确认，再复制配置。通用“数据备份”和排查包不包含 `netease_cloud/`，迁移登录态请使用专门的导出功能。

源码版已在 Linux amd64 无头 Chromium 和 Windows 可见 Chrome 上实测。macOS 和完整 Docker 镜像构建尚未实机验证。Compose 配置已单独校验。

## 行为与限制

- 只选择普通区的实际单选框，并确认选中；只读取普通区显示的免费余额。高配区与普通区可能有不同的游戏登录状态。
- 打开网易首页前固定并检查 1280×720 网页视口。进入播放器后切换 Android UA、启用触摸并刷新，保留相同尺寸。无需更改桌面分辨率。
- 启动和重连时，等待横屏视频连续播放且画面中央有内容。截图和触摸使用同一视频区域。布局异常时会暂停输入并尝试恢复，持续异常会显示视口、显示区和视频源尺寸。
- 调试时请复用小助手取得的画面。在 Windows Chrome 140 上，另开 CDP 连接执行带裁剪区域的截图会使模拟视口失效，导致游戏画面移出窗口。
- 视频压缩可能使「获得物品」图标的细线模糊。图标匹配失败时，网易模式会在同一帧上核对顶部标题和底部的「点击空白处关闭」，两处文字都匹配才确认弹窗。
- 自动隐藏网易左侧悬浮球及其角标，并关闭这些控件的触摸响应，避免挡住游戏按钮或干扰识别。规则仅作用于网易播放器，刷新、重连和控件重新创建后仍会应用；不改变账号的原生悬浮球设置。
- 每次触摸开始前检查实际命中元素。目标位置被其他网页弹窗或已展开的网易菜单挡住时，以 `input_obstructed` 停止输入并提示处理；不会隐藏时长、排队或掉线对话框。仍允许结束已有触摸，避免卡住按压。
- 排队有等待上限；剩余时长无法确认、免费时长不足一分钟、真正到时或操作频繁时停止，不自动购买会员或时长。“不足 2 分钟”属于预告，不按已到时处理。
- 视频停滞或连接中断最多尝试重连两次。此恢复逻辑仍需更多实机验证；它不保证副本中途断线后能恢复战斗。
- 仅开放已有触屏日常任务。货币战争、差分宇宙等桌面专用任务不可用。任务结束会关闭小助手启动的浏览器。

登录态、浏览器资料和截图应放在源码仓库之外，不要分享 token 或提交到版本控制。

## 本次验证

2026-12-29，Linux 无头 Chromium：连续清晰视频、Android UA 触摸、网易持久登录均通过验证。发现并修复普通区文字点击无效、读取到其他区余额、两分钟预告误判到时，以及驱动 HTTP 等待短于页面加载等待的问题。

2026-12-29 首次调用 `tasks.game.start_game()` 尝试启动单次副本测试时遇到驱动读取超时；修正后普通区仅剩“小于 1 分钟”免费时长，停止进入。

2026-12-30 北京时间 00:01 开始定时实机验证，检测到普通区免费时长恢复为 30 分钟。使用独立数据目录、保存的登录态和正式 `tasks.game.start_game()` / `tasks.touch.power.run()` 流程，完成「拟造花萼（金）· 回忆之蕾」1 次挑战。日志确认二倍速与自动战斗开启，结算截图显示“挑战成功”、战斗耗时 15 秒、挑战波次 1，结算后开拓力为 193/300。随后退出关卡并返回主界面，00:03:59 关闭浏览器。未使用体力补充或付费时长。

2026-12-31，Windows 可见 Chrome 140，桌面保持 1280×800。修复启动视口和首页按钮遮挡后，`main` 在网易普通区自动读取培养目标，完成 7 次侵蚀隧洞挑战。委托奖励到账后图标识别失败，弹窗挡住后续实训。

加入同帧文字核对后，用原始委托截图回放验证，并在同一角色上仅续跑实训和剩余领奖。实训达到 500/500，五档礼盒均已领取，勋礼等级奖励到账，随后返回主界面并正常退出。两段运行共抽查 98 帧，视口、视频显示区和视频源均为 1280×720。全程只用免费时长，未使用燃料和储备开拓力。截图和运行记录保存在源码仓库外。

同日补充悬浮球实机验证：先复现点击左侧浮球打开菜单；启用防护后，在原位置点按和滑动均命中游戏视频，菜单未打开。页面刷新后规则仍然生效，删除样式后也会在下次输入前恢复。注入临时遮挡层时输入明确返回 `input_obstructed`，网络状态提示保持显示；正式触屏流程从主界面进入手机菜单再返回成功。本次未刷额外副本，验证后已关闭浏览器。

补齐 GUI 后再次用迁移导出的登录态在 Linux amd64 无头 Chrome 复查：61.4 秒进入播放器，连续取得三张 1280×720 截图，视频时间持续推进，游戏启动警告文字清晰可读。随后关闭浏览器，没有额外运行副本。主界面、战斗和结算的实机验证仍为上述 00:01 的一次任务流程。

主回归共 **511 项通过、43 项因平台条件跳过**，涵盖真实离线 Chromium、Qt 设置页与向导、文档锚点、帮助搜索、配置优先级、账号隔离，以及官方云游戏 / ADB / PlayCover 调度回归。独立 Docker Compose 配置校验通过，未构建运行完整镜像。

收尾补充回归 **145 项通过、1 项跳过**（与主回归有重叠），验证主窗口启动入口、运行报告中的网易名称、设置导航、截图失败提示及原有图形设置。CLI 的 `--list --json` 在网易环境变量下也只列出支持的任务。

同日用普通区无头 Chromium 从主界面进入手机菜单和兑换框，分三次写入、粘贴并识别了大写字母加数字、中文、小写字母加数字。三次均出现网易“复制到手机上”提示，点背景关闭后可以正常粘贴。验证后取消兑换、返回主界面并关闭浏览器。没有向游戏提交测试码。正式任务的文字核对用这三组游戏画面离线回放，兑换结果和邮件领取使用模拟测试。

2027-01-01，修正整页“免排队”广告和选区预计等待时间被误认成正在排队的问题，并补充排队阶段和累计等待日志。当天凌晨曾排队超时，第一次补跑也曾入口启动超时，两次均未执行游戏任务，缺少足够证据确认其现场原因。随后在 Windows 可见 Chrome 的网易普通区进行单次完整 `main` 实测：07:26 启动，自动读取培养目标，完成「侵蚀隧洞 · 密伶之径」6 次挑战、委托和勋礼领奖，每日实训达到 500/500 且五档奖励已领取，07:35 正常退出。全程没有人工接管游戏或切换官方云，未使用燃料、储备开拓力或付费时长；78 张进程内抽样帧均为 1280×720，无强制终止和残留进程。本次单次完整运行通过，长期定时运行稳定性、真实排队、时长耗尽和副本中途断线恢复仍待实机验证。相关网易控制器及登录态回归共 76 项通过。

离线浏览器回归测试位于 `tests/test_module/test_netease_cloud_browser.py`，显式设置 `MARCH7TH_DRIVER_PATH` 后运行；未指定时跳过，不会自动下载驱动或访问网易。覆盖浮球子元素、移动和重建、时长/掉线提示保留、触摸阻挡和剪贴板转移。其他回归覆盖登录态筛选、原子保存、会话锁、排队上限、重连次数、Qt 登录准备取消、导入导出、运行方式切换和向导任务范围。单元测试模拟异常场景，不代替自然排队、到时、断线的实机验证。

开发验证示例（先安装项目 `dev` 依赖；Qt 可使用 `QT_QPA_PLATFORM=offscreen`）：

```bash
python -m pytest tests/test_module/test_netease_cloud.py tests/test_module/test_netease_session.py tests/test_module/test_run_mode_visibility.py tests/test_app/test_netease_cards.py tests/test_app/test_setup_dialog.py tests/test_app/test_settings_registry_ui.py -q
docker compose -f docker-compose.netease.yml config --quiet
```

## Fork 发布与回滚

在本 fork 的 GitHub Actions 选择 **Build & Release App → Run workflow → main**，可构建与上游 Windows 正式完整包相同组件的程序包。在该次运行的 **Artifacts → windows-release** 下载，内含 March7thAssistant_full.zip、March7thAssistant_full.7z、update.7z 和构建信息。完整包包含 GUI、命令行、OCR、触屏资源、集成 Chrome / 驱动以及第三方工具，解压后打开 March7th Launcher.exe；网易账号仍需在自己的设备上准备登录。构建会检查完整压缩包中的浏览器和第三方文件，并用打包后的命令行检查网易任务列表。手动运行只上传 Actions 产物；创建版本标签才进入 Release 发布流程。

保留上游 LICENSE、署名和子模块引用。提交源码、测试和文档即可；账号、登录态、浏览器资料、配置、截图和验证日志均不应入库。Git 和 Docker 的忽略规则已覆盖 `netease_cloud/`、默认导出名 `netease-state*.json` 和原有 `userdata/`；自行改名或改数据目录时仍需检查提交清单。

当前上游更新器仍指向上游发行仓库。使用本 fork 期间可设置 `check_update: false`，避免更新提示引导覆盖；正式发布自己的安装包前，需将 `module/update/version_check.py` 的发行仓库和发布工作流设置为自己的 fork。不要向上游的自动更新渠道发布本 fork 的包。

切回原 `control_backend` 即可停用网易后端；独立数据目录可以单独备份或删除。

本功能涉及的文件如下；官方 `module/game/cloud.py` 与 `module/automation/cdp_input.py` 没有改动。

| 范围 | 文件 |
| --- | --- |
| 独立后端与登录态 | `module/game/netease_cloud.py`、`module/game/netease_session.py` |
| 五语翻译 | `assets/locales/march7th.pot`、`assets/locales/*/LC_MESSAGES/march7th.po` |
| 触屏奖励识别 | `assets/touch_720/screens.json`、`module/screen/screen.py`、`tasks/touch/daily.py`、`tasks/touch/rewards.py`、`tasks/touch/synthesis.py`、`tests/test_tasks/test_touch_receipt_recovery.py` |
| GUI 与首次配置 | `app/card/netease_setting_cards.py`、`app/content/backend.py`、`app/content/settings/run_mode.py`、`app/content/setup_model.py`、`app/pages/run_mode.py`、`app/setup/steps.py`、`app/main_window.py`、`app/run/report.py` |
| 配置、任务与显示注册 | `assets/config/config.example.yaml`、`module/config/config.py`、`module/config/platform.py`、`module/connection_values.py`、`module/content_pages.py`、`module/content_visibility.py`、`module/game/__init__.py`、`module/automation/automation.py`、`module/search/setting_text.py`、`module/settings_registry.py`、`tasks/game/__init__.py`、`utils/tasks.py` |
| 兑换码 | `app/toolbox/redemption.py`、`module/overview/plan.py`、`tasks/daily/redemption.py`、`tests/test_app/test_tools_layout.py`、`tests/test_app/test_tools_redemption.py`、`tests/test_tasks/test_adb_redemption.py` |
| 部署、文档与忽略规则 | `docker-compose.netease.yml`、`.gitignore`、`.dockerignore`、`README.md`、`assets/docs/NeteaseCloud.md`、`assets/docs/Docker.md`、`assets/docs/_sidebar.md`、`module/docs/catalog.py` |
| 新增测试 | `tests/test_module/test_netease_cloud.py`、`tests/test_module/test_netease_cloud_browser.py`、`tests/test_module/test_netease_session.py`、`tests/test_app/test_netease_cards.py` |
| 扩展现有回归 | `tests/test_module/test_run_mode_visibility.py`、`tests/test_app/test_adb_service.py`、`tests/test_app/test_adb_setting_cards.py`、`tests/test_app/test_settings_registry_ui.py`、`tests/test_app/test_setup_dialog.py`、`tests/test_app/test_setup_model.py`、`tests/test_app/test_playcover_gui.py`、`tests/test_app/test_playcover_service.py`、`tests/test_app/test_task_launch_notices.py`、`tests/test_app/test_report_dialog.py`、`tests/test_app/test_navigation.py` |
