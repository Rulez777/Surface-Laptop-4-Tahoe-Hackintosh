#!/usr/bin/env python3
"""Opt-in official WhateverXe 0.8.7 / Graphics 0.4.6 pair for working SL4 Tahoe."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import plistlib
import re
import shutil
import subprocess
import sys
import zipfile

WEX = "WhateverXe-0.8.7-RELEASE.zip"
GRAPHICS = "WhateverXe-Graphics-0.4.6.pkg"
WEX_SHA = "0d4de812b16fd5cce661383a40db1c064d31fcd612858a04536bd29d9d3773b9"
GRAPHICS_SHA = "70d5045937c3d34dabf6c5b7faf001bec904f6c64b6c1d4d0d350bea62200933"
BIN = "Contents/MacOS/WhateverXe"
INFO = "Contents/Info.plist"
BIN_SHA = "81a1c610a7d2a43af4f4970d20152b606081b217cb6f8efa36139ff0fb6b4c3f"
INFO_SHA = "0336440e9586f28471e1a0e59496b34a57d818bc0ec246e2c78a4a6ce487b9f2"
BACKUP = Path("/Library/Application Support/SL4-WEX087-BACKUP")
GUID = "7C436110-AB2A-4BBB-A880-FE41995C9F82"
KNOWN = ("WhateverXe-SL4-RCS-V017-TRIAL.kext", "WhateverXe-SL4-086-Heap-Power.kext", "WhateverXe.kext")
SYSTEM = tuple(Path("/Library") / name for name in (
    "Extensions/AppleIntelTGLCompat.kext",
    "Extensions/AppleIntelTGLGraphics.kext",
    "Extensions/AppleIntelTGLGraphicsFramebuffer.kext",
    "GPUBundles/AppleIntelTGLGraphicsGLDriver.bundle",
    "GPUBundles/AppleIntelTGLGraphicsMTLDriver.bundle",
    "GPUBundles/AppleIntelTGLGraphicsVADriver.bundle",
    "GPUBundles/XeCompilerAdapter.bundle", "GPUBundles/XeOpenCL",
    "KernelCollections/AuxiliaryKernelExtensions.kc",
    "Preferences/FeatureFlags/Domain/CoreMedia.plist"))

def require(ok, message):
    if not ok:
        raise RuntimeError(message)

def sha(data):
    return hashlib.sha256(data).hexdigest()

def file_sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()

def checked_pair(folder):
    archive, pkg = folder / WEX, folder / GRAPHICS
    require(archive.is_file() and file_sha(archive) == WEX_SHA, "Wrong upstream WhateverXe ZIP")
    require(pkg.is_file() and file_sha(pkg) == GRAPHICS_SHA, "Wrong upstream Graphics PKG")
    with zipfile.ZipFile(archive) as z:
        b, i = (z.read("WhateverXe.kext/" + name) for name in (BIN, INFO))
    p = plistlib.loads(i)
    require(sha(b) == BIN_SHA and sha(i) == INFO_SHA and
            p["CFBundleIdentifier"] == "org.b00t0x.WhateverXe" and
            p["CFBundleVersion"] == "0.8.7", "Wrong upstream kext content")
    return b, i, pkg

def selected(raw):
    c = plistlib.loads(raw)
    entries = c["Kernel"]["Add"]
    hits = [(n,e) for n,e in enumerate(entries) if e.get("Enabled") and
            "WhateverXe" in e.get("BundlePath","")]
    require(len(hits) == 1, "Expected exactly one enabled WhateverXe")
    n, e = hits[0]
    require(e["BundlePath"] in KNOWN and e.get("ExecutablePath") == BIN and
            e.get("PlistPath") == INFO, "Unknown WhateverXe configuration")
    require(any(x.get("Enabled") and x.get("BundlePath") == "Lilu.kext" for x in entries[:n]),
            "Lilu must precede WhateverXe")
    flags = c["NVRAM"]["Add"][GUID]["boot-args"].split()
    require("-wex-noaccel" not in flags and "-allow3d" in flags and "-disablegfxfirmware" in flags,
            "Finish accelerated internal boot first")
    return e["BundlePath"]

def run(*args):
    return subprocess.check_output([str(x) for x in args], text=True)

def system_check():
    require(sys.platform == "darwin" and os.uname().machine == "x86_64", "Intel macOS required")
    require(run("/usr/bin/sw_vers", "-buildVersion").strip() == "25G241", "Only validated Tahoe 26.7.1 / 25G241")
    require("i7-1185G7" in run("/usr/sbin/sysctl", "-n", "machdep.cpu.brand_string"), "Unsupported CPU")
    gpu = run("/usr/sbin/ioreg", "-r", "-n", "IGPU", "-lw0").lower()
    require(all(x in gpu for x in ('"device-id" = <499a0000>', '"vendor-id" = <86800000>', '"revision-id" = <01000000>')), "Unsupported GPU")

def tree_digest(path):
    if not path.exists() and not path.is_symlink():
        return None
    entries = [path] + sorted(path.rglob("*")) if path.is_dir() else [path]
    result = []
    for p in entries:
        name = str(p.relative_to(path))
        if p.is_symlink():
            value = "link:" + os.readlink(p)
        elif p.is_dir():
            value = "directory"
        else:
            require(p.is_file(), "Unexpected special file: " + str(p))
            value = file_sha(p)
        result.append((name, value))
    return sha(json.dumps(result, ensure_ascii=True).encode())

def copy_verified(src, dst):
    require(not dst.exists() and not dst.is_symlink(), "Backup target exists: " + str(dst))
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["/usr/bin/ditto", str(src), str(dst)], check=True)
    require(tree_digest(src) == tree_digest(dst), "Copy verification failed: " + str(src))

def restore_system(saved):
    for n, src in enumerate(SYSTEM):
        old = BACKUP / "system" / str(n)
        digest = saved[n]
        if digest is not None:
            require(tree_digest(old) == digest, "Backup corrupt: " + str(old))
    for n, src in enumerate(SYSTEM):
        old = BACKUP / "system" / str(n)
        if tree_digest(src) == saved[n]:
            continue
        if saved[n] is None:
            if src.is_dir() and not src.is_symlink():
                shutil.rmtree(src)
            elif src.exists() or src.is_symlink():
                src.unlink()
            continue
        tmp = src.with_name(src.name + ".sl4-restore")
        copy_verified(old, tmp)
        # Only the explicitly listed package-owned paths are replaced.
        if src.is_dir() and not src.is_symlink():
            shutil.rmtree(src)
        elif src.exists() or src.is_symlink():
            src.unlink()
        os.replace(tmp, src)
        require(tree_digest(src) == saved[n], "Restore failed: " + str(src))

def main():
    import enable_xe_macos as base
    import install_reference_20261125 as ref
    from install_wex086_power import atomic_write
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=("check", "apply", "rollback"))
    p.add_argument("--assets", type=Path, required=True)
    p.add_argument("--ocvalidate", type=Path, required=True)
    a = p.parse_args()
    require(os.geteuid() == 0, "Use sudo from an administrator login")
    system_check()
    if a.action != "rollback":
        b, i, pkg = checked_pair(a.assets)
        require("Metal Support: Metal 2" in run("/usr/sbin/system_profiler","SPDisplaysDataType"), "Working Metal required")
    with ref.mounted() as efi:
        cfg = efi / "OC/config.plist"
        win = efi / "Microsoft/Boot/bootmgfw.efi"
        raw = cfg.read_bytes()
        name = selected(raw)
        k = efi / "OC/Kexts" / name
        require(k.is_dir() and not k.is_symlink(), "Missing active kext")
        base.validate_config(raw, a.ocvalidate)
        win_hash = file_sha(win)
        if a.action == "rollback":
            state = json.loads((BACKUP / "state.json").read_text())
            require(state["config"] == sha(raw) and state["windows"] == win_hash and state["name"] == name,
                    "EFI changed since backup; manual recovery required")
            old_b, old_i = ((BACKUP / n).read_bytes() for n in ("WhateverXe.bin","Info.plist"))
            require(sha(old_b) == state["old_bin"] and sha(old_i) == state["old_info"], "EFI backup corrupt")
            require(file_sha(k/BIN) == BIN_SHA and file_sha(k/INFO) == INFO_SHA,
                    "Active kext changed since upgrade")
            require([tree_digest(x) for x in SYSTEM] == state["after"], "System graphics changed since upgrade")
            restore_system(state["system"])
            atomic_write(k/BIN, old_b)
            atomic_write(k/INFO, old_i)
            require(file_sha(win) == win_hash and cfg.read_bytes() == raw, "EFI changed")
            os.sync()
            (BACKUP / "rolled-back").touch()
            print("Previous graphics files restored. Reboot. Package receipts may still show 0.4.6.")
            return
        old_b, old_i = ((k/n).read_bytes() for n in (BIN,INFO))
        old = plistlib.loads(old_i)
        require(old["CFBundleIdentifier"] == "org.b00t0x.WhateverXe" and old["CFBundleVersion"] in ("0.8.3","0.8.4","0.8.5","0.8.6"), "Unexpected installed version")
        loaded = run("/usr/bin/kmutil", "showloaded")
        require(re.search(r"org\.b00t0x\.WhateverXe \("+re.escape(old["CFBundleVersion"])+r"\)",loaded), "Selected EFI version is not running")
        require(not BACKUP.exists(), "Existing backup; review it before a new upgrade")
        require(all(x.exists() for x in SYSTEM[:6]) and SYSTEM[8].is_file(), "Incomplete previous graphics")
        if a.action == "check":
            print("READY: official pair verified; no driver changes")
            return
        require(input("Close graphics apps, keep recovery USB. Type INSTALL-WEX087: ") == "INSTALL-WEX087", "Cancelled")
        BACKUP.mkdir(mode=0o700)
        private_pkg = BACKUP / GRAPHICS
        shutil.copy2(pkg, private_pkg)
        require(file_sha(private_pkg) == GRAPHICS_SHA, "Private installer copy checksum failed")
        (BACKUP/"config.plist").write_bytes(raw)
        (BACKUP/"WhateverXe.bin").write_bytes(old_b)
        (BACKUP/"Info.plist").write_bytes(old_i)
        saved = [tree_digest(x) for x in SYSTEM]
        for n, src in enumerate(SYSTEM):
            if saved[n] is not None:
                copy_verified(src, BACKUP/"system"/str(n))
        state = {"name": name, "config": sha(raw), "windows": win_hash,
                 "old_bin": sha(old_b), "old_info": sha(old_i), "system": saved}
        (BACKUP/"state.json").write_text(json.dumps(state,indent=2))
        try:
            subprocess.run(["/usr/sbin/installer","-pkg",str(private_pkg),"-target","/"],check=True)
            for part in ("Common","Tahoe"):
                receipt = run("/usr/sbin/pkgutil","--pkg-info","org.b00t0x.WhateverXe."+part)
                require("version: 0.4.6" in receipt, "New package receipt missing")
            require(cfg.read_bytes() == raw and file_sha(win) == win_hash, "EFI changed during installation")
            atomic_write(k/BIN,b)
            atomic_write(k/INFO,i)
            require(file_sha(k/BIN) == BIN_SHA and file_sha(k/INFO) == INFO_SHA, "EFI verification failed")
            state["after"] = [tree_digest(x) for x in SYSTEM]
            (BACKUP/"state.json").write_text(json.dumps(state,indent=2))
        except BaseException:
            try:
                atomic_write(k/BIN,old_b)
                atomic_write(k/INFO,old_i)
                restore_system(saved)
            finally:
                os.sync()
                print("Installation failed; inspect backup at", BACKUP, file=sys.stderr)
            raise
        os.sync()
        print("Official 0.8.7 / 0.4.6 staged. Reboot and verify Metal. Backup:", BACKUP)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("SL4 WEX087 STOP:",e,file=sys.stderr)
        sys.exit(1)
