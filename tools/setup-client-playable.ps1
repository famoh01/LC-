# ตั้งค่าไคลเอนต์ Last Chaos TH 2018 ให้ต่อเซิร์ฟเวอร์ได้
# ใช้: powershell -ExecutionPolicy Bypass -File tools\setup-client-playable.ps1 -ClientRoot "C:\LastChaos\app"
param(
    [string]$ClientRoot = "",
    [string]$ServerIp = "103.4.158.227",
    [int]$Port = 50100,
    [switch]$SkipRuntime
)

$ErrorActionPreference = 'Stop'

function Info([string]$t) { Write-Host "[setup] $t" -ForegroundColor Cyan }
function Warn([string]$t) { Write-Host "[setup] $t" -ForegroundColor Yellow }

if (-not ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    Warn 'ต้องรัน PowerShell แบบ Run as Administrator'
    exit 1
}

if (-not $ClientRoot) {
    $exe = Get-ChildItem -Path $PSScriptRoot\.. -Recurse -Filter 'Nksp.exe' -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($exe) { $ClientRoot = $exe.Directory.FullName } else { Warn 'หา Nksp.exe ไม่เจอ กรุณาระบุ -ClientRoot'; exit 1 }
}
$ClientRoot = (Resolve-Path $ClientRoot).Path
$GameRoot = Split-Path $ClientRoot -Parent
Info "client = $ClientRoot"
Info "root   = $GameRoot"

# 1) VC++ 2010 runtime
if (-not $SkipRuntime) {
    $need = -not (Test-Path "$env:SystemRoot\System32\msvcr100.dll")
    if ($need) {
        Info 'ติดตั้ง VC++ 2010 runtime...'
        $tmp = Join-Path $env:TEMP 'vcredist_x86.exe'
        if (-not (Test-Path $tmp)) {
            Invoke-WebRequest -Uri 'https://download.microsoft.com/download/1/6/5/165255E7-1014-4D0A-B094-B6A430A6BFFC/vcredist_x86.exe' -OutFile $tmp -UseBasicParsing
        }
        Start-Process $tmp -ArgumentList '/q','/norestart' -Wait | Out-Null
    } else { Info 'มี VC++ 2010 runtime อยู่แล้ว' }
} else { Info 'ข้ามการติดตั้ง runtime' }

# 2) IP alias
$nic = (Get-NetAdapter | Where-Object { $_.Status -eq 'Up' } | Select-Object -First 1).Name
$existing = Get-NetIPAddress -IPAddress $ServerIp -ErrorAction SilentlyContinue
if (-not $existing) {
    Info "เพิ่ม IP $ServerIp ให้การ์ด '$nic'"
    New-NetIPAddress -IPAddress $ServerIp -PrefixLength 24 -InterfaceAlias $nic -SkipAsSource $true | Out-Null
} else { Info "มี IP $ServerIp อยู่แล้ว" }

# 3) sl.dta
function Write-SlDta([string]$path, [string]$name, [string]$ip, [int]$port) {
    $line = [System.Text.Encoding]::ASCII.GetBytes("$name $ip $port 1000 0")
    $dta = New-Object System.Collections.Generic.List[byte]
    foreach ($i in 1..6) { $dta.Add(0) }
    $dta.AddRange([BitConverter]::GetBytes([int]0))
    $dta.Add(0)
    $dta.AddRange([BitConverter]::GetBytes([int]1))
    $dta.AddRange([BitConverter]::GetBytes([int]($line.Length + 1)))
    $key = 0
    foreach ($b in $line) {
        $v = ($b + $key) -band 0xFF
        $dta.Add([byte]$v)
        $key = $v
    }
    [System.IO.File]::WriteAllBytes($path, $dta.ToArray())
    Info "เขียน $path ($($dta.Count) ไบต์)"
}
Write-SlDta (Join-Path $GameRoot 'sl.dta') 'test' $ServerIp $Port
Write-SlDta (Join-Path $ClientRoot 'sl.dta') 'test' $ServerIp $Port

# 4) hosts
$hosts = "$env:SystemRoot\System32\drivers\etc\hosts"
$name = $env:COMPUTERNAME
if (-not (Select-String -Path $hosts -Pattern "^127\.0\.0\.1\s+$name(\s|$)" -Quiet -ErrorAction SilentlyContinue)) {
    Add-Content -Path $hosts -Value "127.0.0.1 $name"
    Info "เพิ่ม hosts: 127.0.0.1 $name"
} else { Info 'มี hosts อยู่แล้ว' }

Info 'เสร็จแล้ว — เปิดเกมด้วย:'
Write-Host "  Start-Process '$ClientRoot\Nksp.exe' -ArgumentList 'fkzktlfgod!' -WorkingDirectory '$GameRoot'"
Warn 'กด «เข้าสู่ระบบ» แล้วถ้าเงียบ ให้กดซ้ำอีกรอบ (รอบแรกอาจถูกกลืนตอนโหลด)'
