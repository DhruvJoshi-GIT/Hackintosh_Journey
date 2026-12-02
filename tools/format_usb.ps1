# Wipes the Kingston USB stick and makes one FAT32 partition labelled OPENCORE.
# Runs elevated. Refuses anything that is not a small Kingston USB disk.
param([int]$DiskNumber = 2)
$ErrorActionPreference = 'Stop'
$log = Join-Path $PSScriptRoot 'usb-format.log'
try {
    $d = Get-Disk -Number $DiskNumber
    if ($d.BusType -ne 'USB' -or $d.FriendlyName -notlike 'Kingston*' -or $d.Size -gt 40GB -or $d.IsBoot -or $d.IsSystem) {
        throw "Disk $DiskNumber is not the expected Kingston USB stick: $($d.FriendlyName) $($d.BusType) $([math]::Round($d.Size/1GB,1)) GB"
    }
    "target: $($d.FriendlyName) $($d.BusType) $([math]::Round($d.Size/1GB,1)) GB serial $($d.SerialNumber)" | Set-Content $log
    Clear-Disk -Number $DiskNumber -RemoveData -RemoveOEM -Confirm:$false
    if ((Get-Disk -Number $DiskNumber).PartitionStyle -eq 'RAW') { Initialize-Disk -Number $DiskNumber -PartitionStyle GPT }
    $p = New-Partition -DiskNumber $DiskNumber -UseMaximumSize -AssignDriveLetter
    $v = Format-Volume -Partition $p -FileSystem FAT32 -NewFileSystemLabel 'OPENCORE' -Confirm:$false
    "OK drive $($p.DriveLetter): $($v.FileSystem) $([math]::Round($v.Size/1GB,1)) GB" | Add-Content $log
} catch {
    "FAILED: $_" | Add-Content $log
    exit 1
}
