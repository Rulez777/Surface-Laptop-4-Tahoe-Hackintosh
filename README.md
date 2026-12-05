<p align="center"><img src="assets/hero.svg" alt="Surface Laptop 4 with macOS Tahoe" width="100%"></p>

# Surface Laptop 4 — macOS Tahoe

**Install macOS Tahoe using Windows.** Quick Start prepares your personal OpenCore EFI, Apple macOS Recovery, compatible Surface drivers and a bootable USB. After installation, finish the macOS hardware setup and keep Windows in dual boot.

## Quick Start

**Start on Windows. You do not need macOS installed.**

1. [**Download Quick Start for Windows**](https://github.com/Rulez777/Surface-Laptop-4-Tahoe-Hackintosh/releases) and click **Extract All**.
2. Open the extracted folder and double-click **`QuickStart.cmd`**.
3. The automatic assistant builds OpenCore, downloads Apple Recovery and all verified drivers, then detects the eligible **USB drive**; erasing it still requires confirmation.
4. On the Surface, disable **Secure Boot** in UEFI (keep your Windows BitLocker recovery key), plug in the USB, hold **Volume Down**, press **Power**. At the **OpenCore boot menu**, use the arrow keys and **Enter** to select **macOS Base System (External)** (sometimes shown as **Recovery**). This is Apple's Recovery installer, **not** Windows Boot Manager or your existing macOS volume. New USBs show Recovery immediately, with 15 seconds to choose; on an older USB press **Space** to reveal hidden auxiliary entries.
5. Install Tahoe into **free space for macOS** (leave Windows partitions untouched). After installation, open **`QuickStart-Mac.command`** from the USB's `SL4DATA` partition to finish graphics and drivers.

**[Detailed Quick Start — click-by-click Windows → Tahoe installation](docs/QUICKSTART.md)**

Want to keep the existing USB-free dual boot after installation? Follow [internal OpenCore setup](docs/INTERNAL-BOOT.md).

### Tahoe is already installed

If Tahoe is already installed, open **QuickStart-Advanced.cmd** and select **2 — Tahoe already installed** to prepare a repair package. In macOS, use [Hardware and driver setup](docs/DRIVERS.md) or [the ready-made S0ix/DMC driver installer](docs/QUICKSTART-S0IX.md).

### Different version or hardware

Open **QuickStart-Advanced.cmd** and select **3 — Advanced / Experiments** to choose a different Apple Recovery version or board identity. Hardware profiles are selected from detected devices where available; unknown configurations are not silently treated as the SL4 i7 profile. Keep a separate recovery copy when experimenting.

## December 5 media power gating (experimental beta)

Development A/B reproduced 43–44 → 46–47 FPS and lower package power (18.90 → 17.42 W). The isolated official 0.8.7/0.4.6 add-on is opt-in (menu **18**, rollback **19**) and not yet boot-tested. See [measurements, source and limitations](docs/MEDIA-PG.md). Default installation unchanged.

## December 1 milestone: measured 48 → 60 Hz internal display fix (beta)

The F03.A1 development driver restored the physical pipe-counter cadence from 47.99 to 59.98 Hz. This is a display timing correction, not a fix for the intermittent 22/42 game FPS. ALL-IN-ONE includes an isolated optional rebuild for the official 0.8.7/0.4.6 pair (menu **16**; rollback **17**). See [measurement, installation and limitations](docs/EDP-60HZ-FIX.md) and [upstream report #274](https://github.com/b00t0x/WhateverXe/issues/274). The isolated distribution build still needs hardware validation.

## December 1 graphics update (beta)

After a successful internal Metal boot on the validated i7-1185G7 / 9A49 rev 1 / Tahoe 26.7.1 profile, run `QuickStart-Mac.command --menu` and choose **14** to install the official WhateverXe 0.8.7 and Graphics 0.4.6 together. The Windows wizard stages both pinned upstream packages. See [validation and rollback](docs/WHATEVERXE-087.md). The first-install fallback remains unchanged. Do not mix the legacy power profiles with 0.4.6.

## WhateverXe 0.8.6 + Heap Depth / power profiles (beta)

The All-in-One includes an optional, separately selectable 0.8.6 graphics update for the tested i7-1185G7 / 9A49 rev 1 / Tahoe 26.7.1 platform. After a successful accelerated internal boot, run `QuickStart-Mac.command --menu` and select firmware power, PL15 or PL30. Both power trials request CPU/GPU balance 4/28. See [installation, limits, verification and rollback](docs/WHATEVERXE-086-POWER.md). Power changes are opt-in and require a reboot; the original first-install profile is unchanged.

## Hardware

| Device or feature | Surface Laptop 4 Intel |
| --- | --- |
| Tahoe on internal SSD | **Working** |
| Windows + macOS dual boot | **Working** |
| Intel Iris Xe / Metal 2 | **Working** |
| Built-in HiDPI display and brightness | **Working** (low-brightness blackout observed on a development build; see note below) |
| Keyboard / trackpad / multitouch | **Working** |
| Intel AX201 Wi-Fi / AWDL | **Working** (ForbiddenItlwm; AWDL traffic observed) |
| Bluetooth discovery | **Working** (BLE L2CAP / iPhone Mirroring not working) |
| Speakers / microphone | **Working** |
| Battery status | **Working** |
| CPU temperature / thermal monitoring | **Working** |
| Surface Dock | **Working** |
| Display sleep / wake | **Working** |
| System S0ix sleep / wake | **Experimental** — full system sleep and reliable wake remain unvalidated; see [sleep validation](docs/SLEEP.md) |

**Development-build display note (2026-11-27):** A low-brightness blackout was observed during local driver testing. Raising brightness alone did not restore the panel; a display-only sleep/wake cycle did. If affected, run `pmset displaysleepnow; sleep 3; caffeinate -u -t 3` from Terminal or an existing remote session. This is a temporary workaround, not a verified driver fix. The experimental CCTL v4 diagnostic build is not a validated performance upgrade and is not included by this documentation change.

**Primary ready-made profile:** Surface Laptop 4 Intel 13.5-inch, Core i7-1185G7, Iris Xe 8086:9A49, macOS Tahoe 26.7.1, OpenCore 1.0.8. Windows Quick Start can prepare installation files on **any Windows computer**; hardware-specific EFI support on a different target must be selected explicitly.

## What Quick Start prepares

- **Personal OpenCore EFI:** fresh SMBIOS identity, Surface ACPI, bootloader, USB map and working keyboard/trackpad drivers.
- **Apple Tahoe Recovery:** downloaded directly from Apple through OpenCore's macrecovery.
- **Installation USB:** separate FAT32 boot and exFAT driver/data partitions with file-integrity checks.
- **Driver setup:** WhateverXe Graphics, custom Surface sleep/graphics package, audio, brightness and trackpad setup scripts.
- **Windows preservation:** no automatic modifications to the internal Windows disk, EFI, bootloader, BCD or partitions during USB preparation.

For an internal-SSD installation, create free space in Windows Disk Management and select **only that space** in macOS Recovery. A USB Ethernet adapter/dock may be necessary for Apple Recovery to download macOS.

## Project

[Quick Start](docs/QUICKSTART.md) · [Windows installer](scripts/QuickStart-Windows.ps1) · [macOS driver setup](scripts/QuickStart-Mac.command) · [Hardware drivers](docs/DRIVERS.md) · [Dual boot](docs/INTERNAL-BOOT.md) · [Existing Tahoe support](docs/QUICKSTART-S0IX.md) · [Advanced setup](docs/UNIVERSAL-SETUP.md)

Only original upstream recovery/installers and open-source drivers are downloaded. Your private serial/MLB/UUID and Windows data stay on your own computer. Not affiliated with Apple or Microsoft.
