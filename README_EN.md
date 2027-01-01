<img align="right" src="./assets/app/images/mascot/chibi_cloud.webp" width="132" alt="March 7th using a laptop on a cloud">

# March7th Assistant for NetEase Cloud Gaming

[简体中文](README.md) · [繁體中文](README_TW.md) · **English** · [日本語](README_JA.md) · [한국어](README_KR.md)

This community fork of [March7thAssistant](https://github.com/moesnow/March7thAssistant) adds **NetEase Cloud Gaming** to the desktop app. Run daily tasks in *Honkai: Star Rail* through Chrome or Chromium without installing the game locally or connecting a phone.

[Download for Windows](#download-for-windows) · [Run from source](#run-from-source) · [Weekly schedule](#weekly-schedule) · [Detailed guide in Chinese](assets/docs/NeteaseCloud.md)

## Choose a cloud service

| Settings → Run mode | Game interface | Tasks |
| --- | --- | --- |
| **NetEase Cloud Gaming** (experimental) | Android on the Standard tier (普通区) | Spend Power, Daily Training, rewards, Echo of War and redemption codes for mainland China |
| **Cloud StarRail** (HoYoverse) | Desktop | Dailies, Currency Wars, Divergent Universe, Memory of Chaos and other weekly tasks |

NetEase uses the same `touch_720` tasks as an Android device. The assistant captures the browser video and sends taps and swipes at 1280 × 720. You can keep your desktop resolution. Desktop tasks such as Currency Wars and Divergent Universe require another run mode.

## Download for Windows

Download the Windows x64 preview from [this fork's Releases](https://github.com/silverwolf-lv9999/March7thAssistant/releases). Choose `*full.zip` or `*full.7z`, extract the entire archive and open **March7th Launcher.exe**. It includes the GUI, OCR, integrated browser, driver and upstream runtime components; Python is not required. `update.7z` is for existing installations.

NetEase support is experimental. Follow **Sign in** below before running tasks. Before upgrading, finish any task, exit the app and back up `userdata`; keep that directory when replacing program files. Keep upstream and this fork in separate directories for separate settings and sessions.

## Run from source

For Linux/macOS or source development, install [Git](https://git-scm.com/downloads), [uv](https://docs.astral.sh/uv/getting-started/installation/) and Chrome or Chromium. Windows can also run from source. The project supports Python 3.12–3.14. These commands use Python 3.12.

```sh
git clone --recurse-submodules https://github.com/silverwolf-lv9999/March7thAssistant.git March7thAssistant-netease
cd March7thAssistant-netease
uv sync --locked --python 3.12
uv run python -m tools.i18n compile
uv run python app.py --data-dir ../m7a-netease
```

Run the last line from the source directory each time you open the app. The `--data-dir` option keeps your settings, session and run history in a separate folder next to the source directory.

### Sign in

1. Complete the first-use prompt. In the setup wizard or **Settings → Run mode**, choose **NetEase Cloud Gaming** and click **Open browser to sign in**.
2. Enter your phone number and choose **密码登录** (password sign-in). The **下一步** button triggers an SMS.
3. **Free play time starts counting down when you enter the Standard tier.** Sign in to the game separately if prompted. Verify your character and set the in-game text to **Simplified Chinese**.
4. Once you reach the game’s main screen, click **Finish and close browser** in the assistant. Wait for the session to save.

### Try one Calyx wave

Keep the browser visible for the first run. This test spends Trailblaze Power.

1. In **Task → Spend Power → Power Plan**, add only **Calyx (Golden) → Bud of Memories**, set the count to **1** and clear **Continue farming after the plan**.
2. Turn off **Use Fuel** and **Use Reserved Trailblaze Power**. Start **Spend Power** on its own from **Overview**.
3. Check **Run → Run history** for one completed wave. Completed entries leave the plan by default. Check the plan and the default stage before running again.

Once the test succeeds, select your daily tasks and use **Start full run**. For background operation, enable headless mode in **Settings → Run mode**.

## Weekly schedule

Use one GUI and one data directory, with a separate run mode for each schedule. For example:

| Days | Time | Task | Schedule run mode |
| --- | --- | --- | --- |
| Monday | 04:10 | Full Run | Cloud StarRail |
| Tuesday–Sunday | 04:10 | Full Run | NetEase Cloud Gaming |

1. Prepare both services under **Settings → Run mode**, confirm the same character is signed in, and configure daily and weekly tasks.
2. Add the two schedules under **Run → Schedule**, choosing the days, time, task and **Run mode** for each. You can also give each day its own time and task.
3. Check the mode and next run time in the schedule list. Keep the app running, optionally in the system tray. A visible browser needs a logged-in Windows desktop.

The schedule's mode applies only to that run; it does not change the GUI's current settings. **Use current settings** preserves the behavior of existing schedules. Each schedule can use current task settings or save its own switches, stages, Power plan, teams and weekly options through **Task settings → Separate settings for this schedule → Edit task settings**. Saving or canceling the editor leaves the main settings unchanged. Remaining Power plan counts are saved separately; weekly completion and redemption records still update normally. The services keep separate browser sessions. NetEase runs supported touch tasks; assign Currency Wars, Divergent Universe and other desktop weekly tasks to Cloud StarRail. Retrying from run history preserves the provider and the task settings used for that run.

For an operating-system scheduler, use `python main.py main --run-mode cloud` or `--run-mode netease` with the same `--data-dir`. Explicit cloud modes use the account already signed in through the browser, do not rotate local accounts and cannot be combined with `--account`.

## Limits and troubleshooting

- The default queue limit is 10 minutes. The assistant stops if it cannot read the free balance or less than a minute remains. It never buys time.
- The assistant hides the floating button on the left and stops tapping if a web overlay blocks the target. Check the page with the browser visible.
- Video stalls or disconnects trigger up to two reconnection attempts. Check your remaining Power before retrying an interrupted fight.
- To renew an expired session, sign in again with the browser visible. **Transfer session** lets you move it between your own devices. **Anyone with the exported file may be able to sign in. Keep it private.**

A headless Linux run cleared one Calyx wave. On 2027-01-01, one uninterrupted full run in visible Chrome on Windows completed six Cavern of Corrosion clears, Daily Training at 500/500 and reward collection, then exited normally. Long-term scheduled reliability, live queues, time expiry, mid-battle recovery, macOS and the full Docker build still need verification. See the [test notes](assets/docs/NeteaseCloud.md#本次验证) and [Docker setup](assets/docs/NeteaseCloud.md#docker-部署) in Chinese.

## Update or switch back

The in-app updater follows upstream. To keep this fork, download packaged updates from [this fork's Releases](https://github.com/silverwolf-lv9999/March7thAssistant/releases) and preserve `userdata`. For source installations, run the following from the source directory, then restart with the same `--data-dir`.

```sh
git pull --ff-only
git submodule update --init --recursive
uv sync --locked
uv run python -m tools.i18n compile
```

To use only Cloud StarRail again, disable or edit every schedule that explicitly selects NetEase, wait for the active run to finish and choose **Cloud StarRail** under **Settings → Run mode**. Changing the default mode does not override a schedule's explicit choice.

Thanks to [moesnow and the upstream contributors](https://github.com/moesnow/March7thAssistant/graphs/contributors) for the app, recognition assets and automation tasks. This fork uses the [GNU GPL v3](LICENSE). See [PR #1770](https://github.com/moesnow/March7thAssistant/pull/1770) for the upstream NetEase proposal.
