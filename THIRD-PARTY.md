# Third-party components

Everything in `EFI/` is someone else's work, bundled unmodified. Each project's own licence applies; see its repository. Nothing here is covered by a licence from this repo.

## Boot loader

| File | Version | Source |
|---|---|---|
| `EFI/BOOT/BOOTx64.efi`, `EFI/OC/OpenCore.efi`, `OpenRuntime.efi`, `ResetNvramEntry.efi` | 1.0.8 RELEASE | github.com/acidanthera/OpenCorePkg |

## Kexts

| Kext | Version | In config | Source |
|---|---|---|---|
| `AMDRyzenCPUPowerManagement.kext` | 0.7.2 | off | github.com/trulyspinach/SMCAMDProcessor |
| `AppleALC.kext` | 1.9.8 | on | github.com/acidanthera/AppleALC |
| `AppleMCEReporterDisabler.kext` | 1.2 | on | acidanthera/bugtracker (issue attachment) |
| `BrightnessKeys.kext` | 1.0.3 | on | github.com/acidanthera/BrightnessKeys |
| `ECEnabler.kext` | 1.0.6 | on | github.com/1Revenger1/ECEnabler |
| `GenericUSBXHCI.kext` | 1.3.0b2 | off | github.com/RattletraPM/GUX-RyzenXHCIFix |
| `Lilu.kext` | 1.7.2 | on | github.com/acidanthera/Lilu |
| `NVMeFix.kext` | 1.1.3 | on | github.com/acidanthera/NVMeFix |
| `RealtekRTL8111.kext` | 3.0.0 | on | github.com/Mieze/RTL8111_driver_for_OS_X |
| `RestrictEvents.kext` | 1.1.6 | on | github.com/acidanthera/RestrictEvents |
| `SMCAMDProcessor.kext` | 1.0.1 | off | github.com/trulyspinach/SMCAMDProcessor |
| `SMCBatteryManager.kext` | 1.3.8 | on | github.com/acidanthera/VirtualSMC |
| `USBMap.kext` | 1.1 | on | dragonx943/15ARH05-82EY-EFI (port map, no code) |
| `USBToolBox.kext` | 1.2.0 | off | github.com/USBToolBox/kext |
| `UTBDefault.kext` | 1.0 | off | github.com/USBToolBox/kext |
| `VirtualSMC.kext` | 1.3.8 | on | github.com/acidanthera/VirtualSMC |
| `VoodooI2C.kext` | 2.9.1 | on | github.com/VoodooI2C/VoodooI2C |
| `VoodooI2CHID.kext` | 1.0 | on | github.com/VoodooI2C/VoodooI2C |
| `VoodooPS2Controller.kext` | 2.3.7 | on | github.com/acidanthera/VoodooPS2 |

## ACPI tables

All nine `SSDT-*.aml` files come from github.com/dragonx943/15ARH05-82EY-EFI, which generated them with OpCore-Simplify (built on corpnewt's SSDTTime and Dortania's templates).

## Kernel patches

The `Kernel > Patch` section of `config.plist` is github.com/AMD-OSX/AMD_Vanilla, with the core count set to 8.

## Not bundled

`NootedRed.kext` and `ForgedInvariant.kext` (ChefKiss Open Knowledge License, which forbids AI-assisted handling), `HfsPlus.efi` (Apple) and the macOS recovery image (Apple). See `docs/RESTORE.md`.
