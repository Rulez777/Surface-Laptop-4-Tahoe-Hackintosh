#!/usr/bin/env python3
"""Build a standalone Windows-first Surface Laptop 4 Tahoe Quick Start ZIP.

Public files only; Apple Recovery and upstream binaries are downloaded by
the Windows wizard directly from their publishers. Personal SMBIOS and EFI
are created exclusively on the user's Windows machine.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import zipfile

ROOT=Path(__file__).resolve().parents[1]
OUTDIR="SL4-Tahoe-QuickStart"
FILES=(
 "QuickStart.cmd",
 "QuickStart-Advanced.cmd",
 "README.md",
 "docs/QUICKSTART.md",
 "docs/QUICKSTART-S0IX.md",
 "docs/QUICKSTART-RCS.md",
 "docs/RCS-POSTPATCH-RESET-20261123.md",
 "docs/reports/sl4-rcs-reset-audit-20261123.json",
 "docs/RELEASE-NOTES-RCS.md",
 "docs/RELEASE-NOTES-WINDOWS.md",
 "docs/AUDIO-ALL-IN-ONE.md",
 "docs/AUTOPILOT.md",
 "docs/INTERNAL-BOOT.md",
 "docs/SAFETY.md",
 "docs/DRIVERS.md",
 "docs/UNIVERSAL-SETUP.md",
 "docs/INPUT-KEYBOARD-TRACKPAD.md",
 "docs/SLEEP.md",
 "docs/EDP-WAKE.md",
 "docs/UPSTREAM-DRIVER-REPORTS.md",
 "docs/VALIDATED-METAL-SL4.md",
 "data/seed.lzma.b64",
 "data/sl4_profiles.json",
 "packages/SL4-TGL-Input-SleepWake-v2-beta.zip",
 "packages/SL4-WEX-0.8.3-EDP-KeepSoftSleep.zip",
 "packages/SL4-Dolby-APOMac-Profiles-20261123.zip",
 "packages/SL4-Graphics-Performance-0.1.7-beta.zip",
 "packages/SL4-Reference-20261125-beta.zip",
 "packages/SL4-WhateverXe-0.8.6-Heap-Power-beta.zip",
 "scripts/install_wex086_power.py",
 "scripts/install_wex087.py",
 "scripts/install_media_pg_macos.py",
 "packages/SL4-WhateverXe-0.8.7-MediaPG-beta.zip",
 "research/wex-sl4-media-pg.patch",
 "research/wex-sl4-media-pg-F13B-development.patch",
 "docs/MEDIA-PG.md",
 "scripts/install_edp60_macos.py",
 "packages/SL4-WhateverXe-0.8.7-eDP60-beta.zip",
 "research/wex-sl4-edp-60hz.patch",
 "docs/EDP-60HZ-FIX.md",
 "docs/WHATEVERXE-087.md",
 "docs/WHATEVERXE-086-POWER.md",
 "scripts/install_reference_20261125.py",
 "docs/REFERENCE-20261125.md",
 "experiments/sl4-input/build-bigsurface-sl4.py",
 "experiments/sl4-input/build-bigsurface-sl4-sleepwake.py",
 "experiments/sl4-input/patches/sl4-sleepwake-production.patch",
 "experiments/sl4-input/patches/base-source-hashes.json",
 "research/SSDT-SL4-LIDWAKE.dsl",
 "research/SSDT-SL4-LIDWAKE.aml",
 "scripts/build_sl4_input_sleepwake_pack.py",
 "scripts/build_efi.py",
 "scripts/dvmt60.py",
 "scripts/quiet_boot.py",
 "scripts/prepare_sl4_peripherals.py",
 "scripts/enable_xe_macos.py",
 "scripts/install_sl4_sleepwake_macos.py",
 "scripts/find_internal_esp.py",
 "scripts/audit_rcs_gpu_resets_macos.py",
 "scripts/install_dolby_macos.py",
 "scripts/install_compute_hint_macos.py",
 "scripts/install_hdrp_swsb_macos.py",
 "docs/HDRP-SWSB-FIX.md",
 "scripts/install_sl4_graphics_performance.py",
 "docs/GRAPHICS-PERFORMANCE-V017.md",
 "research/wex-sl4-graphics-v0.1.7-complete.patch",
 "research/wex-sl4-heap-depth-v0.1.7.patch",
 "scripts/auto_verify_first_boot_macos.py",
 "scripts/install_sl4_rcs_stability.py",
 "research/wex-sl4-rcs-singleport.patch",
 "research/wex-sl4-rcs-clean-production.patch",
 "research/upstream/voodoogpio-sl4-tgl-lp-sleepwake.patch",
 "research/upstream/bigsurface-sl4-sam-wake.patch",
 "research/upstream/voodooserial-sl4-tgl-uart.patch",
 "scripts/xe_acceleration.py",
 "scripts/windows_prepare_tahoe.py",
 "scripts/QuickStart-Windows.ps1",
 "scripts/QuickStart-Mac.command",
 "scripts/Start-SL4.ps1",
 "scripts/stage_internal_efi.ps1",
 "scripts/sl4_inventory.py",
 "scripts/sl4_setup.py",
 "scripts/install_audio_macos.py",
 "scripts/install_brightness_macos.py",
 "scripts/install_edp_keep_macos.py",
 "scripts/configure_surface_trackpad.sh",
)
PRIVATE_TOKENS=("SystemSerialNumber","private-eFi-OC","bootmgfw.efi")
INPUT_SHA="11744d792a6c5ec9bc5f77dac4f020b095991c4eb604d7e232d9cab560896018"
DOLBY_SHA="ff029e860aec93763dc5fac3032c154a82fc571deb5cc08b5a9ad005907cc013"
RCS_SHA="bdbb6aad67ebcfc2185281c5ea8dca267cdd6e3c2aad3371bd701e3b5417880d"

def sha(contents):
    return hashlib.sha256(contents).hexdigest()

def build(out):
    if out.exists():raise RuntimeError("Output already exists; refusing overwrite")
    files={}
    for name in FILES:
        src=ROOT/name
        if not src.is_file() or src.is_symlink():
            raise RuntimeError("Missing public source: "+name)
        if name.startswith("EFI/") or name.endswith("config.plist"):
            raise RuntimeError("Personal OpenCore file cannot be bundled")
        files[name]=src.read_bytes()
    if sha(files["packages/SL4-Graphics-Performance-0.1.7-beta.zip"])!=RCS_SHA:
        raise RuntimeError("Surface RCS driver archive SHA-256 changed")
    if sha(files["packages/SL4-Dolby-APOMac-Profiles-20261123.zip"])!=DOLBY_SHA:
        raise RuntimeError("Surface Dolby speaker correction ZIP SHA-256 changed")
    if sha(files["packages/SL4-TGL-Input-SleepWake-v2-beta.zip"])!=INPUT_SHA:
        raise RuntimeError("Surface input/sleep-wake driver ZIP SHA-256 changed")
    if sha(files["packages/SL4-Reference-20261125-beta.zip"])!="c5c9674b9e138d9493c9dcef18f73d58d9ad06e9586364cd66eee6460267e8c1":raise RuntimeError("Reference archive mismatch")
    if sha(files["packages/SL4-WhateverXe-0.8.6-Heap-Power-beta.zip"])!="b684905777c8689f120313ffcd8dbec5bd8ab57b83a476cf99cce46bf3704b74":raise RuntimeError("0.8.6 power archive mismatch")
    if sha(files["packages/SL4-WhateverXe-0.8.7-eDP60-beta.zip"])!="0cc7d2599bd7ec70cf2c0d3f3a7d20dc509dfa5f674bfc3c5649e4d4a89d5ed0":raise RuntimeError("eDP60 archive mismatch")
    if sha(files["packages/SL4-WhateverXe-0.8.7-MediaPG-beta.zip"])!="bfec551f384ae7f408619490340d2ae5c144f2adc9d1d0f5a2a4cdd56884ab77":raise RuntimeError("MediaPG archive mismatch")
    manifest={"media_pg_opt_in_included":True,"media_pg_default":False,"edp60_opt_in_included":True,"edp60_default":False,"wex087_official_pair_opt_in_included":True,"wex086_power_opt_in_included":True,"wex086_power_default":False,"format":1,"reference_20261125_opt_in_included":True,"distribution":"Windows-first Tahoe installation toolkit",
              "private_efi_included":False,"installer_image_included":False,
              "intel_rcs_payload_included":True,"rcs_trial_enabled_by_default":False,
              "surface_input_sleepwake_profile_included":True,
              "input_kexts_release":"SL4-TGL-Input-SleepWake-v2-beta",
              "input_kexts_sha256":INPUT_SHA,
              "temporary_gpio_diagnostics_included":False,
              "edp_trace_boot_arg_enabled":False,
              "lid_wake_gpe_physically_verified":False,
              "sam_keyboard_trackpad_wake_physically_verified":False,
              "heap_depth_and_compute_hint_integrated":True,"hdrp_swsb_patch_included":True,"speaker_dolby_profile_included":True,
              "first_use_macos_audio_capture_consent_required":True,
              "automatic_windows_usb_preparation":True,
              "auto_macos_hardware_mode":True,
              "auto_postboot_verification":True,
              "apple_recovery_ui_install_requires_user":True,
              "mode":"downloads official Apple Recovery and builds private EFI on Windows",
              "sha256":{path:sha(content) for path,content in sorted(files.items())}}
    files["MANIFEST.json"]=(json.dumps(manifest,sort_keys=True,indent=2)+"\n").encode()
    out.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(out,"x",compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for name,raw in sorted(files.items()):
            info=zipfile.ZipInfo(OUTDIR+"/"+name,(1980,1,1,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED
            info.external_attr=(0o100644<<16)
            z.writestr(info,raw)
    verify(out)
    return {"archive":str(out),"files":len(files),"bytes":out.stat().st_size,
            "sha256":sha(out.read_bytes())}

def verify(path):
    with zipfile.ZipFile(path) as z:
        if z.testzip() is not None:raise RuntimeError("Corrupt ZIP")
        top=OUTDIR+"/"
        manifest=json.loads(z.read(top+"MANIFEST.json"))
        if manifest.get("private_efi_included") is not False:
            raise RuntimeError("Private EFI flag invalid")
        expected=set(manifest["sha256"])
        if {p[len(top):] for p in z.namelist()} != expected | {"MANIFEST.json"}:
            raise RuntimeError("ZIP member mismatch")
        for name,want in manifest["sha256"].items():
            if name.startswith("/") or ".." in Path(name).parts:
                raise RuntimeError("Unsafe archive path "+name)
            if sha(z.read(top+name))!=want:raise RuntimeError("Checksum mismatch: "+name)
        return len(expected)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--out",type=Path,required=True)
    p.add_argument("--verify-only",action="store_true")
    args=p.parse_args()
    print(json.dumps({"verified_files":verify(args.out)} if args.verify_only
                     else build(args.out),indent=2))

if __name__=="__main__":main()
