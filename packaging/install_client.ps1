<#
  ติดตั้งไคลเอนต์ Last Chaos TH2018 (Nksp.exe ที่คอมไพล์เอง) ลงบนชุดข้อมูลเกม
  ที่มีอยู่แล้ว เช่นโฟลเดอร์ที่แตกจาก FamHawaii_Complete_TH2018.zip

  ตัวอย่าง:
    powershell -ExecutionPolicy Bypass -File install_client.ps1 -GameDir "C:\FamHawaii_Complete_TH2018"
    powershell -ExecutionPolicy Bypass -File install_client.ps1 -GameDir "C:\Game" -ServerIp 192.168.1.50

  หลักการสำคัญเรื่องตำแหน่งไฟล์ (ยืนยันจากการรันจริงบน Windows runner):
    Nksp.exe ต้องอยู่ "โฟลเดอร์ย่อย" (Bin\) ของโฟลเดอร์เกม
    เพราะ Engine/โค้ดฝั่งเกมหาไฟล์ข้อมูล (Data\, Local\, Fonts\) ที่ระดับเหนือขึ้นไปหนึ่งชั้น
    ถ้าเอา exe ไปวางที่ root จะได้ Fatal Error: Cannot open file '..\Fonts\Standard.fnt'
#>
param(
    [Parameter(Mandatory = $true)][string]$GameDir,
    [string]$ServerIp = '127.0.0.1',
    [int]$Port = 4001,
    [string]$PayloadDir = '',
    [switch]$DryRun,
    [switch]$NoBridge,
    [int]$Country = 3,
    [switch]$NoCountry
)

$ErrorActionPreference = 'Stop'

function Write-Step([string]$Text) { Write-Host "== $Text" -ForegroundColor Cyan }
function Write-Ok([string]$Text) { Write-Host "   OK   $Text" -ForegroundColor Green }
function Write-Warn2([string]$Text) { Write-Host "   warn $Text" -ForegroundColor Yellow }

# sl.dta: ฟิลด์ที่ Engine/Network/CommunicationInterface.cpp::ReadInfo() อ่าน
# 6 ไบต์แรกข้าม + iKey(4) + 1 ไบต์ + ServerNum(4) + length(4) + ข้อความเข้ารหัสแบบสะสม
function New-SlDta([string]$Ip, [int]$GamePort) {
    $line = [System.Text.Encoding]::ASCII.GetBytes("FamHawaii $Ip $GamePort 1000 0")
    $out = New-Object System.Collections.Generic.List[byte]
    foreach ($i in 1..6) { $out.Add(0) }
    $out.AddRange([BitConverter]::GetBytes([int]0))
    $out.Add(0)
    $out.AddRange([BitConverter]::GetBytes([int]1))
    $key0 = 1
    $out.AddRange([BitConverter]::GetBytes([int]($line.Length + $key0)))
    $key = 0
    foreach ($ch in $line) {
        $data = ($ch + $key) -band 0xFF
        $out.Add([byte]$data)
        $key = $data
    }
    return $out.ToArray()
}

# 1) หาโฟลเดอร์เกมจริง (รองรับทั้งชี้ที่ zip ที่แตกแล้ว และชี้ที่ client_game)
$root = (Resolve-Path $GameDir).Path
$candidate = Join-Path $root 'client_game'
if (Test-Path (Join-Path $candidate 'Data')) { $root = (Resolve-Path $candidate).Path }
$dataDir = Join-Path $root 'Data'
if (!(Test-Path $dataDir)) { $dataDir = Join-Path $root 'data' }
if (!(Test-Path $dataDir)) { throw "ไม่พบโฟลเดอร์ Data ใน $root — ชี้ -GameDir ไปที่โฟลเดอร์เกม (ที่มี Data\, Local\, Fonts\)" }
Write-Step "โฟลเดอร์เกม: $root"

# 2) หา payload (ไฟล์ที่คอมไพล์ใหม่)
if (!$PayloadDir) {
    foreach ($name in @('payload', '01_CLIENT__วางทับบนเกมเดิม_FamHawaii_Complete_TH2018', '01_CLIENT')) {
        $p = Join-Path $PSScriptRoot $name
        if (Test-Path $p) { $PayloadDir = $p; break }
    }
}
if (!$PayloadDir -or !(Test-Path $PayloadDir)) { throw 'ไม่พบโฟลเดอร์ payload (ไฟล์ไคลเอนต์ที่คอมไพล์ใหม่)' }
$payload = (Resolve-Path $PayloadDir).Path
Write-Step "payload: $payload"

# 3) ตรวจของจำเป็นฝั่งข้อมูล
$requiredData = @('npchelp.lod', 'mobhelp.lod', 'ItemAll.lod')
foreach ($f in $requiredData) {
    $hit = Get-ChildItem $dataDir -Filter $f -File -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($hit) { Write-Ok "data\$f ($($hit.Length) ไบต์)" } else { Write-Warn2 "data\$f ไม่มี — ไคลเอนต์จะไม่ผ่านขั้นโหลดข้อมูล" }
}
foreach ($f in @('npchelp_th.lod', 'mobhelp_th.lod')) {
    $hit = Get-ChildItem $dataDir -Filter $f -File -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($hit) { Write-Ok "data\$f ($($hit.Length) ไบต์)" } else { Write-Warn2 "data\$f ไม่มี (G_THAI จะเปิดไฟล์นี้ก่อน)" }
}

# 4) สำรอง + คัดลอกไฟล์ไคลเอนต์ลงโฟลเดอร์ Bin\ ของเกม
$stamp = Get-Date -Format 'yyyyMMdd_HHmmss'
$backup = Join-Path $root ("_backup_client_" + $stamp)
$targetDir = Join-Path $root 'Bin'
if (!$DryRun) { New-Item -ItemType Directory -Force $targetDir | Out-Null }
$copied = 0
$files = Get-ChildItem $payload -File | Where-Object { $_.Extension -in @('.exe', '.dll', '.dta', '.lod', '.txt', '.ini') }
foreach ($file in $files) {
    $dst = Join-Path $targetDir $file.Name
    if ($DryRun) { Write-Host "   (dry-run) $($file.Name) -> $dst"; continue }
    if (Test-Path $dst) {
        New-Item -ItemType Directory -Force $backup | Out-Null
        Copy-Item $dst (Join-Path $backup $file.Name) -Force
    }
    Copy-Item $file.FullName $dst -Force
    $copied++
    Write-Host "   copy $($file.Name)"
}
Write-Step "คัดลอกไบนารี $copied ไฟล์ไปที่ Bin\ ของเกม"

# 5) ItemAll*.lod ลง Data
$lodSource = Join-Path $payload 'Data'
if (Test-Path $lodSource) {
    foreach ($lod in (Get-ChildItem $payload -Filter 'ItemAll*.lod' -File -Recurse)) {
        $dst = Join-Path $dataDir $lod.Name
        if ($DryRun) { Write-Host "   (dry-run) $($lod.Name) -> $dst"; continue }
        if (Test-Path $dst) {
            New-Item -ItemType Directory -Force $backup | Out-Null
            Copy-Item $dst (Join-Path $backup ($lod.Name + '.Data')) -Force
        }
        Copy-Item $lod.FullName $dst -Force
        Write-Host "   copy Data\$($lod.Name)"
    }
}

# 5.5) ไฟล์ _th ที่ชุดข้อมูลไม่มี -> ใช้ไฟล์กลางแทน (ไคลเอนต์ G_THAI เปิดไฟล์ _th ก่อน)
#      รายการคู่ไฟล์สร้างจาก string literal ใน Engine.dll ตอนแพ็ก (tools/list_th_variants.py)
$variantFile = Join-Path $payload 'th_variants.json'
if (!$NoBridge -and (Test-Path $variantFile)) {
    $variants = (Get-Content $variantFile -Raw | ConvertFrom-Json).pairs
    $bridged = 0
    foreach ($pair in $variants) {
        $folder = if ($pair.folder) { $pair.folder } else { 'data' }
        $dir = Join-Path $root $folder
        if (!(Test-Path $dir)) { $dir = Join-Path $root ($folder.ToLower()) }
        if (!(Test-Path $dir)) { continue }
        $thai = Join-Path $dir $pair.thai
        $generic = Join-Path $dir $pair.generic
        if ((Test-Path $thai) -or !(Test-Path $generic)) { continue }
        if (!$DryRun) { Copy-Item $generic $thai -Force }
        Write-Host "   bridge $folder\$($pair.thai) <- $($pair.generic)"
        $bridged++
    }
    if ($bridged) { Write-Warn2 "เชื่อมไฟล์ _th ที่ขาด $bridged ไฟล์ด้วยไฟล์กลาง (ข้อความอาจเป็นภาษาอังกฤษ)" }
}

# 5.6) ตรวจ "ขนาดเรกคอร์ด" ของไฟล์ help ที่ไคลเอนต์อ่าน (stNpcHelp = 8 ไบต์, หัวไฟล์ 4 ไบต์)
#      ถ้าขนาดไม่ลงตัว = ไฟล์มาจากบิลด์อื่น -> ไคลเอนต์อ่านเกินขอบเขตแล้ว crash (0xC0000409)
#      แก้โดยสำรองไฟล์เดิมไว้ แล้วใช้ไฟล์กลางที่ขนาดถูกต้องแทน
$helpFiles = @(
    @{ Thai = 'npchelp_th.lod'; Generic = 'npchelp.lod' },
    @{ Thai = 'mobhelp_th.lod'; Generic = 'mobhelp.lod' }
)
foreach ($pair in $helpFiles) {
    $thai = Get-ChildItem $dataDir -Filter $pair.Thai -File -ErrorAction SilentlyContinue | Select-Object -First 1
    if (!$thai) { continue }
    if ((($thai.Length - 4) % 8) -eq 0 -and $thai.Length -gt 4) { continue }
    $generic = Get-ChildItem $dataDir -Filter $pair.Generic -File -ErrorAction SilentlyContinue | Select-Object -First 1
    if (!$generic -or ((($generic.Length - 4) % 8) -ne 0)) {
        Write-Warn2 "$($pair.Thai) ขนาดไม่ถูกต้อง ($($thai.Length) ไบต์) และไม่มีไฟล์กลางที่ใช้แทนได้"
        continue
    }
    Write-Warn2 "$($pair.Thai) ขนาดไม่ถูกต้อง ($($thai.Length) ไบต์) -> ใช้ $($pair.Generic) แทน"
    if (!$DryRun) {
        New-Item -ItemType Directory -Force $backup | Out-Null
        Copy-Item $thai.FullName (Join-Path $backup ($pair.Thai + '.invalid')) -Force
        Copy-Item $generic.FullName $thai.FullName -Force
    }
}

$script:PsSeed = [System.Text.Encoding]::ASCII.GetBytes(';!k.az"MAEjhgasbube18340-fZ,;asAOJM.joqwAsefFsFjd')

# ps.dat (persistent config) เข้ารหัสแบบสะสม: byte = rotl(text, (n-i)%8+1) XOR seed[(n+23i)%len]
# เขียนใหม่เฉพาะตัวเลขประเทศ ตรวจ round-trip ก่อนเขียนทับ (ไม่มี python ในเครื่องผู้เล่นก็ใช้ได้)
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

function Get-PsCountry([string]$Path) {
    $raw = [System.IO.File]::ReadAllBytes($Path)
    if ($raw.Length -lt 5) { return $null }
    $n = [BitConverter]::ToInt32($raw, 0)
    if ($n -le 0 -or (4 + $n) -gt $raw.Length) { return $null }
    $payload = New-Object byte[] $n
    [Array]::Copy($raw, 4, $payload, 0, $n)
    $text = [System.Text.Encoding]::ASCII.GetString([byte[]](ConvertFrom-PsData $payload))
    $m = [regex]::Match($text, '(?<pre>\bpersistent\s+extern\s+INDEX\s+g_iCountry\s*=\s*\(INDEX\)\s*)(?<val>-?\d+)(?<post>\s*;)')
    if (-not $m.Success) { return $null }
    return [int]$m.Groups['val'].Value
}

function Set-PsCountry([string]$Path, [int]$Country) {
    $raw = [System.IO.File]::ReadAllBytes($Path)
    $n = [BitConverter]::ToInt32($raw, 0)
    if ($n -le 0 -or (4 + $n) -gt $raw.Length) { throw "ps.dat ยาวผิดปกติ: $Path" }
    $payload = New-Object byte[] $n
    [Array]::Copy($raw, 4, $payload, 0, $n)
    $text = [System.Text.Encoding]::ASCII.GetString([byte[]](ConvertFrom-PsData $payload))
    $pattern = '(?<pre>\bpersistent\s+extern\s+INDEX\s+g_iCountry\s*=\s*\(INDEX\)\s*)(?<val>-?\d+)(?<post>\s*;)'
    if (-not [regex]::IsMatch($text, $pattern)) { throw "ไม่พบ g_iCountry ใน ps.dat: $Path" }
    $evaluator = [System.Text.RegularExpressions.MatchEvaluator] {
        param($m)
        return $m.Groups['pre'].Value + $Country.ToString() + $m.Groups['post'].Value
    }
    $patched = [regex]::Replace($text, $pattern, $evaluator, 1)
    $encoded = [byte[]](ConvertTo-PsData ([System.Text.Encoding]::ASCII.GetBytes($patched)))
    $check = [System.Text.Encoding]::ASCII.GetString([byte[]](ConvertFrom-PsData $encoded))
    if ($check -ne $patched) { throw 'ตรวจ round-trip ของ ps.dat ไม่ผ่าน (จะไม่เขียนทับ)' }
    $out = New-Object System.Collections.Generic.List[byte]
    $out.AddRange([BitConverter]::GetBytes([int]$encoded.Length))
    $out.AddRange([byte[]]$encoded)
    for ($i = 4 + $n; $i -lt $raw.Length; $i++) { $out.Add($raw[$i]) }
    [System.IO.File]::WriteAllBytes($Path, $out.ToArray())
}

# 5.7) ตั้งค่าประเทศใน ps.dat = 3 (ไทย) ให้ไคลเอนต์อ่าน Local\th และ data\*_th.lod
#      ค่าอื่นจะหาไฟล์ข้อความไม่เจอ = เกมปิดทันทีที่เปิด (0xC0000409)
if (!$NoCountry) {
    $psFile = Get-ChildItem $root -Filter 'ps.dat' -Recurse -File -ErrorAction SilentlyContinue | Select-Object -First 1
    if (!$psFile) {
        Write-Warn2 'ไม่พบ ps.dat (Data\etc) — ข้ามการตั้งค่าประเทศ'
    } else {
        $before = Get-PsCountry $psFile.FullName
        if ($DryRun) {
            Write-Host "   (dry-run) ps.dat country $before -> $Country"
        } else {
            New-Item -ItemType Directory -Force $backup | Out-Null
            Copy-Item $psFile.FullName (Join-Path $backup 'ps.dat.orig') -Force
            Set-PsCountry $psFile.FullName $Country
            $after = Get-PsCountry $psFile.FullName
            if ($after -ne $Country) { throw "ตั้งค่าประเทศไม่สำเร็จ (อ่านได้ $after)" }
            Write-Ok "ps.dat country: $before -> $after ($($psFile.FullName))"
        }
    }
}

# 6) sl.dta ชี้เซิร์ฟเวอร์ (วางทั้งที่ root และ Bin\ เพราะต่างรุ่นอ่านต่างที่)
$slBytes = New-SlDta $ServerIp $Port
foreach ($slDir in @($root, $targetDir)) {
    $slPath = Join-Path $slDir 'sl.dta'
    if ($DryRun) { Write-Host "   (dry-run) sl.dta -> $slPath ($ServerIp`:$Port)"; continue }
    if (Test-Path $slPath) {
        New-Item -ItemType Directory -Force $backup | Out-Null
        Copy-Item $slPath (Join-Path $backup ('sl.dta.' + (Split-Path $slDir -Leaf))) -Force
    }
    [System.IO.File]::WriteAllBytes($slPath, $slBytes)
    Write-Ok "sl.dta -> $slPath = FamHawaii $ServerIp`:$Port"
}

# 6.5) เขียนตัวเปิดเกม (ต้องมีอาร์กิวเมนต์ fkzktlfgod! และ cwd ต้องเป็นโฟลเดอร์ Bin)
$launcher = Join-Path $root 'เล่นเกม.bat'
if (!$DryRun) {
    $batLines = @(
        '@echo off',
        'chcp 65001 >nul',
        'cd /d "%~dp0Bin"',
        'if not exist Nksp.exe (echo ไม่พบ Bin\Nksp.exe & pause & exit /b 1)',
        'start "" "Nksp.exe" fkzktlfgod!'
    )
    $bat = ($batLines -join "`r`n") + "`r`n"
    [System.IO.File]::WriteAllText($launcher, $bat, (New-Object System.Text.UTF8Encoding($false)))
    Write-Ok "เล่นเกม.bat -> $launcher"
}

# 7) ตรวจผลลัพธ์
Write-Step 'ตรวจผลลัพธ์'
$checks = @(
    @{ Name = 'Bin\Nksp.exe'; Path = (Join-Path $targetDir 'Nksp.exe') },
    @{ Name = 'Bin\Engine.dll'; Path = (Join-Path $targetDir 'Engine.dll') },
    @{ Name = 'Bin\GameMP.dll'; Path = (Join-Path $targetDir 'GameMP.dll') },
    @{ Name = 'Bin\EntitiesMP.dll'; Path = (Join-Path $targetDir 'EntitiesMP.dll') },
    @{ Name = 'Bin\Shaders.dll'; Path = (Join-Path $targetDir 'Shaders.dll') },
    @{ Name = 'Data\ItemAll.lod'; Path = (Join-Path $dataDir 'ItemAll.lod') },
    @{ Name = 'Data\ItemAll_th.lod'; Path = (Join-Path $dataDir 'ItemAll_th.lod') },
    @{ Name = 'sl.dta'; Path = (Join-Path $targetDir 'sl.dta') }
)
$missing = 0
foreach ($check in $checks) {
    if (Test-Path $check.Path) { Write-Ok $check.Name } else { Write-Warn2 "ขาด $($check.Name)"; $missing++ }
}

if (Test-Path $backup) { Write-Host "`nไฟล์เดิมที่ถูกทับ สำรองไว้ที่: $backup" -ForegroundColor DarkGray }
if ($missing -eq 0) {
    Write-Host "`nเสร็จแล้ว — เปิดเกมด้วย เล่นเกม.bat (หรือ $targetDir\Nksp.exe fkzktlfgod!)" -ForegroundColor Green
    Write-Host "ล็อกอินทดสอบ: test / 1234 (ต้องเปิดเซิร์ฟเวอร์ก่อน)" -ForegroundColor Green
} else {
    Write-Host "`nยังขาด $missing รายการ — ดูข้อความ warn ด้านบน" -ForegroundColor Yellow
    exit 1
}
