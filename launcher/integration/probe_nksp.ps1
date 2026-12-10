param([Parameter(Mandatory=$true)][string]$GameDir,
      [Parameter(Mandatory=$true)][string]$ReportDir)
$ErrorActionPreference='Stop'
$GameDir=(Resolve-Path $GameDir).Path
$ReportDir=(Resolve-Path $ReportDir).Path
$exe=Join-Path $GameDir 'Bin/Nksp.exe'
$report=[ordered]@{scope='Direct process probe only: no complete assets or server'; started=$false; observed='not started'; exitCode=$null; mainWindowTitle=$null; responding=$null; logFiles=@(); error=$null}
$p=$null
try {
  $p=Start-Process $exe -ArgumentList 'fkzktlfgod!' -WorkingDirectory (Join-Path $GameDir 'Bin') -PassThru
  $report.started=$true
  Start-Sleep -Seconds 15
  $p.Refresh()
  if (-not $p.HasExited) { $report.mainWindowTitle=$p.MainWindowTitle; $report.responding=$p.Responding }
  if ($p.HasExited) { $report.observed='exited within 15 seconds'; $report.exitCode=$p.ExitCode }
  else { $report.observed='still running after 15 seconds; not proof of a visible game or successful login' }
  $report.logFiles=@(Get-ChildItem $GameDir -Recurse -File -Include '*.log','*.err' | Select-Object -ExpandProperty FullName)
  foreach ($file in $report.logFiles) { Get-Content $file -Tail 80 -ErrorAction SilentlyContinue | Set-Content (Join-Path $ReportDir ('game-'+[IO.Path]::GetFileName($file))) -Encoding utf8 }
} catch { $report.error=$_.Exception.ToString() }
finally {
  if ($p -and !$p.HasExited) { Stop-Process -Id $p.Id -Force -ErrorAction SilentlyContinue }
  $report | ConvertTo-Json -Depth 5 | Set-Content (Join-Path $ReportDir 'nksp-probe.json') -Encoding utf8
  $report | ConvertTo-Json -Depth 5 | Write-Output
  Write-Output "::notice::Direct Nksp probe: started=$($report.started), result=$($report.observed), exit=$($report.exitCode), window=$($report.mainWindowTitle), responding=$($report.responding), error=$($report.error)"
}
