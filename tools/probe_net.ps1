# ลองเปลี่ยน sl.dta ทีละที่อยู่แล้วกดเข้าสู่ระบบซ้ำในไคลเอนต์ตัวเดียว (ไม่ต้องเปิดใหม่ทุกครั้ง)
# ใช้: powershell -File tools/probe_net.ps1 -Root <game root> -Bin <Bin> -Exe <Nksp.exe>
param(
    [Parameter(Mandatory = $true)][string]$Root,
    [Parameter(Mandatory = $true)][string]$Bin,
    [Parameter(Mandatory = $true)][string]$Exe,
    [string[]]$Candidates = @('61.90.1.1', '202.183.1.1', '103.251.1.1', '10.1.90.10'),
    [int]$Port = 4001,
    [int]$WaitPerCase = 15
)

$ErrorActionPreference = 'Continue'

function Notice([string]$text) {
    $clean = $text.Replace('%', '%25').Replace("`r", ' ').Replace("`n", ' | ')
    Write-Output ("::notice::PROBE " + $clean)
}

function Write-SlDta([string]$ip, [int]$port) {
    $line = [System.Text.Encoding]::ASCII.GetBytes("FamHawaii $ip $port 1000 0")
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
    foreach ($target in @((Join-Path $Root 'sl.dta'), (Join-Path $Bin 'sl.dta'))) {
        [System.IO.File]::WriteAllBytes($target, $dta.ToArray())
    }
}

Add-Type -AssemblyName System.Windows.Forms, System.Drawing
Add-Type -TypeDefinition (Get-Content (Join-Path $PSScriptRoot 'win_input.cs') -Raw)

$proc = Start-Process $Exe -ArgumentList 'fkzktlfgod!' -WorkingDirectory $Root -PassThru
for ($i = 0; $i -lt 60; $i++) {
    Start-Sleep -Seconds 2
    $proc.Refresh()
    if ($proc.MainWindowTitle -match 'Asiasoft') { break }
}
Start-Sleep -Seconds 3
$proc.Refresh()
Notice "window title='$($proc.MainWindowTitle)' pid=$($proc.Id)"
if (!($proc.MainWindowTitle -match 'Asiasoft')) {
    Notice 'no login window - abort'
    exit 1
}

$h = $proc.MainWindowHandle
$r = [WinInput]::Rect($h).Split(',')
$left = [int]$r[0]; $top = [int]$r[1]; $right = [int]$r[2]; $bottom = [int]$r[3]
$w = $right - $left
$ht = $bottom - $top
Notice "rect=$left,$top,$right,$bottom"
$pt = { param($fx, $fy) @([int]($left + $w * $fx), [int]($top + $ht * $fy)) }
$acc = & $pt 0.50 0.655
$pw = & $pt 0.50 0.722
$btn = & $pt 0.41 0.86

$results = @()
foreach ($ip in $Candidates) {
    Write-SlDta $ip $Port
    $before = 0
    if (Test-Path 'report/listener.log') { $before = (Get-Content 'report/listener.log' -Raw) }
    [WinInput]::Focus($h)
    Start-Sleep -Milliseconds 300
    [WinInput]::Click($acc[0], $acc[1])
    Start-Sleep -Milliseconds 250
    [System.Windows.Forms.SendKeys]::SendWait('^a')
    [System.Windows.Forms.SendKeys]::SendWait('test')
    Start-Sleep -Milliseconds 200
    [WinInput]::Click($pw[0], $pw[1])
    Start-Sleep -Milliseconds 250
    [System.Windows.Forms.SendKeys]::SendWait('^a')
    [System.Windows.Forms.SendKeys]::SendWait('1234')
    Start-Sleep -Milliseconds 200
    [System.Windows.Forms.SendKeys]::SendWait('{ENTER}')
    Start-Sleep -Seconds 3
    [WinInput]::Click($btn[0], $btn[1])
    Start-Sleep -Seconds $WaitPerCase
    $bounds = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
    $bmp = New-Object System.Drawing.Bitmap $bounds.Width, $bounds.Height
    $gfx = [System.Drawing.Graphics]::FromImage($bmp)
    $gfx.CopyFromScreen($bounds.Location, [System.Drawing.Point]::Empty, $bounds.Size)
    $bmp.Save((Join-Path (Resolve-Path report).Path ("shot_" + $ip + ".png")), [System.Drawing.Imaging.ImageFormat]::Png)
    $gfx.Dispose(); $bmp.Dispose()
    $after = ''
    if (Test-Path 'report/listener.log') { $after = (Get-Content 'report/listener.log' -Raw) }
    $sniffBefore = ''
    if (Test-Path 'report/sniff.log') { $sniffBefore = (Get-Content 'report/sniff.log' -Raw) }
    $hit = ($after -ne $before) -and ($after -match 'CONNECT')
    $sniffHit = $false
    if (Test-Path 'report/sniff.log') {
        $sniffDelta = ((Get-Content 'report/sniff.log' -Raw)) -replace [regex]::Escape($sniffBefore), ''
        $sniffHit = $sniffDelta -match ('-> ' + [regex]::Escape($ip) + ':')
    }
    $proc.Refresh()
    $results += "$ip=$hit"
    Notice "case $ip connect=$hit syn=$sniffHit alive=$(!$proc.HasExited)"
    if ($hit) { Notice "FOUND $ip" ; break }
    # ปิดกล่องข้อความ error ถ้ามี
    [System.Windows.Forms.SendKeys]::SendWait('{ENTER}')
    Start-Sleep -Seconds 1
}

Notice ("summary " + ($results -join ', '))
if (Test-Path 'report/listener.log') {
    Get-Content 'report/listener.log' | ForEach-Object { Write-Host "LSN $_" }
}
if (!$proc.HasExited) { Stop-Process -Id $proc.Id -Force -ErrorAction SilentlyContinue }
