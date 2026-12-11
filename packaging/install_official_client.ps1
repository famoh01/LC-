<#
  ติดตั้ง "ไบนารีไคลเอนต์ไทยทางการ" (จาก Setup 181010) ทับชุดข้อมูลเกมที่มีอยู่แล้ว
  ใช้เมื่อข้อมูลเกมตรงกับบิลด์นี้ (npchelp_th.lod = 12,311 ไบต์) — ไม่ต้องแพตช์ข้อมูลใด ๆ

  ตัวอย่าง:
    powershell -ExecutionPolicy Bypass -File install_official_client.ps1 -GameDir "C:\FamHawaii_Complete_TH2018" -ServerIp 127.0.0.1
#>
param(
    [Parameter(Mandatory = $true)][string]$GameDir,
    [string]$ServerIp = '127.0.0.1',
    [int]$Port = 4001,
    [int]$Country = 3,
    [switch]$PatchCountry,
    [switch]$SkipRuntime,
    [switch]$DryRun
)

$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$payload = Join-Path $here 'payload'
$root = (Resolve-Path $GameDir).Path
$bin = Join-Path $root 'Bin'
if (!(Test-Path $bin)) { $bin = $root; New-Item -ItemType Directory -Force $bin | Out-Null }
$backup = Join-Path $here ('backup_' + (Get-Date -Format yyyyMMdd_HHmmss))

function Write-Step([string]$t) { Write-Host "== $t" -ForegroundColor Cyan }
function Write-Ok([string]$t) { Write-Host "   OK   $t" -ForegroundColor Green }

$script:PsSeed = [System.Text.Encoding]::ASCII.GetBytes(';!k.az"MAEjhgasbube18340-fZ,;asAOJM.joqwAsefFsFjd')

function ConvertFrom-PsData([byte[]]$data) {
    $n = $data.Length
    $out = New-Object byte[] $n
    for ($i = 0; $i -lt $n; $i++) {
        $shift = (($n - $i) % 8) + 1
        $v = ([int]$data[$i]) -bxor ([int]$script:PsSeed[($n + 23 * $i) % $script:PsSeed.Length])
        $out[$i] = [byte](((($v -shr $shift) -bor ($v -shl (8 - $shift))) -band 0xFF))
    }
    return $out
}

function ConvertTo-PsData([byte[]]$data) {
    $n = $data.Length
    $out = New-Object byte[] $n
    for ($i = 0; $i -lt $n; $i++) {
        $shift = (($n - $i) % 8) + 1
        $v = [int]$data[$i]
        $v = ((($v -shl $shift) -bor ($v -shr (8 - $shift))) -band 0xFF)
        $out[$i] = [byte]($v -bxor ([int]$script:PsSeed[($n + 23 * $i) % $script:PsSeed.Length]))
    }
    return $out
}

function Get-PsCountry([string]$path) {
    $raw = [System.IO.File]::ReadAllBytes($path)
    if ($raw.Length -lt 5) { return $null }
    $n = [BitConverter]::ToInt32($raw, 0)
    if ($n -le 0 -or (4 + $n) -gt $raw.Length) { return $null }
    $buf = New-Object byte[] $n
    [Array]::Copy($raw, 4, $buf, 0, $n)
    $text = [System.Text.Encoding]::ASCII.GetString([byte[]](ConvertFrom-PsData $buf))
    $m = [regex]::Match($text, 'g_iCountry\s*=\s*\(INDEX\)\s*(?<v>-?\d+)')
    if (!$m.Success) { return $null }
    return [int]$m.Groups['v'].Value
}

function Set-PsCountry([string]$path, [int]$country) {
    $raw = [System.IO.File]::ReadAllBytes($path)
    $n = [BitConverter]::ToInt32($raw, 0)
    if ($n -le 0 -or (4 + $n) -gt $raw.Length) { throw "ps.dat ยาวผิดปกติ: $path" }
    $buf = New-Object byte[] $n
    [Array]::Copy($raw, 4, $buf, 0, $n)
    $text = [System.Text.Encoding]::ASCII.GetString([byte[]](ConvertFrom-PsData $buf))
    $pattern = '(?<pre>\bpersistent\s+extern\s+INDEX\s+g_iCountry\s*=\s*\(INDEX\)\s*)(?<val>-?\d+)(?<post>\s*;)'
    if (-not [regex]::IsMatch($text, $pattern)) { throw "ไม่พบ g_iCountry ใน ps.dat: $path" }
    $ev = [System.Text.RegularExpressions.MatchEvaluator] { param($m) $m.Groups['pre'].Value + $country.ToString() + $m.Groups['post'].Value }
    $patched = [regex]::Replace($text, $pattern, $ev, 1)
    $enc = [byte[]](ConvertTo-PsData ([System.Text.Encoding]::ASCII.GetBytes($patched)))
    if ([System.Text.Encoding]::ASCII.GetString([byte[]](ConvertFrom-PsData $enc)) -ne $patched) { throw 'ตรวจ round-trip ไม่ผ่าน' }
    $out = New-Object System.Collections.Generic.List[byte]
    $out.AddRange([BitConverter]::GetBytes([int]$enc.Length))
    $out.AddRange($enc)
    for ($i = 4 + $n; $i -lt $raw.Length; $i++) { $out.Add($raw[$i]) }
    [System.IO.File]::WriteAllBytes($path, $out.ToArray())
}

function New-SlDta([string]$ip, [int]$port) {
    $line = [System.Text.Encoding]::ASCII.GetBytes("FamHawaii $ip $port 1000 0")
    $out = New-Object System.Collections.Generic.List[byte]
    foreach ($i in 1..6) { $out.Add(0) }
    $out.AddRange([BitConverter]::GetBytes([int]0))
    $out.Add(0)
    $out.AddRange([BitConverter]::GetBytes([int]1))
    $out.AddRange([BitConverter]::GetBytes([int]($line.Length + 1)))
    $key = 0
    foreach ($b in $line) { $v = ($b + $key) -band 0xFF; $out.Add([byte]$v); $key = $v }
    return $out.ToArray()
}

Write-Step "ติดตั้งไคลเอนต์ทางการลง $root"

# 0) Visual C++ 2010 runtime — ไคลเอนต์ตัวนี้ต้องใช้ MSVCP100.dll ถ้าไม่มีจะขึ้น
#    "The code execution cannot proceed because MSVCP100.dll was not found"
if (!$SkipRuntime -and !$DryRun) {
    $haveRuntime = (Test-Path "$env:SystemRoot\SysWOW64\msvcp100.dll") -or (Test-Path "$env:SystemRoot\System32\msvcp100.dll")
    if ($haveRuntime) {
        Write-Ok 'มี Visual C++ 2010 runtime อยู่แล้ว'
    } else {
        $url = 'https://download.microsoft.com/download/1/6/5/165255E7-1014-4D0A-B094-B6A430A6BFFC/vcredist_x86.exe'
        $dst = Join-Path $env:TEMP 'vcredist_x86_2010.exe'
        Write-Host "   กำลังดาวน์โหลด Visual C++ 2010 runtime..."
        try {
            [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
            Invoke-WebRequest -Uri $url -OutFile $dst -UseBasicParsing
            $p = Start-Process $dst -ArgumentList '/q', '/norestart' -Wait -PassThru
            Write-Ok "ติดตั้ง runtime แล้ว (exit=$($p.ExitCode)) — ถ้าเกมยังขึ้นว่าไม่พบ DLL ให้รีสตาร์ทเครื่องหนึ่งครั้ง"
        } catch {
            Write-Warning "ติดตั้ง runtime อัตโนมัติไม่สำเร็จ: $($_.Exception.Message)"
            Write-Warning "ให้โหลด vcredist_x86.exe (Visual C++ 2010 SP1 x86) มาลงเองก่อนเปิดเกม"
        }
    }
}
if (!(Test-Path $payload)) { throw "ไม่พบโฟลเดอร์ payload ข้างสคริปต์" }

# 1) ไบนารี -> Bin\
Get-ChildItem (Join-Path $payload 'Bin') -File -Recurse | ForEach-Object {
    $dst = Join-Path $bin $_.Name
    if ($DryRun) { Write-Host "   (dry-run) $($_.Name) -> Bin"; return }
    if (Test-Path $dst) {
        New-Item -ItemType Directory -Force $backup | Out-Null
        Copy-Item $dst (Join-Path $backup ($_.Name + '.old')) -Force
    }
    Copy-Item $_.FullName $dst -Force
}
Write-Ok "คัดลอกไบนารีทางการ $(@(Get-ChildItem (Join-Path $payload 'Bin') -File).Count) ไฟล์ไปที่ Bin\"

# 2) ไฟล์ .dta ที่อยู่ระดับเกม
Get-ChildItem $payload -File -Filter '*.dta' | ForEach-Object {
    if ($DryRun) { return }
    Copy-Item $_.FullName (Join-Path $root $_.Name) -Force
}

# 3) ps.dat — ห้ามแพตช์! ไฟล์ ps.dat ของทางการต้องคงไว้ตามเดิม
#    (ทดสอบแล้ว: แพตช์ country แล้ว Engine.dll แครช 0xC0000005 ตอนเปิดเกม)
$ps = Get-ChildItem $root -Filter 'ps.dat' -Recurse -File | Select-Object -First 1
if ($ps) {
    if (!$DryRun) {
        New-Item -ItemType Directory -Force $backup | Out-Null
        Copy-Item $ps.FullName (Join-Path $backup 'ps.dat.orig') -Force
    }
    if ($PatchCountry) {
        $before = Get-PsCountry $ps.FullName
        if (!$DryRun) {
            Set-PsCountry $ps.FullName $Country
            Write-Ok "ps.dat country: $before -> $(Get-PsCountry $ps.FullName) (เปิดด้วย -PatchCountry เท่านั้น)"
        }
    } else {
        Write-Ok "ps.dat คงของทางการไว้ ($(Get-PsCountry $ps.FullName))"
    }
} else {
    Write-Warning 'ไม่พบ ps.dat — เกมจะสร้างใหม่เองตอนเปิดครั้งแรก'
}

# 4) sl.dta ชี้เซิร์ฟเวอร์ (วางทั้ง root และ Bin)
$sl = New-SlDta $ServerIp $Port
foreach ($dir in @($root, $bin)) {
    if ($DryRun) { continue }
    [System.IO.File]::WriteAllBytes((Join-Path $dir 'sl.dta'), $sl)
}
Write-Ok "sl.dta -> FamHawaii $ServerIp`:$Port (ทั้ง root และ Bin)"

# 5) ตัวเปิดเกม
if (!$DryRun) {
    $bat = @(
        '@echo off',
        'chcp 65001 >nul',
        'cd /d "%~dp0"',
        'if not exist "Bin\Nksp.exe" (echo ไม่พบ Bin\Nksp.exe & pause & exit /b 1)',
        'start "" "Bin\Nksp.exe" fkzktlfgod!',
        'rem ห้ามใช้ LC.exe หรือ Launch_Game.exe — ตัวนั้นบังคับ Easy Anti-Cheat'
    ) -join "`r`n"
    [System.IO.File]::WriteAllText((Join-Path $root 'เล่นเกม.bat'), $bat + "`r`n", (New-Object System.Text.UTF8Encoding($false)))
    Write-Ok "เล่นเกม.bat"
}

Write-Host "`nเสร็จแล้ว — เปิดด้วย เล่นเกม.bat`nล็อกอิน: test / 1234" -ForegroundColor Green
