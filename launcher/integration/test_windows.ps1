param([Parameter(Mandatory=$true)][string]$GameDir,
      [Parameter(Mandatory=$true)][string]$Snapshot,
      [Parameter(Mandatory=$true)][string]$ReportDir)
$ErrorActionPreference = 'Stop'
$GameDir = (Resolve-Path $GameDir).Path
$Snapshot = (Resolve-Path $Snapshot).Path
New-Item -ItemType Directory -Force $ReportDir | Out-Null
$ReportDir = (Resolve-Path $ReportDir).Path
$report = [ordered]@{ scope='Compiled client overlay only; not a full client or login test'; https='not tested'; launcher='not tested'; repair='not tested'; game='not tested'; gameUi=@(); ui=@(); errors=@() }
function Save-Report { $report | ConvertTo-Json -Depth 6 | Set-Content (Join-Path $ReportDir 'result.json') -Encoding utf8 }
Save-Report
$server = $null; $app = $null; $cert = $null; $rootStore = $null
try {
  # Self-signed localhost certificate is trusted only in this disposable CI runner's machine store.
  $rsa = [System.Security.Cryptography.RSA]::Create(2048)
  $req = [System.Security.Cryptography.X509Certificates.CertificateRequest]::new('CN=localhost', $rsa, [System.Security.Cryptography.HashAlgorithmName]::SHA256, [System.Security.Cryptography.RSASignaturePadding]::Pkcs1)
  $san = [System.Security.Cryptography.X509Certificates.SubjectAlternativeNameBuilder]::new()
  $san.AddDnsName('localhost'); $san.AddIpAddress([System.Net.IPAddress]::Loopback); $req.CertificateExtensions.Add($san.Build())
  $req.CertificateExtensions.Add([System.Security.Cryptography.X509Certificates.X509BasicConstraintsExtension]::new($true,$false,0,$true))
  $cert = $req.CreateSelfSigned([DateTimeOffset]::UtcNow.AddMinutes(-5), [DateTimeOffset]::UtcNow.AddHours(2))
  $certPem = $cert.ExportCertificatePem(); $keyPem = $rsa.ExportPkcs8PrivateKeyPem()
  $certFile = Join-Path $ReportDir 'test-cert.pem'; $keyFile = Join-Path $env:RUNNER_TEMP 'fam-ci-key.pem'
  [System.IO.File]::WriteAllText($certFile, $certPem); [System.IO.File]::WriteAllText($keyFile, $keyPem)
  $derFile = Join-Path $ReportDir 'test-cert.cer'
  [IO.File]::WriteAllBytes($derFile, $cert.Export([System.Security.Cryptography.X509Certificates.X509ContentType]::Cert))
  $cert.Thumbprint | Set-Content (Join-Path $ReportDir 'test-cert-thumbprint.txt')
  $report.https='Adding temporary test certificate to runner trust store'
  Save-Report
  $add = Start-Process certutil -ArgumentList @('-f','-addstore','Root',('"'+$derFile+'"')) -PassThru -WindowStyle Hidden -RedirectStandardOutput (Join-Path $ReportDir 'certutil-out.txt') -RedirectStandardError (Join-Path $ReportDir 'certutil-err.txt')
  if (-not $add.WaitForExit(15000)) { $add.Kill(); throw 'Installing test certificate timed out' }
  if ($add.ExitCode -ne 0) { throw "Installing test certificate failed: $($add.ExitCode); $(Get-Content (Join-Path $ReportDir 'certutil-out.txt') -Raw)" }
  $report.https='Certificate installed; starting local HTTPS'
  Save-Report
  $port=18443
  $server = Start-Process python -ArgumentList @('launcher/integration/https_server.py',('"'+$Snapshot+'"'),('"'+$certFile+'"'),('"'+$keyFile+'"'),$port) -PassThru -RedirectStandardOutput (Join-Path $ReportDir 'server-out.txt') -RedirectStandardError (Join-Path $ReportDir 'server-err.txt')
  $url = "https://127.0.0.1:$port/manifest.json"
  Start-Sleep -Seconds 2
  $conn = @(Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue)
  $serverCommand = (Get-CimInstance Win32_Process -Filter "ProcessId=$($server.Id)" -ErrorAction SilentlyContinue).CommandLine
  $report.https = "Server started; listeners=$($conn.Count); command=$serverCommand"
  Save-Report
  $reachable = $false; $lastHttpError = ''
  for ($i=0; $i -lt 3; $i++) {
    try { $res = Invoke-WebRequest $url -TimeoutSec 8 -NoProxy; if ($res.StatusCode -eq 200) { $reachable=$true; break } } catch { $lastHttpError = $_.Exception.ToString(); Start-Sleep -Seconds 1 }
  }
  if (-not $reachable) { $server.Refresh(); $serverError = Get-Content (Join-Path $ReportDir 'server-err.txt') -Raw -ErrorAction SilentlyContinue; throw "Local HTTPS fixture did not start or certificate was not trusted. serverExited=$($server.HasExited); listeners=$($conn.Count); serverCommand=$serverCommand; serverError=$serverError; clientError=$lastHttpError" }
  $report.https='PASS (loopback with temporary certificate)'
  Save-Report
  $config = @{ manifestUrl=$url; gameExecutable='Bin/Nksp.exe'; gameArguments=@('fkzktlfgod!') } | ConvertTo-Json
  [IO.File]::WriteAllText((Join-Path $GameDir 'launcher.json'), $config, [Text.UTF8Encoding]::new($false))
  $engine = Join-Path $GameDir 'Bin/Engine.dll'
  $before = (Get-FileHash $engine -Algorithm SHA256).Hash
  Remove-Item $engine -Force
  $app = Start-Process (Join-Path $GameDir 'FamLauncher.exe') -WorkingDirectory $GameDir -PassThru
  $report.launcher="Process started: PID $($app.Id); waiting for UI"
  Save-Report
  Add-Type -AssemblyName UIAutomationClient
  Add-Type -AssemblyName UIAutomationTypes
  $report.launcher='Process started; initializing Windows UI Automation'
  Save-Report
  $root = [System.Windows.Automation.AutomationElement]::RootElement
  $condition = [System.Windows.Automation.PropertyCondition]::new([System.Windows.Automation.AutomationElement]::ProcessIdProperty, $app.Id)
  $window = $null; $play = $null
  for ($i=0; $i -lt 90; $i++) {
    Start-Sleep -Seconds 1
    $app.Refresh(); if ($app.HasExited) { throw "Launcher exited with $($app.ExitCode)" }
    $window = $root.FindFirst([System.Windows.Automation.TreeScope]::Children, $condition)
    if ($null -eq $window) { continue }
    $all = $window.FindAll([System.Windows.Automation.TreeScope]::Descendants,[System.Windows.Automation.Condition]::TrueCondition)
    $report.ui = @($all | ForEach-Object { "$($_.Current.ControlType.ProgrammaticName):$($_.Current.Name):enabled=$($_.Current.IsEnabled)" })
    foreach ($element in $all) {
      if ($element.Current.ControlType -eq [System.Windows.Automation.ControlType]::Button -and $element.Current.Name -eq 'เริ่มเกม') { $play = $element; break }
    }
    if ($null -ne $play -and $play.Current.IsEnabled) { break }
  }
  if ($null -eq $window) { throw 'Launcher window not available through UI Automation on CI desktop' }
  $report.launcher='PASS (process and UI window observed)'
  Save-Report
  if ((Test-Path $engine) -and (Get-FileHash $engine -Algorithm SHA256).Hash -eq $before) { $report.repair='PASS (real compiled Engine.dll restored over HTTPS)' }
  else { throw 'Engine.dll was not restored with expected hash' }
  Save-Report
  if ($null -eq $play -or -not $play.Current.IsEnabled) { throw 'Play button was not enabled after patch check' }
  $startTime = Get-Date
  $invoke = $play.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern)
  $invoke.Invoke()
  $observed = $false
  for ($i=0; $i -lt 100; $i++) {
    $found = @(Get-Process Nksp -ErrorAction SilentlyContinue)
    if ($found.Count -gt 0) { $observed=$true; $report.game="Nksp process observed after clicking Play: PID $($found[0].Id); game/login not established"; break }
    Start-Sleep -Milliseconds 100
  }
  if (-not $observed) { $report.game='No child process observed within 10 seconds; may have exited too quickly or failed to start' }
  Start-Sleep -Seconds 5
  if ($observed) {
    try {
      $gameCondition=[System.Windows.Automation.PropertyCondition]::new([System.Windows.Automation.AutomationElement]::ProcessIdProperty, [int]$found[0].Id)
      $gameWindows=$root.FindAll([System.Windows.Automation.TreeScope]::Children,$gameCondition)
      foreach ($gw in $gameWindows) {
        $report.gameUi += "Window: $($gw.Current.Name)"
        $children=$gw.FindAll([System.Windows.Automation.TreeScope]::Descendants,[System.Windows.Automation.Condition]::TrueCondition)
        foreach ($child in $children) { if ($child.Current.Name) { $report.gameUi += "$($child.Current.ControlType.ProgrammaticName): $($child.Current.Name)" } }
      }
    } catch { $report.gameUi += "Could not inspect game UI: $($_.Exception.Message)" }
    if ($report.gameUi -match 'Fatal Error|Failed to load CWebPage.dll|could not be run itself') {
      $report.errors += 'Game displayed a startup error; the process being alive is not success.'
    }
    Save-Report
  }
  try { Get-WinEvent -FilterHashtable @{LogName='Application'; StartTime=$startTime; Id=1000,1001,1002} -ErrorAction Stop | Select-Object -First 10 TimeCreated,Id,Message | Out-String -Width 250 | Set-Content (Join-Path $ReportDir 'application-events.txt') -Encoding utf8 } catch { 'No application event records found' | Set-Content (Join-Path $ReportDir 'application-events.txt') }
} catch {
  $report.errors += $_.Exception.ToString()
} finally {
  Get-Process Nksp -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
  if ($app -and -not $app.HasExited) { Stop-Process -Id $app.Id -Force -ErrorAction SilentlyContinue }
  if ($server -and -not $server.HasExited) { Stop-Process -Id $server.Id -Force -ErrorAction SilentlyContinue }
  if ($cert) { & certutil -f -delstore Root $cert.Thumbprint | Out-Null }
  if ($keyFile -and (Test-Path $keyFile)) { Remove-Item $keyFile -Force }
  # Do not ship a loopback test URL or certificate to users.
  Copy-Item launcher/integration/launcher-overlay.json (Join-Path $GameDir 'launcher.json') -Force
  Save-Report
  $report | ConvertTo-Json -Depth 6 | Write-Output
}
if ($report.errors.Count -gt 0 -or $report.repair -notlike 'PASS*' -or $report.game -notlike 'Nksp process observed*') { exit 1 }
