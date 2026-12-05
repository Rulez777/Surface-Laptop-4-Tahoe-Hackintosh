# SL4 media coarse power gating (experimental beta)

Hardware-tested development F13.B A/B, i7-1185G7 / 8086:9A49 rev 1 / Tahoe 26.7.1 (25G241), host scheduler, no XeGuC. OFF vs ON used the same binary and differed by a boot flag. After level reload Spectator 3 showed user-reported 43–44 vs 46–47 FPS (about +7%); package power 18.90 vs 17.42 W (three 1-second powermetrics intervals, about -8%). First qualified GT lease: A210 0x4 -> 0x19e and A0C4 0 -> 0x19. Render-path GEN12_RPSTAT1 readings at RP0 1350 MHz: 3/12 vs 12/12 warm; native GT-path readings all 1100 MHz. Not a proof of continuous 1350 MHz, a hard frequency cap, or independently isolated hysteresis/mask effects. Cold FPS 29 vs 30; the reload-dependent FPS transition persists.

[Upstream report #292](https://github.com/b00t0x/WhateverXe/issues/292#issuecomment-7437629073) · [Measured development diff](../research/wex-sl4-media-pg-F13B-development.patch) · [Isolated distribution source patch](../research/wex-sl4-media-pg.patch).

## Installation

Option 18 in QuickStart-Mac.command --menu (or --media-pg-check, then --media-pg). First boot the exact official 0.8.7 / 0.4.6 pair with working Metal (option 14). Roll back eDP60 or other local SL4 graphics experiments first. Keep a working recovery USB. Type INSTALL-MEDIAPG to confirm; reboot manually. Option 19 / --media-pg-rollback restores the exact previous configuration, before option 15. Recovery: restore EFI/OC/config-before-SL4-MediaPG.plist from your own ESP. Inspect SL4MediaPGReady and SL4MediaPGFirst via ioreg -l -w0; 16 little-endian uint64 values, schema 1, index 6 initial PG, 8 readback PG, 9 initial hysteresis, 10 readback hysteresis, 15 flags (bit2 verifies readback).

## Scope

This isolated distribution build is compiled from upstream 9092eb48 plus only the opt-in media-PG patch. UUID 3F4DB2C2-5C80-38A3-AA75-1680BA66A8AE. It is NOT the hardware-tested F13.B research binary; the isolated build and installer have not been boot-tested. No render PG, RPS ratio, voltage, PL, compiler or scheduler policy change. Exact PCI revision and Tahoe/host route guard, native GT lease, stable fuse and readback. One attempt per boot; reset/resume and other platforms unqualified. Does not combine with the eDP60 add-on. Default install is unchanged. No Apple binary or private EFI included.
