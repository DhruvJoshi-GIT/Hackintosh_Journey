# Hackintosh Journey — Lenovo IdeaPad Gaming 3 15ARH05 (82EY)

Two attempts at running macOS on an AMD Ryzen gaming laptop, the working boot folder from the second one, and an honest account of why I stopped using it.

**Short version:** macOS Sequoia installs and runs on this laptop. iMessage, FaceTime and the App Store work, and it boots from the internal drive without a USB stick. But the only graphics driver for this chip shows a black screen on this laptop's 120 Hz panel, so macOS runs with no graphics acceleration. It is usable and it is not pleasant, so I went back to Windows. Everything needed to rebuild it is in this repo.

## The laptop

| Part | What it is | Result in macOS |
|---|---|---|
| CPU | AMD Ryzen 7 4800H (Renoir), 8 cores | Works, with AMD kernel patches and a clock-sync kext |
| Integrated GPU | Radeon (Renoir), device `1002:1636` | Picture only without its driver; black screen with it |
| Discrete GPU | NVIDIA GTX 1650 | Never works; macOS has no driver |
| Screen | AUO D1ED, 1920×1080, 120 Hz, wired to the integrated GPU | See "The limitation" |
| HDMI port | Wired to the NVIDIA card | Dead in macOS |
| macOS drive | Intel 660p-class NVMe, 512 GB | Works |
| Windows drive | Samsung PM991 NVMe | Hidden from macOS on purpose |
| Ethernet | Realtek RTL8168 | Works |
| Wi-Fi / Bluetooth | Qualcomm Atheros QCA61x4A | No macOS driver exists |
| Audio | Realtek ALC257 | Works: speakers and the built-in microphone (AppleALC, layout 11) |
| Trackpad | ELAN06FA over I2C | Works well (VoodooI2C in polling mode). Tap to click is off by default; turn it on in System Settings → Trackpad |
| Keyboard | PS/2 | Works |
| Battery | Lenovo L19D3PF4 | Percentage and charging status work (SMCBatteryManager + ECEnabler). Battery life is short, as it is in Windows on this worn battery |
| Firmware | BIOS FCCN21WW | No Above 4G, CSM, Fast Boot or UMA options |

## Attempt 1 — September 2026, macOS Tahoe (failed)

Built with OpCore-Simplify, targeting macOS Tahoe 26.

**What happened:** every boot ended the same way. Verbose text scrolled, the screen flickered, then stayed black.

**What was proven:**

- macOS was running behind the black screen. The router showed a new wired client named `MacBook-Pro`, no panic file was written, and display sleep fired at 15 minutes.
- The backlight was on. A torch at an angle showed a lit panel rendering black.
- Closing and reopening the lid did nothing.

**What was tried and made no difference:**

- NootedRed 0.8.10, then a 0.9.0 build from its main branch.
- Its boot options `-NRedBeta` and `-NRedDPDelay`.

**Why it failed:** the graphics driver took over the display and produced no picture. At the time the suspect was Tahoe, the newest and least-tested macOS for this driver. Attempt 2 showed that was wrong.

**Mistakes in that attempt:** the first three boots kept no logs, and one whole boot was spent on a log capture that could never have worked in Recovery. Booting with the graphics driver off was never tried.

The raw log of that attempt is in [issue #1](../../issues/1).

## Attempt 2 — December 2026, macOS Sequoia (successful)

Built by hand on OpenCore 1.0.8, then corrected against two published configs for the same model.

### The path to a working install

| # | What happened | Cause | Fix |
|---|---|---|---|
| 1 | Stalled right after `pci (build …)` | Generic ACPI tables that assumed a bus named `LPCB`. This firmware calls it `LPC0` | Replaced with tables written for the 82EY (EC, XOSI, USB reset, NoHybGfx, PNLF and others) and added a USB port map |
| 2 | Same stall after adding `npci=0x3000` | Not a PCI configuration problem | Kept the argument; it was not the cause |
| 3–5 | Reset or panic 6 seconds into boot, every time | `TLB invalidation IPI timeout`: one CPU core stopped answering the others because the cores' clocks (TSC) were out of sync | Added **ForgedInvariant**. This was the single most important fix |
| 6 | Booted for 67 seconds, then a black screen for 10 minutes | The graphics driver again, now on Sequoia. Same symptom as Tahoe | None found |
| 7 | **Recovery window appeared** | Switched the graphics driver off | Installed macOS this way |
| 8 | Installer stuck on "Loading installation information" | It started before the Ethernet link had an address | Checked the network with `ping`, then retried |

Two wrong guesses along the way, for the record: the graphics driver was blamed for the 6-second crash (switching it off changed nothing), and so was `GenericUSBXHCI` (same).

### What worked

- macOS Sequoia installed on the internal drive and booted **without the USB stick**.
- **iMessage, FaceTime and the App Store**, with a generated serial that Apple's coverage page reports as invalid.
- Ethernet, keyboard and USB ports.
- The trackpad, speakers, built-in microphone and battery status.
- Windows untouched on the other drive, still the default boot.

### What did not work

- **Graphics acceleration.** 7 MB of graphics memory, no wallpaper, jittery scrolling and animation.
- **External monitor.** The HDMI port belongs to the NVIDIA card.
- **Wi-Fi, Bluetooth, AirDrop, Handoff, iPhone Mirroring.** No driver for the wireless card.
- **Protected video** in Safari (Netflix, Apple TV).
- **Brightness keys**, which depend on the graphics driver.

## The limitation

macOS needs a graphics driver for smooth drawing, and for this chip there is exactly one: NootedRed. On this laptop it gives a black screen:

- on macOS Tahoe and on macOS Sequoia,
- with driver versions 0.8.10 and 0.9.0,
- with and without its `-NRedBeta` and `-NRedDPDelay` options.

With the driver switched off, the same panel shows macOS fine. So the panel, the cable and the rest of the configuration are all good; the failure is in how the driver brings up this particular screen.

Two published configs for the same laptop model report the integrated GPU as fully working with NootedRed. The visible difference on my unit is the **120 Hz AUO D1ED panel**. I did not confirm that the refresh rate is the cause; nobody has looked at this from inside the driver. It is the leading suspect, not a finding.

## Why I stopped

I have used a real Mac. It feels like one solid unit. This felt like a makeshift laptop: everything technically worked, and nothing moved smoothly. Without graphics acceleration the main reason to use macOS, the fluid feel, is missing.

**What would change the verdict:** NootedRed producing a picture on this laptop's 120 Hz panel. That is the one requirement. Everything else is solved.

If you have this laptop and want to help, report the black screen to the NootedRed project with your panel model. The evidence above (macOS alive behind the black screen, backlight on, works with the driver off) is the useful part. Write it yourself: that project does not accept AI-written reports.

## What is in this repo

| Path | What it is |
|---|---|
| `EFI/` | The final working OpenCore boot folder, exactly as it ran, with placeholder serial numbers |
| `docs/RESTORE.md` | Step by step: rebuild the USB stick and reinstall |
| `tools/format_usb.ps1` | Wipes and formats the stick (refuses anything that is not a small Kingston USB disk) |
| `tools/prepare_usb.py` | Copies `EFI` to the stick, fetches the HFS+ driver, writes your serial numbers, lists what is missing |
| `THIRD-PARTY.md` | Where every bundled driver came from, and its version |

### Deliberately not in this repo

| Missing | Why | Where to get it |
|---|---|---|
| `ForgedInvariant.kext` (required) and `NootedRed.kext` (optional, off) | Their licence forbids use with AI tools, and an AI assistant helped assemble this repo | ChefKissInc on GitHub; see `docs/RESTORE.md` |
| `HfsPlus.efi` | Apple's binary | `prepare_usb.py` downloads it |
| macOS recovery image | 850 MB, Apple's | `macrecovery.py`; see `docs/RESTORE.md` |
| Serial number, board serial, UUID, MAC address | Private, and tied to an Apple Account | Kept offline |

## Final configuration at a glance

- **OpenCore** 1.0.8, SMBIOS `MacBookPro16,3`.
- **Boot arguments:** `-v keepsyms=1 debug=0x100 alcid=11 npci=0x3000 -vi2c-force-polling`
- **Kernel:** AMD Vanilla patches with the core count set to 8, `ProvideCurrentCpuInfo`, dummy power management.
- **Enabled kexts:** Lilu, VirtualSMC, SMCBatteryManager, ECEnabler, AppleALC, RestrictEvents, NVMeFix, AppleMCEReporterDisabler, RealtekRTL8111, VoodooPS2 (keyboard), VoodooI2C + VoodooI2CHID, BrightnessKeys, USBMap, ForgedInvariant.
- **Present but off:** NootedRed, GenericUSBXHCI, AMDRyzenCPUPowerManagement, SMCAMDProcessor, USBToolBox.
- **ACPI:** SSDT-ALS0, EC, NoHybGfx, PLUG-ALT, PNLF, USB-Reset, USBX, XOSI, with the `EC0 _STA to XSTA` and `_OSI to XOSI` renames.
- **Device properties:** the Samsung PM991 is given a fake class code so macOS ignores it; Ethernet is marked built-in.

## Credits

The laptop-specific ACPI tables, their two patches and the USB map come from [dragonx943/15ARH05-82EY-EFI](https://github.com/dragonx943/15ARH05-82EY-EFI). [aman71711's config](https://github.com/aman71711/Lenovo-IdeaPad-Gaming-3-15ARH05-Hackintosh-EFI-) for the same model was the second reference. Both were generated with OpCore-Simplify. Kernel patches are from AMD-OSX/AMD_Vanilla. The Dortania OpenCore guide explains most of what the settings mean.

This repo is a personal record, not a supported build. It worked on one laptop in December 2026.
