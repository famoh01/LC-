# ติดตั้งเซิร์ฟเวอร์ Last Chaos TH2018 บนเครื่อง Windows ด้วย WSL2 + เชื่อมกับไคลเอนต์ให้อัตโนมัติ
# ใช้ (Run as Administrator): powershell -ExecutionPolicy Bypass -File tools\setup-server-wsl.ps1 -ServerZip "C:\path\LastChaos_TH2018_SERVER_Playable_Linux_x64.zip" -ClientRoot "C:\LastChaos\app"
param(
    [Parameter(Mandatory = $true)][string]$ServerZip,
    [string]$ClientRoot = "",
    [string]$ServerIp = "103.4.158.227",
    [int]$Port = 4001,
    [string]$Distro = "Ubuntu-24.04"
)

$ErrorActionPreference = 'Stop'
function Info([string]$t) { Write-Host "[server] $t" -ForegroundColor Cyan }
function Warn([string]$t) { Write-Host "[server] $t" -ForegroundColor Yellow }

if (-not ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Warn 'ต้องรันแบบ Run as Administrator'; exit 1
}

# 1) WSL2 + Ubuntu
Info 'ตรวจ WSL...'
$wslOk = $true
try { wsl.exe --status *> $null } catch { $wslOk = $false }
if (-not $wslOk) {
    Warn 'ยังไม่มี WSL — กำลังติดตั้ง (อาจต้องรีสตาร์ทเครื่อง 1 ครั้ง)'
    wsl.exe --install --no-distribution
    Warn 'ติดตั้ง WSL แล้ว กรุณารีสตาร์ทเครื่องแล้วรันสคริปต์นี้อีกครั้ง'; exit 0
}
$distros = (wsl.exe -l -q) -split "`r?`n" | Where-Object { $_.Trim() }
if (-not ($distros | Where-Object { $_ -match 'Ubuntu' })) {
    Info "ติดตั้ง $Distro ..."
    wsl.exe --install -d $Distro --no-launch
    Start-Sleep -Seconds 20
}
$Distro = ($distros + (wsl.exe -l -q) -split "`r?`n" | Where-Object { $_ -match 'Ubuntu' } | Select-Object -First 1).Trim()
if (-not $Distro) { $Distro = 'Ubuntu-24.04' }
Info "ใช้ distro: $Distro"

# 2) คัดลอกแพ็กเกจเซิร์ฟเวอร์เข้า WSL
if (-not (Test-Path $ServerZip)) { Warn "ไม่พบไฟล์ $ServerZip"; exit 1 }
$tmp = Join-Path $env:TEMP 'lc-server'
if (Test-Path $tmp) { Remove-Item $tmp -Recurse -Force }
Expand-Archive -Path $ServerZip -DestinationPath $tmp -Force
$pkg = Get-ChildItem $tmp -Directory -Recurse | Where-Object { Test-Path (Join-Path $_.FullName 'start_all.sh') } | Select-Object -First 1
if (-not $pkg) { Warn 'หา start_all.sh ในแพ็กเกจไม่เจอ'; exit 1 }
Info "แพ็กเกจ: $($pkg.FullName)"

wsl.exe -d $Distro -u root -- mkdir -p /opt/lc
wsl.exe -d $Distro -u root -- bash -lc "rm -rf /opt/lc/*"
$wslPath = (wsl.exe -d $Distro -u root -- wslpath -a "$($pkg.FullName)").Trim()
wsl.exe -d $Distro -u root -- bash -lc "cp -a '$wslPath/.' /opt/lc/ && chmod -R +x /opt/lc"

# 3) ติดตั้งไลบรารี + ฐานข้อมูล + เปิดเซิร์ฟเวอร์
Info 'ติดตั้งไลบรารีและฐานข้อมูลใน WSL (ใช้เวลาหลายนาที)...'
$script = @'
set -e
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
for p in liblog4cxx15 libjsoncpp25 libboost-thread1.83.0 unixodbc mariadb-server mariadb-client tdsodbc; do
  apt-get install -y -qq "$p" || echo "skip $p"
done
service mariadb start || systemctl start mariadb || true
cd /opt/lc/db && bash import_db.sh
cd /opt/lc && bash start_all.sh
sleep 5
bash check.sh || true
'@
$script | Out-File -FilePath (Join-Path $env:TEMP 'lc-setup.sh') -Encoding ascii
$wslScript = (wsl.exe -d $Distro -u root -- wslpath -a (Join-Path $env:TEMP 'lc-setup.sh')).Trim()
wsl.exe -d $Distro -u root -- bash "$wslScript"

# 4) หา IP ของ WSL แล้วทำ portproxy จาก IP ที่ตัวกรองยอมรับ
$wslIp = ((wsl.exe -d $Distro -u root -- hostname -I) -split '\s+' | Where-Object { $_ -match '^\d+\.\d+\.\d+\.\d+$' } | Select-Object -First 1)
Info "WSL IP = $wslIp"

$nic = (Get-NetAdapter | Where-Object { $_.Status -eq 'Up' } | Select-Object -First 1).Name
if (-not (Get-NetIPAddress -IPAddress $ServerIp -ErrorAction SilentlyContinue)) {
    New-NetIPAddress -IPAddress $ServerIp -PrefixLength 24 -InterfaceAlias $nic -SkipAsSource $true | Out-Null
    Info "เพิ่ม IP $ServerIp"
}
netsh interface portproxy delete v4tov4 listenaddress=$ServerIp listenport=$Port 2>$null | Out-Null
netsh interface portproxy add v4tov4 listenaddress=$ServerIp listenport=$Port connectaddress=$wslIp connectport=$Port
Info "portproxy: $ServerIp`:$Port -> $wslIp`:$Port"

# 5) เขียน sl.dta ฝั่งไคลเอนต์
if ($ClientRoot) {
    & (Join-Path $PSScriptRoot 'setup-client-playable.ps1') -ClientRoot $ClientRoot -ServerIp $ServerIp -Port $Port -SkipRuntime
}
Info 'เสร็จแล้ว — เปิดเกมแล้วล็อกอินด้วย test / 1234'
