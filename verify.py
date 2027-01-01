from pathlib import Path
import plistlib,re
from mod import locate,sha,BASE,P
f=locate()
h=sha(f.read_bytes())
print('资源包',h,'原版' if h==BASE else '本地修改版' if (P/'installed-hashes').exists() and h in (P/'installed-hashes').read_text().splitlines() else '未知版本')
log=Path.home()/'Library/Logs/Unity/Player.log'
if log.exists():
 text=log.read_text(errors='ignore')
 if 'TheEscapists2.app/Contents/' in text:
  print('Unity 日志',log.stat().st_mtime)
  for line in text.splitlines():
   if re.search(r'loading bundle rewiredinputsettings|Rewired:|Exception:|GLOBALSTART_MODE SHOW_FRONTEND|failed to load.*rewired|OnSelect CampaignButton',line,re.I):print(line[:140])
prefs=Path.home()/'Library/Preferences/unity.Team 17 Digital ltd..The Escapists 2.plist'
if prefs.exists():
 for g in sorted(set(k.split('hardwareGuid=')[-1] for k in plistlib.loads(prefs.read_bytes()) if 'JoystickMap' in k and '11182835' in k and 'hardwareGuid=' in k)):
  print('历史设备记录',g)
