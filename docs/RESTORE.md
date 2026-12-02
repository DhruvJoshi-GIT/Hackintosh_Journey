# Restoring the setup onto a USB stick

This rebuilds the working boot stick from this repo and reinstalls macOS Sequoia on the Lenovo IdeaPad Gaming 3 15ARH05 (82EY). Allow about 20 minutes for the stick and an hour for the install.

## What you need

- A USB stick of 4 GB or more that can be erased.
- Python 3.9 or newer on Windows.
- Ethernet or iPhone USB tethering. Wi-Fi does not work in macOS on this laptop.
- A USB mouse for the installer.
- Your four identity values (serial, board serial, UUID, ROM). They are **not** in this repo. Keep them somewhere private. New ones can be generated with `macserial` from the OpenCore package if the old ones are lost.

## 1. Format the stick

In an administrator PowerShell window, with only the target stick plugged in:

```
powershell -ExecutionPolicy Bypass -File tools\format_usb.ps1 -DiskNumber <n>
```

Find `<n>` with `Get-Disk`. The script refuses anything that is not a small Kingston USB disk; edit the check at the top if your stick is another brand. It creates one FAT32 partition labelled `OPENCORE`.

## 2. Copy the boot folder

From the repo root, where `D:\` is the stick:

```
python tools\prepare_usb.py D:\ --serial <serial> --mlb <board serial> --uuid <uuid> --rom <12 hex digits>
```

This copies `EFI`, downloads `HfsPlus.efi`, writes your identity values into the stick's config, and lists what is still missing.

## 3. Add the two kexts that are not in this repo

Their licence forbids handling by AI tools, and this repo was assembled with one, so download them yourself.

| Kext | Needed? | From |
|---|---|---|
| `ForgedInvariant.kext` | **Required.** Without it macOS panics about 6 seconds into boot | github.com/ChefKissInc/ForgedInvariant/releases |
| `NootedRed.kext` | Optional. It is switched off in the config | github.com/ChefKissInc/NootedRed/releases |

Unzip each release and put the `.kext` folder in `D:\EFI\OC\Kexts`. The config already has entries for both, so nothing else needs editing.

## 4. Add the macOS recovery image (only to install)

Skip this if macOS is already installed and you only need a boot stick.

Download the OpenCore release package, then from its `Utilities\macrecovery` folder:

```
python macrecovery.py -b Mac-7BA5B2D9E42DDD94 -m 00000000000000000 -o com.apple.recovery.boot download
```

That fetches the Sequoia recovery image (about 850 MB). Copy the resulting `com.apple.recovery.boot` folder to the root of the stick, next to `EFI`.

## 5. Firmware settings

Enter setup with Fn+F2 at the Lenovo logo.

1. Exit → `OS Optimized Defaults` → **Disabled**. Do this first; while it is on, Secure Boot is forced on.
2. Security → `Secure Boot` → **Disabled**.
3. Boot → `Boot Mode` → **UEFI**, `USB Boot` → **Enabled**.

This firmware has no Fast Boot, Above 4G Decoding, CSM or UMA frame buffer options. None are needed.

## 6. Install

1. Plug in Ethernet, the USB mouse and the charger.
2. Power on, tap **F12**, pick the stick.
3. In the OpenCore menu pick the entry ending in `(dmg)`.
4. Wait. Text scrolls for about a minute, then the Recovery window appears. It is slow; there is no graphics acceleration.
5. Wait 30 seconds, then Utilities → Terminal → `ping -c 3 apple.com`. The installer stalls on "Loading installation information" if it starts before the network is up.
6. Disk Utility → View → **Show All Devices** → select the target drive itself → Erase → **APFS**, **GUID Partition Map**.
7. Quit Disk Utility → Reinstall macOS Sequoia → pick the new volume.
8. On each restart press F12, pick the stick, then **macOS Installer**, until the setup screens appear.

The Windows drive (Samsung PM991) is hidden from macOS by the config, so it cannot be erased by mistake. If a Samsung drive does show up in Disk Utility, stop.

## 7. Boot without the stick (optional)

In macOS Terminal:

```
diskutil list
sudo diskutil mount disk0s1
cp -R /Volumes/OPENCORE/EFI /Volumes/EFI/
```

Check with `diskutil list` that `disk0s1` is the ~209 MB `EFI` line under the macOS drive before mounting. Afterwards: F12 → the internal drive's entry → macOS.

## 8. Apple services

1. About This Mac → More Info: confirm the serial is the one you supplied.
2. Enter it at checkcoverage.apple.com. It must come back as invalid or uncheckable. If it shows a real Mac, generate another serial and do not sign in.
3. Terminal → `networksetup -listallhardwareports`: Ethernet should be `en0`.
4. Sign in with your Apple Account, then App Store, then Messages and FaceTime.

## Dual-boot note

macOS keeps the hardware clock in UTC and Windows keeps it in local time, so Windows shows the wrong time after each macOS session. To make Windows use UTC too, in an administrator terminal:

```
reg add "HKLM\SYSTEM\CurrentControlSet\Control\TimeZoneInformation" /v RealTimeIsUniversal /t REG_DWORD /d 1 /f
```

Set it back to `0` if macOS is removed.
