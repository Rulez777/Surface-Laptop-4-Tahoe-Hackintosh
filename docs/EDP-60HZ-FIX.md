# Surface Laptop 4: native eDP 48 → 60 Hz correction (beta)

**Measured achievement:** the F03.A1 development build restored the internal display pipe from 47.98655 Hz (720 frames / 15.004204309 s) to 59.983603 Hz (472 frames / 7.868817065 s), while Spectator 3 was running. This corrects the display clock only; the user reports the separate 22/42 FPS issue persists.

Tested hardware: Surface Laptop 4 13.5-inch i7-1185G7, 8086:9A49 rev 1, Tahoe 26.7.1 / 25G241, Graphics 0.4.6, WhateverXe 0.8.7 base [9092eb48](https://github.com/b00t0x/WhateverXe/commit/9092eb48c4865df1136d5f472339ae5c8c735e5c). Upstream report: [WhateverXe #274](https://github.com/b00t0x/WhateverXe/issues/274).

## Cause and proof

| Register | Before | After |
| --- | --- | --- |
| DSSM | 0x40000021 | unchanged |
| DPLL0 CFGCR0/1 | 0x1C2 / 0x84 | unchanged |
| LINK_M/N | 0x40A6D / 0x80000 | 0x50D09 / 0x80000 |
| DATA_M/N | 0x7E60FA4F / 0x800000 | 0x7E7938E4 / 0x800000 |
| HTOTAL / VTOTAL | 2656 / 1712 | unchanged |
| Hardware pipe rate | 47.98655 Hz | 59.983603 Hz |

Live selected locked DPLL0 is 432 MHz symbols, while the native M/N represented a 540 MHz link. The eDP optional-rate table tops out at 432 MHz; the native legacy request is 0x14 (540 MHz). Correcting both M values in the native path before enablePipe matches the existing PLL. The patch changes no PLL, AUX, training, power or scheduling policy. The legacy DPCD rate mismatch is not repaired; a general rate-aware modeset remains an upstream task. The r319 address correction is HDMI-gated on the observed code path. Do not enable it alone for eDP.

## ALL-IN-ONE

After option 14 installs the official 0.8.7/0.4.6 pair and the machine has rebooted into working Metal, choose option **16** from QuickStart-Mac.command --menu. Or run QuickStart-Mac.command --edp60-check, then --edp60. Close graphics applications and keep a working recovery USB. The installer requires the exact official binary and build, validates OpenCore, keeps the old kext, adds one boot argument and uses a separate bundle. Type INSTALL-EDP60 to confirm. Reboot manually. Option **17** or --edp60-rollback restores the original config; do this before rolling back the official paired upgrade (option 15). Recovery: restore EFI/OC/config-before-SL4-eDP60.plist as config.plist from your own ESP, not somebody else's EFI.

Check with ioreg -l -w0 for WEXSL4MN432Ready and WEXSL4MN432Result. The 16-u32 little-endian receipt has state 4 when corrected, 5 when already corrected; 1–3 are skipped guards. Neither a reported nominal 60 Hz nor an applied marker proves actual scanout frequency.

## Release scope

The published driver is a **separate clean rebuild** of the isolated 75-line functional patch on upstream 9092eb48, not the exact measured diagnostic binary. UUID 5F6BBF60-6704-360B-A575-2A167BBCF73D. Build and compile-time arithmetic checks passed; this isolated build and ALL-IN-ONE installer have not yet been boot-tested. No F01/F02, ASFU, TTNF, present-sampling or extra clock-readback instrumentation added. The original boot-tested development UUID was 61905FEB-EFB5-3F9B-B624-AE3BA73E0AEB. Sleep/wake, other modes, external displays, fresh installations, prolonged stress and other machines remain unqualified. The workaround is opt-in and exact-mode guarded; the existing first-install path is unchanged.

Source: [isolated patch](../research/wex-sl4-edp-60hz.patch); ZIP includes upstream license. No Apple binaries, private EFI, serials or other personal artifacts are included in this add-on.
