#!/usr/bin/env python3
"""Opt-in SL4 media coarse power gating; official 0.8.7/0.4.6 prerequisite."""
import argparse, hashlib, json, os, plistlib, subprocess, sys, zipfile
from pathlib import Path
import install_wex087 as official
import install_reference_20261125 as ref
import enable_xe_macos as base
from install_wex086_power import atomic_write

ARCHIVE="SL4-WhateverXe-0.8.7-MediaPG-beta.zip"
ARCHIVE_SHA="bfec551f384ae7f408619490340d2ae5c144f2adc9d1d0f5a2a4cdd56884ab77"
BIN_SHA="4f8b92a8d6727a6c371af9aad20a94c807da10558bd3dd07809c7cadfe9fb56b"
UUID="3F4DB2C2-5C80-38A3-AA75-1680BA66A8AE"
TARGET="WhateverXe-SL4-MediaPG-beta.kext"
FLAG="-wex-sl4-media-pg"
BACKUP_NAME="config-before-SL4-MediaPG.plist"
STATE_NAME="SL4-MediaPG-state.json"
require=official.require
sha=official.sha

def payload(path):
    require(path.is_file() and official.file_sha(path)==ARCHIVE_SHA,"Wrong MediaPG archive")
    with zipfile.ZipFile(path) as z:
        m=json.loads(z.read("MANIFEST.json"))
        expected={"WhateverXe.kext/"+official.BIN,"WhateverXe.kext/"+official.INFO,
                  "LICENSE.txt","wex-sl4-media-pg.patch"}
        require(set(z.namelist())==expected|{"MANIFEST.json"} and len(z.namelist())==len(expected)+1 and
                set(m["sha256"])==expected and m["uuid"]==UUID and m["no_private_efi"] is True,
                "Invalid MediaPG manifest")
        for n in expected: require(sha(z.read(n))==m["sha256"][n],"Invalid archive member")
        b,i=(z.read("WhateverXe.kext/"+x) for x in (official.BIN,official.INFO))
    require(sha(b)==BIN_SHA and sha(i)==official.INFO_SHA,"Invalid driver binary")
    return b,i

def candidate(raw):
    name=official.selected(raw)
    c=plistlib.loads(raw)
    e=next(x for x in c["Kernel"]["Add"] if x.get("Enabled") and x["BundlePath"]==name)
    require(not any(x["BundlePath"]==TARGET for x in c["Kernel"]["Add"]),"Existing MediaPG entry")
    args=c["NVRAM"]["Add"][official.GUID]["boot-args"].split()
    require(FLAG not in args and not any(x.startswith("-wex-sl4-") for x in args) and
            not any(x.startswith("wex-fc-") for x in args),"Remove other SL4 graphics experiments first")
    require("boot-args" in c["NVRAM"]["Delete"].get(official.GUID,[]),"Missing NVRAM boot-args Delete")
    e["BundlePath"]=TARGET;e["Comment"]="SL4 media power gating (beta)"
    c["NVRAM"]["Add"][official.GUID]["boot-args"]=" ".join(args+[FLAG])
    return plistlib.dumps(c,sort_keys=False)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("action",choices=("check","apply","rollback"))
    p.add_argument("--bundle",type=Path,required=True)
    p.add_argument("--ocvalidate",type=Path,required=True)
    a=p.parse_args()
    require(os.geteuid()==0,"Use sudo from an administrator login")
    if a.action!="rollback":
        official.system_check()
        for part in ("Common","Tahoe"):
            receipt=official.run("/usr/sbin/pkgutil","--pkg-info","org.b00t0x.WhateverXe."+part)
            require("version: 0.4.6" in receipt,"Install the official 0.8.7/0.4.6 pair first")
        require("Metal Support: Metal 2" in official.run("/usr/sbin/system_profiler","SPDisplaysDataType"),"Working Metal 2 required")
        require("099DF9BE-CCDC-3C5B-973C-579478AB0C74" in official.run("/usr/bin/kmutil","showloaded").upper(),"Boot the official 0.8.7 driver first")
        b,i=payload(a.bundle)
    with ref.mounted() as efi:
        oc=efi/"OC";cfg=oc/"config.plist";win=efi/"Microsoft/Boot/bootmgfw.efi"
        target=oc/"Kexts"/TARGET;backup=oc/BACKUP_NAME;state=oc/STATE_NAME
        raw=cfg.read_bytes();wh=official.file_sha(win)
        base.validate_config(raw,a.ocvalidate)
        if a.action=="rollback":
            m=json.loads(state.read_text());old=backup.read_bytes()
            require(sha(raw)==m["after"] and sha(old)==m["before"] and wh==m["windows"],"EFI changed; manual recovery required")
            oldk=oc/"Kexts"/official.selected(old)
            require(official.file_sha(oldk/official.BIN)==official.BIN_SHA and
                    official.file_sha(oldk/official.INFO)==official.INFO_SHA,"Original kext changed")
            base.validate_config(old,a.ocvalidate)
            atomic_write(cfg,old);os.sync()
            print("Previous config restored. Reboot. Backup and inactive MediaPG kext retained.")
            return
        oldk=oc/"Kexts"/official.selected(raw)
        require(oldk.is_dir() and not oldk.is_symlink() and
                official.file_sha(oldk/official.BIN)==official.BIN_SHA and
                official.file_sha(oldk/official.INFO)==official.INFO_SHA,"Exact official EFI binary required")
        require(not any(x.exists() or x.is_symlink() for x in (target,backup,state)),"Previous trial exists; review backup")
        new=candidate(raw);base.validate_config(new,a.ocvalidate)
        if a.action=="check":print("READY: exact official pair; unvalidated isolated beta; no changes");return
        require(input("Close graphics apps and keep recovery USB. Isolated build has not been boot-tested. Type INSTALL-MEDIAPG: ")=="INSTALL-MEDIAPG","Cancelled")
        atomic_write(backup,raw)
        try:
            target.mkdir()
            for n,data in ((official.BIN,b),(official.INFO,i)):
                f=target/n;f.parent.mkdir(parents=True,exist_ok=True);atomic_write(f,data)
            require(official.file_sha(target/official.BIN)==BIN_SHA and official.file_sha(target/official.INFO)==official.INFO_SHA,"Staged kext mismatch")
            atomic_write(state,(json.dumps({"before":sha(raw),"after":sha(new),"windows":wh})+"\n").encode())
            require(cfg.read_bytes()==raw and official.file_sha(win)==wh,"EFI changed")
            atomic_write(cfg,new);base.validate_config(cfg.read_bytes(),a.ocvalidate)
            require(official.file_sha(win)==wh,"Windows boot file changed")
        except BaseException:
            if cfg.read_bytes()==new:atomic_write(cfg,raw)
            os.sync();raise
        os.sync()
        print("MediaPG beta staged. Reboot manually; check SL4MediaPGFirst. Original kext preserved.")

if __name__=="__main__":
    try:main()
    except Exception as e:print("SL4 MediaPG STOP:",e,file=sys.stderr);sys.exit(1)
