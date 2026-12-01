# WhateverXe 0.8.6 + Heap Depth / power profiles — optional beta

This update is included in the Windows-first All-in-One and its macOS repair payload. It is **not** the initial Recovery boot driver. First finish the usual Quick Start and verify Metal acceleration, then finish internal dual boot and keep the working USB recovery EFI.

## Profiles

From `SL4DATA` on macOS, run `QuickStart-Mac.command --menu`:

| Menu | Profile | Package PL1 | Package PL2 | CPU:GPU balance |
|---|---|---:|---:|---|
| 10 | Stock | Firmware | Firmware | Firmware |
| 11 | PL15 beta | 15 W | 15 W | 4:28 |
| 12 | PL30 beta | 30 W | 30 W | 4:28 |
| 13 | Rollback | Original EFI profile | Original EFI profile | Original EFI profile |

CLI equivalents: `--wex086-stock`, `--wex086-pl15`, `--wex086-pl30`, `--wex086-rollback`; `--wex086-check pl15` is a read-only preflight. Reboot after each profile selection. No runtime slider or live power switching is provided. The weights 4 and 28 are policy hints, **not watts** and not guaranteed shares of package power. PL1/PL2 are package limits, not GPU-only limits. Actual power and clocks depend on thermal, firmware and workload limits.

The package uses pinned upstream WhateverXe 0.8.6 (`30f6604585988a80a6cc5e469f17c8b4da1a27d2`) plus the local Heap Depth Fix and optional guarded package/CPU-GPU balance policy. No AUX None FastPath, experimental CSB catch-up, completion cache or Same-Tail Restore changes are included. Source patch, upstream identifier, license and component checksums are inside the archive.

## Safety and verification

Only the exact SL4 Intel i7-1185G7, Iris Xe 8086:9A49 revision 1, Tahoe 26.7.1 build 25G241 with the expected graphics donor and existing working Metal configuration is accepted. AC is required when staging PL15/PL30. These profiles preserve the matched factory enable/clamp/time-window fields, do not raise either factory ceiling, and decline unrecognized register state. Firmware thermal protection is not disabled. PL30 can increase heat and fan noise relative to PL15; monitor temperature and stop if unstable. No `pmset` changes are made. Both power modes are beta; the new combined binary has passed compilation and static checks, not physical boot/thermal validation. No FPS improvement is promised.

After reboot check `kmutil showloaded | grep WhateverXe` for 0.8.6 (UUID 72B0DB6F-F0A6-3C48-AF72-DE2A2FE9E362), `system_profiler SPDisplaysDataType` for Metal, and `ioreg -lw0 -d1 | grep -E 'SL4HeapDepthTrialReady|SL4RAPL(15|30)Trial|SL4BalanceTrial'`. The RAPL property is a packed array of little-endian 64-bit values: second word 4 means package readback matched. Balance second word 2 means both weights read back as requested; other values are not confirmation. Missing/failed readback means do not assume the profile was applied. A boot-time readback does not establish persistent power behavior after sleep or later firmware updates. The original factory readback is a prerequisite; if a profile is declined after a warm reboot, shut down fully and restart using the desired profile. Do not force unsupported settings.

The installer keeps the original driver in EFI, stages a separate kext, validates the configuration with OpenCore `ocvalidate`, and stores `EFI/OC/config-SL4-WEX086-original.plist` plus profile state. It refuses to overwrite an unrecognized driver or changed configuration. Rollback restores the prior selection; reboot to load it. If the new profile cannot boot, use the known-working recovery USB to restore the saved original config (do not delete or replace Windows EFI files). The fallback driver is not removed. Keep independent backup copies before using beta software.
