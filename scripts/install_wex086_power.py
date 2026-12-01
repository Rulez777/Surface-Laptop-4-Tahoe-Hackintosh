#!/usr/bin/env python3
"""Optional SL4 WhateverXe 0.8.6 Heap/Power beta, after successful Metal boot."""
import argparse, hashlib, json, os, plistlib, subprocess, sys, tempfile, zipfile
from pathlib import Path

ARCHIVE='SL4-WhateverXe-0.8.6-Heap-Power-beta.zip'
ARCHIVE_SHA='b684905777c8689f120313ffcd8dbec5bd8ab57b83a476cf99cce46bf3704b74'
BIN_SHA='0a0665996eca4c3e7bf241bea2f41fec78405cccbc68031f993089d6795a4838'
TARGET='WhateverXe-SL4-086-Heap-Power.kext'
PRIOR='WhateverXe-SL4-RCS-V017-TRIAL.kext'
BIN='Contents/MacOS/WhateverXe'
INFO='Contents/Info.plist'
GUID='7C436110-AB2A-4BBB-A880-FE41995C9F82'
OLD_SHA={'94669172f4c2a52937b587c5eb3fdb73ff030963397aa094e575d9c4b54863d3','1d8a55f44f1d487c931a3638ef40dcb3f3f9a329984600bf0ce86b2277166bc7','761bbc610fcda3d3293e8226b64528eb6a30a3b54d1bc419b09dc4a15eb253c7','404d32127ad1792cc2d4f36c6f7b63bee35d21bcb80c3bbd2114802cb571cae9'}
PROFILES={'stock':(), 'pl15':('-wex-sl4-pl15','-wex-sl4-balance-4-28'), 'pl30':('-wex-sl4-pl30','-wex-sl4-balance-4-28')}
REMOVE=set(sum(PROFILES.values(),()))|{'-wex-sl4-rcs-singleport','-wex-sl4-rcs-nativequeue-trial','-wex-sl4-rapl-cap','-wex-sl4-rapl20','-wex-sl4-pl1-22-balance-trial','-wex-sl4-windows-15-25-trial','-wex-sl4-windows-mmio-parity'}
def sha(raw): return hashlib.sha256(raw).hexdigest()
def require(ok,msg):
    if not ok: raise RuntimeError(msg)
def read_bundle(path):
    require(path.is_file() and sha(path.read_bytes())==ARCHIVE_SHA,'Wrong 0.8.6 package checksum')
    with zipfile.ZipFile(path) as z:
        m=json.loads(z.read('MANIFEST.json'))
        require(m['version']=='0.8.6' and m['no_private_efi'] and m['experimental'],'Invalid manifest')
        require(set(z.namelist())==set(m['sha256'])|{'MANIFEST.json'},'Unexpected members')
        for name,h in m['sha256'].items():
            require(not Path(name).is_absolute() and '..' not in Path(name).parts and sha(z.read(name))==h,'Bad member: '+name)
        b=z.read('WhateverXe.kext/'+BIN); i=z.read('WhateverXe.kext/'+INFO)
        p=plistlib.loads(i)
        require(sha(b)==BIN_SHA and p['CFBundleVersion']=='0.8.6' and p['CFBundleIdentifier']=='org.b00t0x.WhateverXe','Wrong binary/metadata')
        return b,i

def selected(c):
    es=[(n,e) for n,e in enumerate(c['Kernel']['Add']) if e.get('Enabled') and 'WhateverXe' in e.get('BundlePath','')]
    require(len(es)==1 and es[0][1]['BundlePath'] in (PRIOR,TARGET),'Finish normal Quick Start first; unknown graphics configuration')
    n,e=es[0]
    require(any(x.get('Enabled') and x.get('BundlePath')=='Lilu.kext' for x in c['Kernel']['Add'][:n]),'Lilu must precede WhateverXe')
    require(e.get('ExecutablePath')==BIN and e.get('PlistPath')==INFO,'Unexpected kext paths')
    return e

def candidate(raw,profile):
    c=plistlib.loads(raw); e=selected(c)
    args=c['NVRAM']['Add'][GUID]['boot-args'].split()
    require(all(x in args for x in ('-allow3d','-disablegfxfirmware','-wex-sl4-tgl-dmc','-wex-sl4-heap-depth-trial')),'Working Tahoe graphics baseline required')
    require('boot-args' in c['NVRAM']['Delete'][GUID],'Missing boot-args Delete')
    args=[x for x in args if x not in REMOVE]+list(PROFILES[profile])
    e['BundlePath']=TARGET; e['Comment']='SL4 WhateverXe 0.8.6 Heap/Power beta ('+profile+')'
    c['NVRAM']['Add'][GUID]['boot-args']=' '.join(args)
    return plistlib.dumps(c,sort_keys=False)

def atomic_write(path,raw):
    fd,name=tempfile.mkstemp(prefix='.sl4-wex086-',dir=path.parent)
    try:
        with os.fdopen(fd,'wb') as f: f.write(raw); f.flush(); os.fsync(f.fileno())
        require(Path(name).read_bytes()==raw,'Temporary write mismatch')
        os.replace(name,path); require(path.read_bytes()==raw,'Write verification failed')
    finally: Path(name).unlink(missing_ok=True)

def run(*args): return subprocess.check_output([str(x) for x in args],text=True)

def main():
    import enable_xe_macos as base
    import install_reference_20261125 as ref
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=('check','apply','rollback'));p.add_argument('--profile',choices=PROFILES,default='stock');p.add_argument('--bundle',required=True,type=Path);p.add_argument('--ocvalidate',required=True,type=Path);a=p.parse_args()
    require(os.geteuid()==0,'Use sudo from an administrator login')
    b,i=read_bundle(a.bundle)
    if a.action!='rollback':
        base.system_check()
        require(run('/usr/bin/sw_vers','-buildVersion').strip()=='25G241','Only exact Tahoe build 25G241 supported')
        require('Metal Support: Metal 2' in run('/usr/sbin/system_profiler','SPDisplaysDataType'),'Working Metal prerequisite')
        require('"revision-id" = <01000000>' in run('/usr/sbin/ioreg','-r','-n','IGPU','-lw0').lower(),'Exact GPU revision 1 required')
        if a.profile!='stock': require("AC Power" in run('/usr/bin/pmset','-g','ps'),'Connect AC for a power-profile trial')
    with ref.mounted() as efi:
        oc=efi/'OC';cfg=oc/'config.plist';win=efi/'Microsoft/Boot/bootmgfw.efi';raw=cfg.read_bytes();wh=sha(win.read_bytes())
        state=oc/'SL4-WEX086-state.json';backup=oc/'config-SL4-WEX086-original.plist';target=oc/'Kexts'/TARGET
        base.validate_config(raw,a.ocvalidate)
        active=selected(plistlib.loads(raw)); prior=oc/'Kexts'/active['BundlePath']
        if a.action=='rollback':
            require(state.is_file() and backup.is_file(),'No 0.8.6 rollback state')
            m=json.loads(state.read_text());new=backup.read_bytes()
            require(sha(raw)==m['current'] and sha(new)==m['original'] and wh==m['windows'],'Configuration changed; review backup manually')
            old=oc/'Kexts'/selected(plistlib.loads(new))['BundlePath']
            require(sha((old/BIN).read_bytes())==m['old_binary'],'Original driver changed')
            base.validate_config(new,a.ocvalidate);atomic_write(cfg,new)
            require(sha(win.read_bytes())==wh,'Windows boot manager changed');state.unlink();backup.unlink();os.sync()
            print('RESTORED original OpenCore selection. Reboot. Unselected 0.8.6 retained.');return
        new=candidate(raw,a.profile);base.validate_config(new,a.ocvalidate)
        if state.exists():
            m=json.loads(state.read_text()); require(active['BundlePath']==TARGET and sha(raw)==m['current'] and wh==m['windows'] and sha(backup.read_bytes())==m['original'],'Existing profile state changed; manual review required')
        else:
            require(not backup.exists() and active['BundlePath']==PRIOR and sha((prior/BIN).read_bytes()) in OLD_SHA,'Unknown previous driver or rollback state')
            m={'original':sha(raw),'windows':wh,'old_binary':sha((prior/BIN).read_bytes())}
        if target.exists(): require((target/BIN).read_bytes()==b and (target/INFO).read_bytes()==i,'Existing target differs; no overwrite')
        if a.action=='check': print('READY',a.profile,'no changes; reboot required after apply');return
        if not target.exists():
            (target/BIN).parent.mkdir(parents=True);atomic_write(target/BIN,b);atomic_write(target/INFO,i)
        if not backup.exists(): atomic_write(backup,raw)
        require(cfg.read_bytes()==raw and sha(win.read_bytes())==wh,'EFI changed during staging')
        previous=state.read_bytes() if state.exists() else None
        m['current']=sha(new);m['profile']=a.profile
        atomic_write(state,(json.dumps(m,indent=2)+'\n').encode())
        try: atomic_write(cfg,new);base.validate_config(cfg.read_bytes(),a.ocvalidate)
        except BaseException:
            atomic_write(cfg,raw)
            if previous is None: state.unlink(missing_ok=True);backup.unlink(missing_ok=True)
            else: atomic_write(state,previous)
            raise
        require(sha(win.read_bytes())==wh,'Windows boot manager changed');os.sync()
        print('STAGED',a.profile,'reboot required; verify IORegistry readback; not a live power control')

if __name__=='__main__':
    try: main()
    except Exception as e: print('SL4 WEX086 STOP:',e,file=sys.stderr);sys.exit(1)
