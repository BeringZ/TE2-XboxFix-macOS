import os,sys,hashlib,json,copy,subprocess,tempfile,re,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent
P=HERE/'private'
BASE='e95dda905012a7c5173be1b9468613c7600770b8427be328522627ff6f41edd6'
NAME='rewiredinputsettings'
BACK=P/'original'/NAME
def check(cond,msg):
    if not cond: raise SystemExit(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def locate():
    steam=Path.home()/'Library/Application Support/Steam'
    for lib in [steam]+list(map(Path,re.findall(r'"path"\s+"([^"]+)"',(steam/'steamapps/libraryfolders.vdf').read_text()))):
        manifest=lib/'steamapps/appmanifest_641990.acf'
        if not manifest.exists():continue
        meta=dict(re.findall(r'"(\w+)"\s+"([^"]+)"',manifest.read_text()))
        check(meta['appid']=='641990','Steam app mismatch')
        f=manifest.parent/'common'/meta['installdir']/'TheEscapists2.app/Contents/Resources/Data/StreamingAssets/OSX/AssetBundles'/NAME
        if f.is_file() and not f.is_symlink():return f
    raise SystemExit('未找到本机游戏')
def stopped():
    p=subprocess.run(['/usr/bin/pgrep','-x','TheEscapists2'],capture_output=True)
    check(p.returncode==1 and not p.stderr,'游戏还在运行或无法检查进程，请先退出游戏')
def atomic(f,data):
    with tempfile.NamedTemporaryFile(dir=f.parent,delete=False) as tmp:
        tmp.write(data);tmp.flush();os.fsync(tmp.fileno())
    os.chmod(tmp.name,f.stat().st_mode & 0o777 if f.exists() else 0o600)
    os.replace(tmp.name,f)
def generate(original,cfg):
    import UnityPy
    check(sha(original)==BASE,'不支持该版本')
    env=UnityPy.load(original)
    objects={o.path_id:o for o in env.objects}
    obj=objects[165]
    t=obj.read_typetree()
    check(t['controllerName']=='Xbox One Controller','设备定义异常')
    names={x['_id']:x['_name'] for x in t['elementIdentifiers']}
    variants=t['osx']['variants']
    old=next(v for v in variants if v['matchingCriteria']['productId']==[736])
    binding=cfg['buttons']
    required={names[b['elementIdentifier']] for b in old['elements']['buttons'] if b['sourceType']==0}
    check(set(binding)==required and len(set(binding.values()))==len(binding) and all(type(n)==int and 0<=n<15 for n in binding.values()),'按键必须唯一且在 0–14 之间')
    dz=cfg['right_y_deadzone']
    check(type(dz) in (int,float) and 0<=dz<0.95 and type(cfg['swap_triggers'])==bool,'摇杆或扳机设置无效')
    center=cfg.get('right_y_center')
    check(center is None or (type(center) in (float,int) and -0.9<center<0.9),'右杆中心值无效')
    for n in (15,16):
        v=copy.deepcopy(old)
        v['description']='Xbox BLE 045e 0b13 '+str(n)
        v['matchingCriteria'].update(productId=[2835],vendorId=[1118],buttonCount=n,productName=['^Xbox Wireless Controller$'])
        for b in v['elements']['buttons']:
            if b['sourceType']==0:b['sourceButton']=binding[names[b['elementIdentifier']]]
        for a in v['elements']['axes']:
            if a['elementIdentifier']==3:
                a['axisDeadZone']=float(dz)
                if center is not None:
                    a.update(calibrateAxis=1,axisZero=float(center),axisMin=-1.0,axisMax=1.0)
            if cfg['swap_triggers'] and a['elementIdentifier'] in (4,5):a['sourceOtherAxis']^=1
        variants.append(v)
    obj.save_typetree(t)
    result=env.file.save(packer='original')
    again={o.path_id:o for o in UnityPy.load(result).objects}
    check(again.keys()==objects.keys(),'对象清单改变')
    for i,o in objects.items():
        check(again[i].get_raw_data()==(o.data if i==165 else o.get_raw_data()),'回读失败 '+str(i))
    check(again[165].read_typetree()['osx']['variants'][-1]['matchingCriteria']['productId']==[2835],'回读设备不匹配')
    return result
def main(op):
    target=locate()
    current=target.read_bytes()
    dig=sha(current)
    known=P/'installed-hashes'
    hashes=known.read_text().splitlines() if known.exists() else []
    if op=='status':
        print(target,dig,'原版' if dig==BASE else '已安装' if dig in hashes else '其他版本');return
    check(op in ('install','build','restore'),'invalid command')
    check(dig==BASE or dig in hashes,'文件已更新或有其他修改，拒绝覆盖')
    BACK.parent.mkdir(parents=True,exist_ok=True)
    if not BACK.exists() and dig==BASE:shutil.copy2(target,BACK)
    check(BACK.exists() and sha(BACK.read_bytes())==BASE,'原版备份校验失败')
    data=BACK.read_bytes()
    if op!='restore':
        cfg=json.loads((HERE/'config.json').read_text())
        data=generate(data,cfg)
        if cfg['diagnostics']:print('patch',sha(data),cfg)
        if op=='build':
            atomic(P/'candidate',data);print('回读通过',len(data),sha(data));return
    if current!=data:
        stopped()
        if op=='install' and sha(data) not in hashes:atomic(known,('\n'.join(hashes+[sha(data)])+'\n').encode())
        check(sha(target.read_bytes())==dig,'文件已经变化')
        atomic(target,data)
    check(sha(target.read_bytes())==sha(data),'写入校验失败')
    print(op,sha(data))
if __name__=='__main__':main(sys.argv[1])
