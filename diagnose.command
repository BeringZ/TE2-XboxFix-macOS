#!/bin/sh
set -eu
cd "$(dirname "$0")"
/usr/bin/python3 verify.py
if /usr/bin/python3 -c 'import json,sys;sys.exit(0 if json.load(open("config.json"))["diagnostics"] is True else 1)'; then
 mkdir -p private
 log="private/menu-$(date +%Y%m%d-%H%M%S).log"
 echo "正在记录游戏菜单焦点和 Rewired 警告，按 Ctrl+C 结束。日志路径为 $log"
 tail -n 0 -F "$HOME/Library/Logs/Unity/Player.log" | /usr/bin/awk '/^\*\*DART\*\* OnSelect [[:alnum:]_]+$|Rewired: Error creating HID device!/{print $0;fflush()}' | tee "$log"
fi
