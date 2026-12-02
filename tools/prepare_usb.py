"""Copy this repo's OpenCore boot folder onto a FAT32 USB stick and finish it.

Usage (from the repo root, Python 3.9+):

    python tools/prepare_usb.py D:\\ --serial SERIAL --mlb MLB --uuid UUID --rom AABBCCDDEEFF

    D:\\       root of an already formatted FAT32 stick (see tools/format_usb.ps1)
    --serial  SystemSerialNumber for MacBookPro16,3
    --mlb     board serial (MLB)
    --uuid    SystemUUID
    --rom     12 hex digits; the Ethernet MAC address of the laptop is the usual choice

What it does:
  1. Copies EFI/ to the stick.
  2. Downloads HfsPlus.efi (Apple's HFS+ driver, not stored in this repo).
  3. Writes the serial numbers into the stick's config.plist. The copy in the
     repo keeps placeholders on purpose.
  4. Reports which of the two licence-restricted kexts are still missing.

It never formats anything and never writes outside the target folder.
"""
import argparse
import pathlib
import plistlib
import re
import shutil
import sys
import urllib.request

REPO = pathlib.Path(__file__).resolve().parent.parent
HFSPLUS_URL = "https://github.com/acidanthera/OcBinaryData/raw/master/Drivers/HfsPlus.efi"
# Not stored here: their licence forbids redistribution through AI tools, and
# this repo was assembled with one. Download them by hand.
MANUAL_KEXTS = {
    "ForgedInvariant.kext": "REQUIRED. Without it macOS panics about 6 s into boot. "
                            "https://github.com/ChefKissInc/ForgedInvariant/releases",
    "NootedRed.kext": "Optional and switched off in config.plist (black screen on this panel). "
                      "https://github.com/ChefKissInc/NootedRed/releases",
}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target", help="root of the USB stick, e.g. D:\\")
    ap.add_argument("--serial")
    ap.add_argument("--mlb")
    ap.add_argument("--uuid")
    ap.add_argument("--rom")
    ap.add_argument("--skip-download", action="store_true", help="do not fetch HfsPlus.efi")
    a = ap.parse_args()

    target = pathlib.Path(a.target)
    if not target.is_dir():
        sys.exit(f"{target} is not a folder")
    dst = target / "EFI"
    if dst.exists():
        sys.exit(f"{dst} already exists. Move or delete it first; this script will not overwrite a boot folder.")

    shutil.copytree(REPO / "EFI", dst)
    print(f"copied EFI -> {dst}")

    hfs = dst / "OC" / "Drivers" / "HfsPlus.efi"
    if a.skip_download:
        print("skipped HfsPlus.efi download; add it to EFI/OC/Drivers before booting")
    else:
        with urllib.request.urlopen(HFSPLUS_URL, timeout=60) as r:
            data = r.read()
        if not data.startswith(b"MZ") or len(data) < 20000:
            sys.exit("HfsPlus.efi download does not look like an EFI binary; aborting")
        hfs.write_bytes(data)
        print(f"downloaded HfsPlus.efi ({len(data)} bytes)")

    cfg = dst / "OC" / "config.plist"
    c = plistlib.loads(cfg.read_bytes())
    g = c["PlatformInfo"]["Generic"]
    given = [a.serial, a.mlb, a.uuid, a.rom]
    if all(given):
        if not re.fullmatch(r"[0-9A-Fa-f]{12}", a.rom):
            sys.exit("--rom must be 12 hex digits")
        g["SystemSerialNumber"] = a.serial
        g["MLB"] = a.mlb
        g["SystemUUID"] = a.uuid
        g["ROM"] = bytes.fromhex(a.rom)
        cfg.write_bytes(plistlib.dumps(c, sort_keys=True))
        print("serial numbers written to the stick's config.plist")
    elif any(given):
        sys.exit("give all four of --serial --mlb --uuid --rom, or none")
    else:
        print("NOTE: placeholder serial numbers left in place. macOS will boot, "
              "but do not sign in to an Apple Account like this.")

    kexts = dst / "OC" / "Kexts"
    enabled = {e["BundlePath"]: e["Enabled"] for e in c["Kernel"]["Add"]}
    blocked = False
    for name, why in MANUAL_KEXTS.items():
        if not (kexts / name).is_dir():
            print(f"MISSING {name}: {why}")
            blocked = blocked or enabled.get(name, False)
    missing_other = [b for b, on in enabled.items() if on and b not in MANUAL_KEXTS and not (kexts / b).is_dir()]
    if missing_other:
        sys.exit(f"enabled kexts missing from the copy: {missing_other}")
    if not (target / "com.apple.recovery.boot" / "BaseSystem.dmg").is_file():
        print("MISSING com.apple.recovery.boot: only needed to install macOS, not to boot an existing install. "
              "See docs/RESTORE.md.")
    print("NOT READY TO BOOT until the required kext above is added." if blocked else "Boot folder is complete.")


if __name__ == "__main__":
    main()
