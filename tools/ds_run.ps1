# Run Uchuu Senkan Yamato (SLPS-01900) in DuckStation following a list of steps, in the background, then keep
# its save file (main + video memory) as reference data. Output is game data: out/ or captures/.
#   powershell -File tools\ds_run.ps1 -Out out\ds\race1 -Steps "wait:8","key:K","wait:2","shot:menu","key:K" [-State file.sav]
# -MuteCD: silence the CD's sound (narration, XA) for this run only, to record the sound chip alone.
# -Disc X.cue: run a test disc instead of the original.
# Keys: K=Cross, L=Circle, J=Square, I=Triangle, Return=Start, W/A/S/D=pad.
# -DiscKey: F6 = "switch to next disc" (for .m3u playlists: disc-swap tests), this run only.
# -CDSpeed N: CD read and seek speed-up N (1 = like the console, 8 = eight times faster loading), this run only.
# -KeyPad: add the keyboard keys below to pad 1's bindings for this run (when pad 1 is bound to a gamepad only).
# -NoCard: no memory cards in either slot for this run (as the port until saving exists, A20).
# Steps: wait:SECONDS | key:NAME[+NAME...] (tools\ds_keys.ps1 names; K=Cross, Return=Start, W/A/S/D=pad)
#        shot:NAME (window picture -> NAME.png) | audio (start/stop DuckStation's lossless sound
#        recording, hotkey F9; the WAV files are moved to DIR at the end)
param([Parameter(Mandatory)][string]$Out, [Parameter(Mandatory)][string]$Steps, [string]$State = "", [switch]$MuteCD, [switch]$NoCard, [string]$Disc = "", [switch]$DiscKey, [switch]$KeyPad, [int]$CDSpeed = 0)
$ErrorActionPreference = "Stop"
$stepList = @($Steps -split "[,;\s]+" | Where-Object { $_ })   # (powershell -File may turn commas into spaces)
$root = Resolve-Path (Join-Path $PSScriptRoot "..")
$ext = Join-Path $root "..\..\Space Griffon\tools\ext"   # shared emulator install
$ds = Join-Path $ext "duckstation\duckstation-qt-x64-ReleaseLTCG.exe"
$resume = Join-Path $ext "duckstation\savestates\SLPS-01900_resume.sav"
New-Item -ItemType Directory -Force $Out | Out-Null
$args = @("-batch")
if ($State) { $args += @("-statefile", "`"$((Resolve-Path $State).Path)`"") }
if (-not $Disc) { $Disc = Join-Path $root 'Uchuu Senkan Yamato - Haruka naru Hoshi Iscandar (Japan).cue' }
$args += @("--", "`"$((Resolve-Path $Disc).Path)`"")
if (Test-Path $resume) { Remove-Item $resume }
$videos = Join-Path $ext "duckstation\videos"
New-Item -ItemType Directory -Force $videos | Out-Null
$before = @(Get-ChildItem $videos -Filter *.wav | ForEach-Object { $_.FullName })
$ini = Join-Path $ext "duckstation\settings.ini"
$iniBackup = $null
if ($MuteCD -or $NoCard -or $DiscKey -or $KeyPad -or $CDSpeed) {
    $iniBackup = [System.IO.File]::ReadAllText($ini)
    $extra = ""
    if ($DiscKey) { $iniBackup2 = $iniBackup.Replace("[Hotkeys]", "[Hotkeys]`r`nSwitchToNextDisc = Keyboard/F6") }
    if ($MuteCD) { $extra += "`r`n`r`n[CDROM]`r`nMuteCDAudio = true" }
    if ($CDSpeed) { $extra += "`r`n`r`n[CDROM]`r`nReadSpeedup = $CDSpeed`r`nSeekSpeedup = $CDSpeed" }
    if ($NoCard) { $extra += "`r`n`r`n[MemoryCards]`r`nCard1Type = None`r`nCard2Type = None" }
    $base = $iniBackup; if ($DiscKey) { $base = $iniBackup2 }
    if ($KeyPad) {
        $map = @{ Cross = "K"; Circle = "L"; Square = "J"; Triangle = "I"; Start = "Return"; Up = "W"; Down = "S"; Left = "A"; Right = "D" }
        $sec = [regex]::Match($base, "\[Pad1\][^\[]*")
        $pad = $sec.Value
        foreach ($b in $map.Keys) { $pad = [regex]::Replace($pad, "(?m)^$b = ([^\r\n]*?)[ \t]*(?=\r?$)", "$b = `$1 & Keyboard/$($map[$b])") }
        $base = $base.Substring(0, $sec.Index) + $pad + $base.Substring($sec.Index + $sec.Length)
    }
    [System.IO.File]::WriteAllText($ini, $base.TrimEnd() + $extra + "`r`n")
}
$p = Start-Process $ds -ArgumentList $args -PassThru
try {
    foreach ($s in $stepList) {
        $kind, $val = $s -split ":", 2
        switch ($kind) {
            "wait" { Start-Sleep -Milliseconds ([int]([double]$val * 1000)) }
            "key"  { & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot "ds_keys.ps1") -ProcessId $p.Id -Keys ($val -split "\+") | Out-Null }
            "audio" { & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot "ds_keys.ps1") -ProcessId $p.Id -Keys F9 | Out-Null }
            "shot" { & powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $PSScriptRoot "capture_window.ps1") -ProcessId $p.Id -Out (Join-Path $Out "$val.png") | Out-Null }
            default { throw "unknown step $s" }
        }
    }
} finally {
    [void]$p.CloseMainWindow()
    if (-not $p.WaitForExit(30000)) { Stop-Process -Id $p.Id }
    if ($null -ne $iniBackup) { [System.IO.File]::WriteAllText($ini, $iniBackup) }
}
Get-ChildItem $videos -Filter *.wav | Where-Object { $before -notcontains $_.FullName } | ForEach-Object {
    Move-Item $_.FullName (Join-Path $Out $_.Name) -Force; "sound recording $(Join-Path $Out $_.Name)" }
if (Test-Path $resume) { Copy-Item $resume (Join-Path $Out "final.sav") -Force; "saved $(Join-Path $Out 'final.sav')" }
else { "no save file was written" }
