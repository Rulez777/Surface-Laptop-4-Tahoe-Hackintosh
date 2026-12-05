# v0.6.0 media power gating beta

Adds optional MediaPG candidate (menu 18 / rollback 19), no default changes. Development A/B: 43–44 → 46–47 FPS; 18.90 → 17.42 W package power. Isolated distribution binary compiled, not boot-tested. See [scope and limitations](MEDIA-PG.md).

## v0.5.9 — eDP 60 Hz milestone (December 1, 2026)

F03.A1 corrected the confirmed mismatch between the running 432 MHz DPLL and M/N calculated for 540 MHz; live hardware frame count improved from 47.98655 to 59.983603 Hz (+25%). This is not a fix for 22/42 game FPS. The ALL-IN-ONE stages an isolated 0.8.7 functional patch rebuild and explicit option 16 (option 17 rollback), requiring the existing official 0.8.7/0.4.6 Metal installation. No diagnostic experiments or new power changes are included. Original first install unchanged. Isolated binary and installer boot validation, sleep/wake and broader modes remain pending. See docs/EDP-60HZ-FIX.md and upstream issue #274.

## v0.5.8 — official WhateverXe 0.8.7 / Graphics 0.4.6 (December 1, 2026)

Windows preparation stages both SHA-256-pinned official upstream packages. After successful internal Metal boot, select option 14 in the macOS advanced menu to install the pair together, with verified local backups and option 15 rollback. The original first-install path remains unchanged; no new experimental driver patches or power policies are enabled.

Reference Surface test: official 0.8.7 loaded, Graphics 0.4.6 receipts, Metal 2 and 1536 MB VRAM. Rainy Window HDRP ran 36 seconds without new Unity/Metal/shader errors in the observed log. User reports the Depth bug fixed; intermittent 22–42 FPS remains. Visual correctness, long-duration testing and fresh installation are not qualified. The new installer integration requires physical validation. See docs/WHATEVERXE-087.md.

## v0.5.6 HDRP beta

Local Tiger Lake IGC SWSB bounds fix and matching adapter SHA-256 pins integrated into new installation and repair. Reference HDRP startup passed without new compiler errors. Visual correctness and fresh installation are not yet verified. No new GPU diagnostics or power changes. See docs/HDRP-SWSB-FIX.md.

## v0.5.5 USB beta

Native Tahoe USB map for Intel A0ED; USBToolBox/UTBMap restricted to Darwin 22–24. HS10 and SS01 marked internal. Reference test: iPhone via dock and Samsung direct, 14 minutes without spontaneous disconnects or transaction errors. Longer validation pending. AC power settings unchanged.

# v0.5.4 reference beta — November 25, 2026

Includes the v0.5.3 wireless baseline plus the exact boot-tested WhateverXe 0.8.5 reference package and opt-in AC GPU-priority profile. Use option 8 after accelerated internal boot, option 9 to roll back. See docs/REFERENCE-20261125.md. Fresh-install and long-duration gaming validation remain open.

# v0.5.3 wireless beta — November 25, 2026

- New-install All-in-One stages and enables the reference Surface AX201 wireless profile: ForbiddenItlwm 0.7.0-alpha.3 (Tahoe), BTLEAdvFixup 0.9.7 (Tahoe), IntelBluetoothFirmware 2.5.3 and BlueToolFixup 2.7.2. Downloads are pinned by SHA-256.
- Retains AirportItlwm and IntelBTPatcher disabled, adds `-btleadv -btleadvnodupfilter` after Recovery.
- Verified on the reference machine: loaded drivers, Wi-Fi, active AWDL and packet traffic, Bluetooth discovery. BLE L2CAP, iPhone Mirroring, and complete AirDrop/Handoff functionality are not verified working. No claim of T2 emulation.
- Existing-install repair does not migrate wireless. Independent fresh installation remains untested. Graphics, USB and sleep/power settings are unchanged by this wireless update.

# 2026-11-25 — Surface input and sleep/wake profile

- Added the pinned SL4-TGL-Input-SleepWake-v2-beta.zip to Windows-first staging and new-install EFI generation.
- Added a guarded macOS repair installer with full EFI/OC backup, Windows-visible config rollback, OpenCore 1.0.8 validation, and exact package hashes.
- Production input profile: VoodooGPIO 1.2.5, BigSurface 1.2.1, existing VoodooSerial/VoodooInput/HID stack, and SSDT-SL4-LIDWAKE.aml.
- Removed temporary GPIO probe telemetry and the optional eDP trace argument from default installation. Existing graphics boot arguments and power policy are otherwise preserved.
- Automated package and installer tests pass. VoodooGPIO 1.2.5 and SAM keyboard/trackpad wake still require physical regression; the package is beta and must not be represented as universally validated.

# v0.5.2 sleep/wake beta — November 25, 2026

Includes exact physical Surface-tested v0.1.7 graphics payload, the heap-depth resolve and automatic local Unity compute-hint adapter fix. RCS single-port/native-queue trial boot flags are disabled by default and remain opt-in. See GRAPHICS-PERFORMANCE-V017.md. No power-limit or sleep-policy changes. Fresh installation and prolonged stability still require hardware validation. Previous beta remains available.

# Surface Laptop 4 — Windows Quick Start v0.5.0 beta

Install macOS Tahoe from Windows with a guided **Quick Start**.

## How to use

1. Download and extract `SL4-Tahoe-Windows-QuickStart-v0.5.0-beta.zip`.
2. Double-click `QuickStart.cmd`.
3. Default Autopilot prepares OpenCore, Recovery, drivers and a suitable USB; it always requires exact disk-erase confirmation.
4. Boot the Surface from USB. In OpenCore select **macOS Base System (External)** (or **Recovery**) with arrow keys + Enter; do not select Windows or an existing macOS entry. New installer USBs show Recovery without pressing Space. Then install Tahoe into free space and run `QuickStart-Mac.command` to enable the full Surface hardware profile.
5. After accelerated macOS boots, the login agent validates the hardware. Run the same `QuickStart.cmd` in Windows with USB connected to automatically enter the validated internal EFI staging step (with user authorization).

Already running Tahoe? Open **QuickStart-Advanced.cmd** and choose **2** for repairs, **3** for advanced recovery options.

**Primary profile:** Surface Laptop 4 13.5-inch Intel Core i7-1185G7, Iris Xe 8086:9A49. Supported versions and components are selected by the setup; other hardware profiles require advanced customization.

[**Quick Start guide**](https://github.com/Rulez777/Surface-Laptop-4-Tahoe-Hackintosh/blob/main/docs/QUICKSTART.md) · [**Project README**](https://github.com/Rulez777/Surface-Laptop-4-Tahoe-Hackintosh)

## v0.5.0 beta — automatic Windows-first installer orchestration

- `QuickStart.cmd` runs **Auto** by default; no Windows menu step. It prepares Recovery, personal EFI and pinned graphics/RCS payload + input/sleep-wake + eDP/DMC/S0ix + Dolby as a single dependency-checked workflow. The RCS single-port/native-queue trial flags remain disabled by default. It automatically selects a uniquely eligible USB disk, but requires explicit `ERASE USB N` plus administrator confirmation before any erase.
- The macOS helper now **autodetects first install / already-running accelerated Tahoe**, keeps advanced manual modes behind `--menu`, installs APOMac and Clear Speech without separate driver selections.
- A user-owned `com.sl4.autoverify` LaunchAgent checks actual accelerated Metal, DMC, eDP/Softsleep, heap-depth, S0ix, CoreMedia and the static Dolby speaker correction after the next reboot. RCS trial hooks are optional. It writes a ready marker to the USB **only when the real first boot passes**. Never runs as root or changes power settings.
- Starting the same Windows CMD again with the verified USB detects the stage, independently verifies EFI configuration and exact RCS binary SHA-256, and directs the existing internal OpenCore/BCD backup workflow. Privileged EFI work and new boot-entry selection still require explicit approval.
- Still mandatory: choose Surface UEFI USB boot; use Apple's Recovery GUI to safely choose the macOS target partition and set up a user; approve macOS administrator prompts and protected APOMac System Audio Recording. **This does not perform silent/unattended macOS installation or bypass Apple TCC.**
- Adds automated workflow tests and a new `docs/AUTOPILOT.md` guide. The accelerated driver and Dolby binary hashes remain unchanged, as does the default non-mutating macOS `pmset` behavior. Real fresh USB/Recovery-to-Tahoe installation not yet certified.

## v0.4.2 beta — preserve working sleep and screen wake (critical correction)

- **Removes the incorrect v0.4.1 `pmset -a sleep 0 displaysleep 0` call entirely.** Neither clean install nor existing-install repair overwrites the user's macOS power settings. The installer now displays the existing `pmset -g custom` values read-only.
- Keeps the same SHA-pinned WhateverXe RCS + DMC + eDP Keep/Softsleep binary, the S0ixStandby 0.5.8 driver and Deep Idle SSDT, with original flags for panel wake and manual system sleep. Does not overwrite an existing working EFI.
- Retains the previously verified macOS Tahoe YouTube H.264/HEVC CoreMedia compatibility check and original WhateverXe Graphics 0.4.4 postinstall, plus Dolby Clear Speech -3.0 dB profile and APOMac login support.
- Adds a regression test that **rejects any command that resets `pmset` sleep/displaysleep in core install scripts**. Improves clear documentation of the two short system sleep/wake cycles and observed lid/power-button wake. A user's working manual sleep may coexist with `pmset sleep=0`, which only disables automatic idle sleep; neither value is used as a benchmark of driver success.
- All-in-one clean install on independent devices still requires physical verification. A Windows CMD starts and prepares the full process but Apple Recovery installation, macOS driver transition and first-use TCC audio permission necessarily require user actions.

**Do not use the earlier v0.4.1 beta package for a new setup.** Its unintended power-policy write has been corrected in this release.

## v0.4.1 beta — superseded: mistaken automatic-sleep override

- Confirms the official WhateverXe Graphics 0.4.4 postinstall sets `/Library/Preferences/FeatureFlags/Domain/CoreMedia.plist` to `AllowOnePassMetalScaling.Enabled=false` for Tahoe. The first-boot setup now **asserts this value** immediately after package installation; it refuses to stage the new RCS driver if the H.264/HEVC compatibility prerequisite is missing.
- Preserves the working machine's conservative **automatic sleep disabled** policy (`pmset -a sleep 0 displaysleep 0`) during the initial macOS hardware setup. The previous `pmset -g custom` output is saved in Downloads before modification. Manual display-off and supervised sleep/wake remain available; full unattended sleep reliability is not established.
- Keeps the exact original composite RCS + DMC + eDP kext, S0ixStandby + Deep Idle SSDT, and Dolby Clear Speech. No new graphics binaries, no modified CoreMedia drivers.
- Updates first-install and download instructions and adds offline regression tests for both compatibility protections. Tested on one reference Surface; full v0.4.1 USB clean install not yet independently validated.

## v0.4.0 beta — integrated RCS graphics and Dolby Clear Speech

- The **Windows-first ZIP itself includes** the verified Intel Iris Xe `SL4-RCS-Stability-0.1.0-beta.zip` and the Surface ALC274 Dolby speaker FIR/presets. No external manual patch download or audio conversion.
- Windows wizard obtains the official APOMac 0.1.0 DMG pinned to SHA-256 and stages it alongside the official Graphics donor, original DMC/S0ix release and RCS-verified binary.
- **QuickStart-Mac option 1** stages the RCS single-port WhateverXe (rather than the old DMC-only kext) into the first Metal-accelerated USB EFI with validated donor and hardware ID; applies the `-wex-sl4-rcs-singleport` flag and stores full OC backups.
- The **same option 1** installs APOMac, binds the exact Windows Dolby derived Clear Speech profile to the built-in Surface output, leaves its reported preferred −3 dB preamp unchanged and registers a login item.
- **QuickStart-Mac option 2** repairs an already installed system: preserves any existing RCS trial if already active, otherwise leaves trial flags disabled, then repairs input/sleep-wake and installs the sound profile. All assets are SHA-256-checked; wrong hardware/OS fails closed.
- The user must manually approve the first **System Audio Recording** macOS privacy prompt. No automated TCC circumvention.
- Windows and macOS recovery environments are still independent; private SMBIOS, Windows EFI, Steam and boot order are never shipped as public assets.
- Tested individual Intel RCS fix and audio profile on one reference Surface; a fresh complete v0.4.0 installation has not yet been verified, so release remains **beta**. Full guide: [AUDIO-ALL-IN-ONE.md](AUDIO-ALL-IN-ONE.md).

## v0.3.3 beta — stable RCS driver available from Windows

- Pins the verified `SL4-RCS-Stability-0.1.0-beta.zip` public release by archive SHA-256 and by the SHA-256 of its Intel WhateverXe executable. The Windows preparer validates its signed-off manifest **before copying** it to the SL4DATA partition.
- Both the fresh Windows-to-Tahoe USB and the **Tahoe already installed** repair path stage this optional postinstall package. Users do not need macOS already installed to download and prepare the drivers on Windows.
- Adds **option 4** to the *macOS* `QuickStart-Mac.command` to install the RCS fix only after exact Surface CPU, GPU, Tahoe donor, existing Metal/DMC profile and internal EFI pass preflight. Installer creates full private OC backup and preserves Windows Boot Manager and original WhateverXe.
- Patches the RCS Execlist single-port/preemption issue found in two Spectator 3 GPU Reset reports. Owner observed no new reset after gameplay and a reported warm-up from 14 to approximately 30 FPS. **Causality of the FPS improvement remains unproven**.
- Adds archive, source-patch and fail-closed regression checks; publishes a new independent v0.3.3 release without overwriting v0.3.2.

## v0.3.1 beta fix

- Fixed an incomplete Windows release archive: `scripts/xe_acceleration.py` was missing from the distributable ZIP even though `windows_prepare_tahoe.py` requires it when staging post-install drivers. Previously, option 1 could fail late after Apple Recovery and OpenCore had already downloaded.
- Added a distribution regression test asserting that this helper is present in the ZIP.
- Exercised `QuickStart.cmd` option 4 on an Intel Surface Laptop 4 using a 29.3 GiB USB disk, and verified that OpenCore and Apple Recovery were written to `MACOS-OC` while driver files were copied to `SL4DATA`. This tests USB creation, not the physical Recovery boot; boot validation is pending.

## v0.3.2 beta - confirmed USB Recovery boot and visible installer entry

- On 2026-11-23, the user confirmed a real USB OpenCore boot into Apple macOS Recovery on the Surface Laptop 4 Intel, prepared entirely from Windows Quick Start. The previous v0.3.1 installer had hidden Recovery as an auxiliary picker entry; it was manually revealed for the successful boot. This does **not** certify a clean macOS installation or a newly rebuilt v0.3.2 USB boot.
- New installer EFI explicitly sets `Misc/Boot/HideAuxiliary=false`, `ShowPicker=true`, `Timeout=15`, without changing the quiet picker policy for existing installed-system EFI configurations.
- Added an automated regression test for quiet and verbose installer profiles, and updated the Windows CLI, README and Russian step-by-step guide with the exact entry to boot. Older USBs can expose hidden Recovery by pressing **Space** in OpenCore.

## v0.5.7 WhateverXe 0.8.6 power beta

Adds an optional postinstall WhateverXe 0.8.6 + Heap Depth Fix profile with stock firmware power, PL1/PL2 15/15 W or 30/30 W, and CPU/GPU balance weights 4/28 for the two power modes. Windows USB and repair staging include the pinned archive and guarded macOS installer; original initial-boot path remains unchanged. Includes profile switching on reboot and rollback. New binary and PL30 hardware behavior remain unverified; no performance or thermal guarantee. See `docs/WHATEVERXE-086-POWER.md`.
