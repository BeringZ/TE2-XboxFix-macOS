# The Escapists 2 · Xbox Bluetooth fix for macOS

**B selects a menu item and A does nothing?** This unofficial patch adds a Bluetooth profile to the game's local Rewired settings. It targets Xbox Wireless Controller **045e:0b13** on macOS, Steam app 641990, tested on build 27474932. The installer checks the original bundle hash. Other builds or controller IDs may not work.

[Download the installer ZIP](https://github.com/BeringZ/TE2-XboxFix-macOS/releases/latest/download/TE2-XboxFix-macOS.zip) · [中文说明](#中文安装说明)

## Install

1. Quit the game. Extract the whole ZIP to a writable folder you can keep. You need Python 3 and pip at `/usr/bin/python3` (Apple Command Line Tools). The first installation downloads UnityPy 1.25.2 and dependencies into the extracted folder.
2. Review the scripts. In Terminal, type `cd ` with a trailing space, drag the extracted XboxFix folder into Terminal and press Return. Run `sh install.command` without sudo.
3. Keep this folder, including `private/original` and `private/installed-hashes`. Start the game normally from Steam. Try A to enter Campaign and B to go back.

## Restore and troubleshoot

Quit the game and run `sh uninstall.command` in **the same folder** to restore the original bundle. Run `sh diagnose.command` to check its status. If a Steam update or another mod changes the file, the installer refuses to overwrite unfamiliar data. Do not force an old backup onto a new build. The scripts currently print some messages in Chinese.

The menu A/B fix and a byte-for-byte restore were verified on one Mac. Other buttons, gameplay, latency and multiplayer have not been fully tested. This patch does not repair physical stick drift. No game assets, drivers or modified game assemblies are included. Do not share your local backup folder.

## 中文安装说明


macOS Steam 641990，测试版本 27474932，蓝牙 Xbox Wireless Controller 045e:0b13。下载上方 ZIP 并完整解压。需要 /usr/bin/python3 和 pip。请先退出游戏，在终端输入 cd 加空格，拖入解压出的 XboxFix 文件夹并回车，检查脚本后执行 `sh install.command`。首次安装会下载依赖。以后从 Steam 正常启动即可，无需常驻程序。保留本目录，尤其是 private/original 和 private/installed-hashes。

## 使用

- **查看状态**。双击 diagnose.command。它会输出文件哈希、Unity 加载记录与历史设备标识。旧的全零 GUID 可能在修复后继续保留。
- **卸载并恢复原件**。正常退出游戏后，在原安装目录执行 `sh uninstall.command`。恢复只依赖本机 Python 3 和校验通过的备份，不需要联网。
- **重新安装或应用设置**。退出游戏，双击 install.command。已有本地依赖时离线可用。新环境需要 macOS Python 3、pip 及 UnityPy 1.25.2。初次缺少依赖时脚本会将其安装在 bin/deps。
- **Steam 更新**。若 Steam 验证文件后恢复了同一版本，可重新安装。若提示文件未知，请勿强制覆盖。不要把旧备份写回新版本。
- **检查按键**。在战役菜单用 A 进入、B 返回，十字键和左杆移动焦点。进入本地可自由行动的场景后再检验拾取、使用、物品切换、格挡和攻击。右杆在瞄准时检查方向，L3/R3 在有对应操作的场景测试。多人模式需验证玩家归属。

## 可调整项

编辑 config.json，defaults.json 留作参考。退出游戏后重新安装才会应用绑定。脚本始终从原件生成，避免重复叠加。

|字段|用途|
|---|---|
|buttons|属性名是 Xbox 功能，数值是从零开始的按钮序号。换键时交换两个值，不允许重复。|
|swap_triggers|仅在实测左右扳机颠倒时改为 true。|
|right_y_deadzone|右杆纵轴死区，默认 0.2。增大会损失小幅操作。|
|right_y_center|默认 null，沿用原配置。可选归一化轴零点，范围 −0.9 至 +0.9 之间。需通过实际回中及上下端点验证。不要直接填入 Game Controller 读数，因为轴方向和归一化方式可能不同。|
|diagnostics|默认 false。改为 true 后运行 diagnose.command 即可持续记录菜单焦点与 HID 警告到 private，不用重装。按 Ctrl+C 结束。此日志不包含逐帧 Rewired 输入。|

## 开发设备验证

安装、卸载、恢复原件、重装、Steam 启动、加载菜单和用户实按 A 进入、B 返回已通过。没有验证全部按键、多人、游戏内实战或延迟。日志仍有一条未标明设备的 Rewired HID 警告。右杆此前在系统层已有明显偏移，默认未改变中心值。无游戏文件随源码分发。

开发者可在项目根目录运行 `PYTHONPATH=bin/deps /usr/bin/python3 test_mod.py -v`，测试仅使用已备份的本机文件，不写入游戏。技术细节见 DESIGN.md。
