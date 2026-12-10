<#
  ติดตั้งไคลเอนต์ Last Chaos TH2018 (Nksp.exe ที่คอมไพล์เอง) ลงบนชุดข้อมูลเกม
  ที่มีอยู่แล้ว เช่นโฟลเดอร์ที่แตกจาก FamHawaii_Complete_TH2018.zip

  ตัวอย่าง:
    powershell -ExecutionPolicy Bypass -File install_client.ps1 -GameDir "C:\FamHawaii_Complete_TH2018"
    powershell -ExecutionPolicy Bypass -File install_client.ps1 -GameDir "C:\Game" -ServerIp 192.168.1.50

  หลักการสำคัญ: Engine หาไฟล์ข้อมูลจาก "โฟลเดอร์ที่มี Nksp.exe"
  (Engine/World/WorldData.cpp ใช้ _fnmApplicationPath) ดังนั้น Nksp.exe ต้องอยู่
  ระดับเดียวกับ Data\ , Local\ , Fonts\ — ไม่ใช่ใน Bin\
#>
param(
    [Parameter(Mandatory = $true)][string]$GameDir,
    [string]$ServerIp = '127.0.0.1',
    [int]$Port = 4001,
    [string]$PayloadDir = '',
    [switch]$DryRun,
    [switch]$NoBridge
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

# 4) สำรอง + คัดลอกไฟล์ไคลเอนต์ลง "root ของเกม" (ไม่ใช่ Bin)
$stamp = Get-Date -Format 'yyyyMMdd_HHmmss'
$backup = Join-Path $root ("_backup_client_" + $stamp)
$copied = 0
$files = Get-ChildItem $payload -File | Where-Object { $_.Extension -in @('.exe', '.dll', '.dta', '.lod', '.txt', '.ini') }
foreach ($file in $files) {
    $dst = Join-Path $root $file.Name
    if ($DryRun) { Write-Host "   (dry-run) $($file.Name) -> $dst"; continue }
    if (Test-Path $dst) {
        New-Item -ItemType Directory -Force $backup | Out-Null
        Copy-Item $dst (Join-Path $backup $file.Name) -Force
    }
    Copy-Item $file.FullName $dst -Force
    $copied++
    Write-Host "   copy $($file.Name)"
}
Write-Step "คัดลอกไบนารี $copied ไฟล์ไปที่ root ของเกม"

# 5) ItemAll*.lod ลง Data
$lodSource = Join-Path $payload 'Data'
if (Test-Path $lodSource) {
    foreach ($lod in Get-ChildItem $lodSource -Filter 'ItemAll*.lod' -File) {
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

# 6) sl.dta ชี้เซิร์ฟเวอร์
$slPath = Join-Path $root 'sl.dta'
if ($DryRun) {
    Write-Host "   (dry-run) sl.dta -> $ServerIp`:$Port"
} else {
    if (Test-Path $slPath) {
        New-Item -ItemType Directory -Force $backup | Out-Null
        Copy-Item $slPath (Join-Path $backup 'sl.dta') -Force
    }
    [System.IO.File]::WriteAllBytes($slPath, (New-SlDta $ServerIp $Port))
    Write-Ok "sl.dta = FamHawaii $ServerIp`:$Port"
}

# 7) ตรวจผลลัพธ์
Write-Step 'ตรวจผลลัพธ์'
$checks = @(
    @{ Name = 'Nksp.exe'; Path = (Join-Path $root 'Nksp.exe') },
    @{ Name = 'Engine.dll'; Path = (Join-Path $root 'Engine.dll') },
    @{ Name = 'GameMP.dll'; Path = (Join-Path $root 'GameMP.dll') },
    @{ Name = 'EntitiesMP.dll'; Path = (Join-Path $root 'EntitiesMP.dll') },
    @{ Name = 'Shaders.dll'; Path = (Join-Path $root 'Shaders.dll') },
    @{ Name = 'Data\ItemAll.lod'; Path = (Join-Path $dataDir 'ItemAll.lod') },
    @{ Name = 'Data\ItemAll_th.lod'; Path = (Join-Path $dataDir 'ItemAll_th.lod') },
    @{ Name = 'sl.dta'; Path = $slPath }
)
$missing = 0
foreach ($check in $checks) {
    if (Test-Path $check.Path) { Write-Ok $check.Name } else { Write-Warn2 "ขาด $($check.Name)"; $missing++ }
}

if (Test-Path $backup) { Write-Host "`nไฟล์เดิมที่ถูกทับ สำรองไว้ที่: $backup" -ForegroundColor DarkGray }
if ($missing -eq 0) {
    Write-Host "`nเสร็จแล้ว — เปิด $root\Nksp.exe ได้เลย" -ForegroundColor Green
    Write-Host "ล็อกอินทดสอบ: test / 1234 (ต้องเปิดเซิร์ฟเวอร์ก่อน)" -ForegroundColor Green
} else {
    Write-Host "`nยังขาด $missing รายการ — ดูข้อความ warn ด้านบน" -ForegroundColor Yellow
    exit 1
}
