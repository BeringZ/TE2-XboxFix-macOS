# 设计与验证

## 选择配置修复的依据

本机 Unity 5.5.0f3、Mono、x86_64。旧 Rewired 的 macOS 原生路径已经能接到实体手柄。原先存下的 Xbox Wireless Controller 1118:2835 设备标识关联全零硬件 GUID。通用表的 UI_Submit 为 Button 1，UI_Cancel 为 Button 2。实测 HID 页面 09 的 A/B/X/Y/LB/RB usage 为 1、2、4、5、7、8。原表以连续编号解释这些功能，甚至把格挡和攻击当成数字按钮。

进一步检查发现，Xbox One 主表之外已有 Xbox One S Bluetooth 变体（045e:02e0、10 个按钮、6 个轴、1 个方向帽）。此前关于主表用四个按钮表示方向键的结论不适用于这个变体。本方案继承其独立双摇杆、双扳机、方向帽、扳机校准和 Xbox 模板，再单独匹配新设备。菜单 A/B 实测成功，因此没有安装 BepInEx、修改程序集或增加独立输入源。避免维护旧版 Mono 的加载器和引入第二路输入。

## 实现

1. 从 Steam 库和 641990 清单定位游戏。只接受已核验资源包或本机安装记录中的输出。原件 SHA-256 为 `e95dda905012a7c5173be1b9468613c7600770b8427be328522627ff6f41edd6`。
2. 从备份读取 UnityFS 场景包 rewiredinputsettings，在对象 165 的 osx.variants 末尾追加目标型号的两种枚举计数。HID 有 15 个 Button 页元素，另有一个 Consumer 页元素。为兼容统计差异分别匹配 15、16，均要求配置中的厂商、PID、名称、6 轴和 1 hat。原有主表和旧变体按原顺序保留。Rewired 自行执行匹配和玩家分配，Mod 不创建虚拟设备。
3. 6 个已观察数字键按捕获结果转为零基序号。未实按的 View、Menu、L3、R3 分别参考 [Chromium macOS MapperXboxBluetooth](https://raw.githubusercontent.com/chromium/chromium/main/device/gamepad/gamepad_standard_mappings_mac.mm) 的 10、11、13、14。它是另一种实现的参考，不证明本机四键已通过。右杆、方向帽和扳机沿用游戏蓝牙变体。Xbox/Guide 和 Share 等系统键没有新设游戏动作。
4. 重打包后检查对象清单和逐对象字节，再检查新增变体。写前检查游戏进程、现有哈希和备份，同目录临时文件原子替换，写后再次核对。首次成功安装与重装均为 `3fbe4e86fec6e754d9bd26c8909b4720c1ce794b4cb30ac66dc18c29975285fe`。卸载实测恢复原 SHA-256。不会清理玩家存档或覆盖游戏更新。
5. 测试覆盖原始定义等价、按键序号、方向帽、轴保留、可选校准、交换扳机、重复绑定拒绝与错误版本拒绝。日志确认加载到 SHOW_FRONTEND，用户确认 A/B。没有独立测得最终硬件 GUID。实玩、其他设备共存、短按与组合按键仍需实测。

## 边界

设备名或协议不同的型号将继续使用游戏原有识别规则。未对所有未知控制器强制套用 Xbox 表。当前无需键鼠模拟、内核驱动、系统权限更改或 Steam 启动参数。启用可选诊断只筛选游戏现有日志，不改变输入。已有手柄漂移与错键分开处理。
