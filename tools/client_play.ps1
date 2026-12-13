$ErrorActionPreference = 'Stop'
try { $PSNativeCommandUseErrorActionPreference = $false } catch { }
Start-Transcript -Path report/live.log -Force | Out-Null
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
Add-Type -TypeDefinition (Get-Content tools/win_input.cs -Raw)
Add-Type -TypeDefinition @"
using System;
using System.Text;
using System.Collections.Generic;
using System.Runtime.InteropServices;
public class WinEnum {
  public delegate bool EnumProc(IntPtr hWnd, IntPtr lParam);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc cb, IntPtr p);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll", CharSet=CharSet.Auto)] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll", CharSet=CharSet.Auto)] public static extern int GetClassName(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
  [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
  [StructLayout(LayoutKind.Sequential)] public struct RECT { public int Left, Top, Right, Bottom; }
  [DllImport("user32.dll")] public static extern bool BringWindowToTop(IntPtr h);
  [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr after, int x, int y, int cx, int cy, uint flags);
  [DllImport("user32.dll")] public static extern bool AttachThreadInput(uint attach, uint attachTo, bool fAttach);
  [DllImport("kernel32.dll")] public static extern uint GetCurrentThreadId();
  [DllImport("user32.dll")] public static extern void keybd_event(byte vk, byte scan, uint flags, IntPtr extra);
  public static string Force(IntPtr h) {
    uint pid; uint tid = GetWindowThreadProcessId(h, out pid);
    uint cur = GetCurrentThreadId();
    bool attached = AttachThreadInput(cur, tid, true);
    ShowWindow(h, 9);
    BringWindowToTop(h);
    bool ok = SetForegroundWindow(h);
    AttachThreadInput(cur, tid, false);
    if (GetForegroundWindow() == h) return "attached=" + attached + " ok=" + ok + " stage=bring";
    keybd_event(0x12, 0, 0, IntPtr.Zero);
    keybd_event(0x12, 0, 2, IntPtr.Zero);
    SetForegroundWindow(h);
    if (GetForegroundWindow() == h) return "attached=" + attached + " ok=" + ok + " stage=alt";
    SetWindowPos(h, (IntPtr)(-1), 0, 0, 0, 0, 0x0003);
    SetWindowPos(h, (IntPtr)(-2), 0, 0, 0, 0, 0x0003);
    BringWindowToTop(h); SetForegroundWindow(h);
    return "attached=" + attached + " ok=" + ok + " stage=topmost fg=" + GetForegroundWindow().ToInt64();
  }
  public static string Info(IntPtr h) {
    uint pid; GetWindowThreadProcessId(h, out pid);
    StringBuilder t = new StringBuilder(512); GetWindowText(h, t, 512);
    StringBuilder c = new StringBuilder(256); GetClassName(h, c, 256);
    RECT r; GetWindowRect(h, out r);
    return h.ToInt64().ToString() + "|pid=" + pid + "|class=" + c.ToString() + "|title='" + t.ToString() + "'|" + (r.Right - r.Left) + "x" + (r.Bottom - r.Top);
  }
  public static List<string> All() {
    List<string> o = new List<string>();
    EnumWindows(delegate(IntPtr h, IntPtr l) {
      uint pid; GetWindowThreadProcessId(h, out pid);
      StringBuilder t = new StringBuilder(512); GetWindowText(h, t, 512);
      StringBuilder c = new StringBuilder(256); GetClassName(h, c, 256);
      RECT r; GetWindowRect(h, out r);
      o.Add(h.ToInt64().ToString() + "|" + pid + "|" + IsWindowVisible(h).ToString() + "|" +
            (r.Right - r.Left) + "x" + (r.Bottom - r.Top) + "|" + c.ToString() + "|" + t.ToString());
      return true;
    }, IntPtr.Zero);
    return o;
  }
}
"@

function Shot([string]$name, [int]$left, [int]$top, [int]$w, [int]$ht) {
  if ($w -le 0 -or $ht -le 0) { Write-Host "shot $name skipped: window size ${w}x${ht}"; return }
  try {
    $bmp = New-Object System.Drawing.Bitmap($w, $ht)
    $g = [System.Drawing.Graphics]::FromImage($bmp)
    $g.CopyFromScreen($left, $top, 0, 0, $bmp.Size)
    $nh = [int](1100 * $ht / $w)
    $small = New-Object System.Drawing.Bitmap($bmp, 1100, $nh)
    $small.Save((Join-Path (Get-Location) "report/$name.jpg"), [System.Drawing.Imaging.ImageFormat]::Jpeg)
    $small.Dispose(); $bmp.Dispose(); $g.Dispose()
    Write-Host "shot $name saved ${w}x${ht}"
  } catch { Write-Host "shot $name failed: $($_.Exception.Message)" }
}

try { git config user.email 'ci@users.noreply.github.com'; git config user.name 'ci-observer' } catch { }
function Note([string]$m) {
  $line = "$(Get-Date -Format 'HH:mm:ss') $m"
  Write-Host "NOTE $line"
  try { Add-Content -Path report/progress.txt -Value $line -Encoding utf8 } catch { }
  try {
    Copy-Item report/progress.txt "diag/progress-$env:GITHUB_RUN_ID.txt" -Force
    git add -f "diag/progress-$env:GITHUB_RUN_ID.txt" 2>$null | Out-Null
    git commit -q -m "chore(diag): progress [skip ci]" 2>$null | Out-Null
    git reset -q 2>$null | Out-Null
    git pull --rebase -q origin arena/8225a827-lc 2>$null | Out-Null
    git push -q origin HEAD:arena/8225a827-lc 2>$null | Out-Null
  } catch { }
}

function Try-Step([string]$name, [string]$body, [int]$secs) {
  Note "$name start"
  $j = Start-Job -ScriptBlock ([scriptblock]::Create($body))
  $done = Wait-Job $j -Timeout $secs
  $out = ''
  if ($done) { $out = ((Receive-Job $j 2>&1) | Out-String).Trim() } else { Stop-Job $j -Force -ErrorAction SilentlyContinue; $out = 'TIMEOUT' }
  Remove-Job $j -Force -ErrorAction SilentlyContinue
  $short = ($out -replace "(`r)?`n", ' | ')
  if ($short.Length -gt 300) { $short = $short.Substring(0, 300) }
  Note "$name done: $short"
  return $out
}

function Flat([string]$x) { if ($null -eq $x) { return '' }; return ($x -replace "(`r)?`n", ' ').Trim() }

function Run-Exe([string]$exe, [string]$cmdline, [int]$secs) {
  # run through a generated .cmd with -WindowStyle Hidden: the child inherits none of this
  # process's pipes, so a child that never returns cannot hold the step open
  $o = 'C:\exe.out'; $e2 = 'C:\exe.err'; $bat = 'C:\exe_run.cmd'
  try {
    foreach ($f in @($o, $e2)) { if (Test-Path $f) { Remove-Item $f -Force -ErrorAction SilentlyContinue } }
    $body = "@echo off`r`n" + $exe + ' ' + $cmdline + ' > ' + $o + ' 2> ' + $e2 + " < NUL`r`nexit /b %errorlevel%`r`n"
    Set-Content -Path $bat -Value $body -Encoding ascii
    $p = Start-Process -FilePath $bat -WindowStyle Hidden -PassThru
    $deadline = (Get-Date).AddSeconds($secs)
    while (-not $p.HasExited -and (Get-Date) -lt $deadline) { Start-Sleep -Milliseconds 300 }
    if (-not $p.HasExited) {
      try { & taskkill.exe /f /t /pid $p.Id 2>&1 | Out-Null } catch { }
      $res = 'TIMEOUT'
    } else {
      $res = 'exit=' + $p.ExitCode
    }
    if (Test-Path $o) { $res += "`n" + (Get-Content $o -Raw) }
    if (Test-Path $e2) { $res += "`n" + (Get-Content $e2 -Raw) }
    return $res
  } catch { return ('error: ' + $_.Exception.Message) }
}

$pre = @()
$addr = (Get-Content report/tunnel.txt -Raw).Trim()
$hostName, $tcpPort = $addr -split ':'
$serverIp = [System.Net.Dns]::GetHostAddresses($hostName)[0].IPAddressToString
$pre += "tunnel $addr -> ${serverIp}:$tcpPort"
Write-Host $pre[-1]
$runId = "$env:GITHUB_RUN_ID"
Note "gateB: tunnel=$addr resolved=${serverIp}:$tcpPort"

function Gate-Fail([string]$why) {
  "GATE_FAILED: $why" | Out-File report/preflight.txt -Append -Encoding utf8
  Note "gate failed: $why"
  Write-Host "::error title=gate::$why - no client start, no login click"
  Stop-Transcript | Out-Null
  exit 1
}

# ---- Gate A: the server job must prove LoginServer's own DB session is lc_auth ----
$dbGate = $null
for ($i = 0; $i -lt 60; $i++) {
  git fetch -q origin 2>$null
  $t = git show "origin/arena/8225a827-lc:diag/db-gate-$runId.txt" 2>$null
  if ($t) { $dbGate = ($t -join "`n"); break }
  Start-Sleep -Seconds 10
}
if (-not $dbGate) { Gate-Fail "no db-gate file for run $runId" }
$dbGate | Out-File report/preflight.txt -Append -Encoding utf8
Write-Host $dbGate
if ($dbGate -notmatch 'aligned=yes') { Gate-Fail "LoginServer's live DB session is not lc_auth" }
Note "gateA: db alignment proven"

# ---- Gate B: allowlisted alias + port mapping for this run only; all-or-nothing ----
$game0 = Get-ChildItem -Path . -Recurse -Filter 'Nksp.exe' -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $game0) { Gate-Fail 'Nksp.exe not found in the downloaded client' }
$bin = $game0.Directory.FullName
$root = Split-Path $bin -Parent
$aliasIp = '10.1.90.5'
$aliasTarget = "${aliasIp}:$tcpPort"
# bind the allowlisted address on the loopback pseudo-interface: no DHCP interface is touched,
# no route to the real network changes, and the listener can stay bound to the alias alone
$nicName = 'Ethernet'
$loName = 'Loopback Pseudo-Interface 1'
try {
  $ni = [System.Net.NetworkInformation.NetworkInterface]::GetAllNetworkInterfaces() | Where-Object { $_.OperationalStatus -eq 'Up' -and $_.NetworkInterfaceType -ne 'Loopback' } | Select-Object -First 1
  if ($ni) { $nicName = $ni.Name }
  $lo = [System.Net.NetworkInformation.NetworkInterface]::GetAllNetworkInterfaces() | Where-Object { $_.NetworkInterfaceType -eq 'Loopback' } | Select-Object -First 1
  if ($lo) { $loName = $lo.Name }
} catch { }
Note "gateB: nic=$nicName bind=$loName alias=$aliasIp target=$aliasTarget"

$addrsBefore = Run-Exe 'netsh.exe' ("interface ipv4 show addresses `"$loName`"") 60
$addrsBefore | Out-File report/preflight.txt -Append -Encoding utf8
Note ("gateB: loopback before -> " + (Flat $addrsBefore))
if ($addrsBefore -match [regex]::Escape($aliasIp)) { Gate-Fail "$aliasIp is already assigned on this runner" }
$nicAddrs = Run-Exe 'netsh.exe' ("interface ipv4 show addresses `"$nicName`"") 60
$nicAddrs | Out-File report/preflight.txt -Append -Encoding utf8
Note ("gateB: nic before -> " + (Flat $nicAddrs))
if ($nicAddrs -match [regex]::Escape($aliasIp)) { Gate-Fail "$aliasIp is already assigned on the physical adapter" }

$routeBefore = Run-Exe 'route.exe' 'print -4' 60
$defBefore = ((($routeBefore -split "(`r)?`n") | Where-Object { $_ -match '^\s*0\.0\.0\.0\s' } | ForEach-Object { ($_ -replace '\s+', ' ').Trim() }) -join ' ; ')
"default route before: $defBefore" | Out-File report/preflight.txt -Append -Encoding utf8
Note "gateB: default route before -> $defBefore"
if (-not $defBefore) { Gate-Fail 'could not read the default route before adding the alias' }

# answer any netsh confirmation until EOF; nothing waits on stdin
if (-not (Test-Path 'C:\nul_in.txt') -or ((Get-Item 'C:\nul_in.txt').Length -lt 40)) {
  Set-Content -Path 'C:\nul_in.txt' -Value ((1..20 | ForEach-Object { 'Yes' }) -join "`r`n") -Encoding ascii
}
$aliasRes = Run-Exe 'netsh.exe' ("interface ipv4 add address `"$loName`" $aliasIp 255.255.255.255") 60
"alias add: $aliasRes" | Out-File report/preflight.txt -Append -Encoding utf8
Note ("gateB: alias add -> " + (Flat $aliasRes))

# netsh can keep the console on a DHCP interface; the gate is the observable address, polled briefly
$aliasVisible = $false
$addrsAfter = ''
$aw = 0
for ($aw = 1; $aw -le 6; $aw++) {
  $addrsAfter = Run-Exe 'netsh.exe' ("interface ipv4 show addresses `"$loName`"") 45
  if ($addrsAfter -match [regex]::Escape($aliasIp)) { $aliasVisible = $true; break }
  Start-Sleep -Seconds 5
}
Note ("gateB: alias visible=$aliasVisible after $aw checks")
if (-not $aliasVisible) { Gate-Fail ("could not bind " + $aliasIp + "/32 on " + $loName + " (netsh: " + (Flat $aliasRes) + ")") }
$addrsAfter | Out-File report/preflight.txt -Append -Encoding utf8
Note ("gateB: addrs after -> " + (Flat $addrsAfter))

$routeAfter = Run-Exe 'route.exe' 'print -4' 60
$defAfter = ((($routeAfter -split "(`r)?`n") | Where-Object { $_ -match '^\s*0\.0\.0\.0\s' } | ForEach-Object { ($_ -replace '\s+', ' ').Trim() }) -join ' ; ')
"default route after: $defAfter" | Out-File report/preflight.txt -Append -Encoding utf8
Note "gateB: default route after -> $defAfter"
if ($defAfter -ne $defBefore) { Gate-Fail 'the default route changed while adding the alias' }
$nicAddrs2 = Run-Exe 'netsh.exe' ("interface ipv4 show addresses `"$nicName`"") 60
Note ("gateB: nic after -> " + (Flat $nicAddrs2))
if ($nicAddrs2 -match [regex]::Escape($aliasIp)) { Gate-Fail 'the alias landed on the physical adapter' }

$svc = Run-Exe 'sc.exe' 'start iphlpsvc' 60
Note ("gateB: iphlpsvc -> " + (Flat $svc))
$ppd = Run-Exe 'netsh.exe' ("interface portproxy delete v4tov4 listenaddress=$aliasIp listenport=$tcpPort") 45
Note ("gateB: portproxy delete -> " + (Flat $ppd))
$ppa = Run-Exe 'netsh.exe' ("interface portproxy add v4tov4 listenaddress=$aliasIp listenport=$tcpPort connectaddress=$serverIp connectport=$tcpPort") 45
Note ("gateB: portproxy add -> " + (Flat $ppa))
$pp = Run-Exe 'netsh.exe' 'interface portproxy show v4tov4' 45
Note ("gateB: portproxy show -> " + (Flat $pp))
$pp | Out-File report/preflight.txt -Append -Encoding utf8
if ($pp -notmatch [regex]::Escape($aliasIp)) { Gate-Fail "no portproxy listener on $aliasIp" }
if ($pp -notmatch [regex]::Escape($serverIp)) { Gate-Fail 'portproxy does not point at the current tunnel IP' }
if ((($pp -split "(`r)?`n") | Where-Object { $_ -match '^\s*0\.0\.0\.0\s' })) { Gate-Fail 'a wildcard portproxy listener exists' }
Note "gateB: mapping ok ${aliasIp}:$tcpPort -> ${serverIp}:$tcpPort"

# ---- every server-list file the client can read must point at the alias, this run's port ----
$line = [System.Text.Encoding]::ASCII.GetBytes("test $aliasIp $tcpPort 1000 0")
$dta = New-Object System.Collections.Generic.List[byte]
foreach ($i in 1..6) { $dta.Add(0) }
$dta.AddRange([BitConverter]::GetBytes([int]0)); $dta.Add(0)
$dta.AddRange([BitConverter]::GetBytes([int]1)); $dta.AddRange([BitConverter]::GetBytes([int]($line.Length + 1)))
$key = 0
foreach ($b in $line) { $v = ($b + $key) -band 0xFF; $dta.Add([byte]$v); $key = $v }
$names = @('sl.dta', 'sl_Euro.dta', 'sl2.dta')
foreach ($t in @($root, $bin)) {
  foreach ($n in $names) { [System.IO.File]::WriteAllBytes((Join-Path $t $n), $dta.ToArray()) }
  [System.IO.File]::WriteAllText((Join-Path $t 'sl_d.dta'), "0")
}
$dtaOk = 0; $dtaBad = @()
foreach ($t in @($root, $bin)) {
  foreach ($n in $names) {
    $p2 = Join-Path $t $n
    if (-not (Test-Path $p2)) { $dtaBad += "$t `$n missing"; continue }
    $sb = [System.IO.File]::ReadAllBytes($p2)
    $dlen = [BitConverter]::ToInt32($sb, 15)
    $k2 = 0; $txt = ''
    for ($i = 19; $i -lt (19 + $dlen - 1); $i++) { $v = ($sb[$i] - $k2) -band 0xFF; $k2 = $sb[$i]; $txt += [char]$v }
    $parts = $txt.Trim() -split '\s+'
    $tg = "$($parts[1]):$($parts[2])"
    "dta $t\$n -> $tg" | Out-File report/preflight.txt -Append -Encoding utf8
    if ($tg -eq $aliasTarget) { $dtaOk++ } else { $dtaBad += "$t $n=$tg" }
  }
}
Note "gateB: dta verified $dtaOk/6 -> $aliasTarget"
if ($dtaOk -ne 6) { Gate-Fail ("server list files do not all point at " + $aliasTarget + " (" + ($dtaBad -join '; ') + ")") }
$dtaExpect = $aliasTarget

# ---- health probe: one TCP connect to the allowlisted alias, zero application bytes ----
$probeOk = $false
try {
  $pc = New-Object System.Net.Sockets.TcpClient
  $iar = $pc.BeginConnect($aliasIp, [int]$tcpPort, $null, $null)
  $okc = $iar.AsyncWaitHandle.WaitOne(10000)
  if ($okc) { $pc.EndConnect($iar); $probeOk = $true }
  Start-Sleep -Milliseconds 500
  $pc.Close()
} catch { $probeOk = $false }
"probe connect ok=$probeOk to $aliasTarget (0 application bytes sent)" | Out-File report/preflight.txt -Append -Encoding utf8
Write-Host "probe connect ok=$probeOk to $aliasTarget"
Note "gateB: probe to $aliasTarget ok=$probeOk"
if (-not $probeOk) { Gate-Fail "probe to $aliasTarget did not connect" }

# ---- ask the server job to confirm the probe reached the proxy ----
$runId = "$env:GITHUB_RUN_ID"
git config user.email 'ci@users.noreply.github.com'
git config user.name 'ci-observer'
try { git fetch -q origin 2>&1 | Out-Null } catch { }
try { git reset -q --hard origin/arena/8225a827-lc 2>&1 | Out-Null } catch { }
New-Item -ItemType Directory -Force diag | Out-Null
"probe run=$runId ts=$(Get-Date -Format o)" | Out-File "diag/probe-$runId.txt" -Encoding ascii
try { git add -f "diag/probe-$runId.txt" 2>&1 | Out-Null } catch { }
try { git commit -m "chore(diag): probe sent [skip ci]" 2>&1 | Out-Null } catch { }
for ($p = 1; $p -le 3; $p++) {
  try { git pull --rebase origin arena/8225a827-lc 2>&1 | Out-Null } catch { }
  git push origin HEAD:arena/8225a827-lc 2>&1 | Out-Null
  if ($LASTEXITCODE -eq 0) { break }
  Start-Sleep -Seconds 3
}
Write-Host "probe marker pushed (exit=$LASTEXITCODE)"

$ackText = $null
for ($i = 0; $i -lt 18; $i++) {
  Start-Sleep -Seconds 10
  git fetch -q origin 2>$null
  $t = git show "origin/arena/8225a827-lc:diag/probe-ack-$runId.txt" 2>$null
  if ($t) { $ackText = ($t -join "`n"); break }
}
if (-not $ackText) {
  "PROBE_RESULT=FAIL (no ack from the server job within 180s)" | Out-File report/preflight.txt -Append -Encoding utf8
  echo "::error title=tunnel::no probe ack; no login attempt"
  Stop-Transcript | Out-Null
  exit 1
}
$ackText | Out-File report/preflight.txt -Append -Encoding utf8
Write-Host $ackText
$accN = 0; $baseN = 0; $failN = 0
if ($ackText -match 'accepted=(\d+)') { $accN = [int]$Matches[1] }
if ($ackText -match 'baseline=(\d+)') { $baseN = [int]$Matches[1] }
if ($ackText -match 'target_connect_failed=(\d+)') { $failN = [int]$Matches[1] }
"PROBE_RESULT accepted=$accN baseline=$baseN target_connect_failed=$failN" | Out-File report/preflight.txt -Append -Encoding utf8
if ($accN -le $baseN -or $failN -gt 0) {
  "the probe never reached the proxy/backend; stopping before any login input" | Out-File report/preflight.txt -Append -Encoding utf8
  echo "::error title=tunnel::probe did not reach the proxy; no login attempt"
  Stop-Transcript | Out-Null
  exit 1
}
Write-Host "PROBE PASSED accepted=$accN baseline=$baseN"


# ---- launch candidates, pick the first that really shows a usable window ----
$cands = @()
foreach ($n in @('Nksp.exe','Nksp_official.exe')) {
  $f = Get-ChildItem -Path $root -Recurse -Filter $n -ErrorAction SilentlyContinue | Select-Object -First 1
  if ($f) { $cands += $f }
}
if ($cands.Count -eq 0) { throw 'no Nksp executable to launch' }
$pre += "candidates: " + (($cands | ForEach-Object { $_.FullName + " (" + $_.Length + " B)" }) -join ' ; ')

$pick = $null; $pickProc = $null
foreach ($cand in $cands) {
  Write-Host "=== trying $($cand.FullName)"
  $proc = Start-Process $cand.FullName -ArgumentList 'fkzktlfgod!' -WorkingDirectory $root -PassThru
  $deadline = (Get-Date).AddSeconds(60)
  $found = $null
  while ((Get-Date) -lt $deadline) {
    Start-Sleep -Seconds 2
    $proc.Refresh()
    if ($proc.HasExited) { Write-Host "  process exited with code $($proc.ExitCode)"; break }
    $pids = @($proc.Id)
    foreach ($cp in (Get-CimInstance Win32_Process -Filter "ParentProcessId=$($proc.Id)" -ErrorAction SilentlyContinue)) { $pids += $cp.ProcessId }
    $wins = [WinEnum]::All() | ForEach-Object {
      $p = $_ -split '\|'
      [pscustomobject]@{ H=[int64]$p[0]; Pid=[int]$p[1]; Vis=[bool]::Parse($p[2]); W=[int]($p[3] -split 'x')[0]; Hh=[int]($p[3] -split 'x')[1]; Cls=$p[4]; Title=$p[5] }
    } | Where-Object { $pids -contains $_.Pid -and $_.Vis -and $_.W -ge 640 -and $_.Hh -ge 480 }
    if ($wins) { $found = ($wins | Sort-Object -Property W -Descending | Select-Object -First 1); break }
  }
  if ($found) {
    $pick = $found; $pickProc = $proc
    Write-Host "  picked hwnd=$($found.H) pid=$($found.Pid) class=$($found.Cls) rect=$($found.W)x$($found.Hh)"
    break
  }
  Write-Host "  no usable window from $($cand.Name) within 60s"
  if (-not $proc.HasExited) { Stop-Process -Id $proc.Id -Force -ErrorAction SilentlyContinue }
}

if (-not $pick) {
  $pre += "PREFLIGHT_RESULT=FAIL (no visible window >=640x480 from any candidate within 60s each)"
  $pre | Out-File report/preflight.txt -Encoding utf8
  "== all visible top-level windows at failure ==" | Out-File report/preflight.txt -Append -Encoding utf8
  [WinEnum]::All() | Where-Object { ($_ -split '\|')[2] -eq 'True' } | Out-File report/preflight.txt -Append -Encoding utf8
  Get-Content report/preflight.txt | Write-Host
  echo "::error title=preflight::no usable client window; input was NOT sent"
  Stop-Transcript | Out-Null
  exit 1
}

$pre += "PREFLIGHT_RESULT=OK hwnd=$($pick.H) pid=$($pick.Pid) class=$($pick.Cls) title='$($pick.Title)' rect=$($pick.W)x$($pick.Hh)"
$pre | Out-File report/preflight.txt -Encoding utf8
$r0 = [WinInput]::Rect([IntPtr]$pick.H).Split(',')
$left0 = [int]$r0[0]; $top0 = [int]$r0[1]; $right0 = [int]$r0[2]; $bottom0 = [int]$r0[3]
$w0 = $right0 - $left0; $ht0 = $bottom0 - $top0

# ---- force foreground and verify ----
$fgHwnd = [WinEnum]::GetForegroundWindow()
$fg = $fgHwnd.ToInt64()
"initial foreground: " + [WinEnum]::Info($fgHwnd) | Out-File report/preflight.txt -Append -Encoding utf8
Write-Host ("initial foreground: " + [WinEnum]::Info($fgHwnd))

if ($fg -eq $pick.H) {
  "client already owns the foreground - no forcing needed" | Out-File report/preflight.txt -Append -Encoding utf8
  Write-Host "client already owns the foreground - no forcing needed"
} else {
  $res = [WinEnum]::Force([IntPtr]$pick.H)
  Start-Sleep -Seconds 2
  $fgHwnd = [WinEnum]::GetForegroundWindow()
  $fg = $fgHwnd.ToInt64()
  "force1: $res -> " + [WinEnum]::Info($fgHwnd) | Out-File report/preflight.txt -Append -Encoding utf8
  Write-Host ("force1: $res -> " + [WinEnum]::Info($fgHwnd))
}

if ($fg -ne $pick.H) {
  Write-Host "falling back to a neutral click inside the client to activate it"
  [WinInput]::Click([int]($r0[0] + $w0 * 0.50), [int]($r0[1] + $ht0 * 0.12))
  Start-Sleep -Seconds 2
  $fgHwnd = [WinEnum]::GetForegroundWindow()
  $fg = $fgHwnd.ToInt64()
  "after neutral click: " + [WinEnum]::Info($fgHwnd) | Out-File report/preflight.txt -Append -Encoding utf8
  Write-Host ("after neutral click: " + [WinEnum]::Info($fgHwnd))
}
if ($fg -ne $pick.H) {
  Write-Host "foreground does not match the client window"
  echo "::error title=preflight::cannot bring the client to the foreground; input was NOT sent"
  Stop-Transcript | Out-Null
  exit 1
}

# ---- geometry from the real window rect ----
$scr = [System.Windows.Forms.Screen]::PrimaryScreen.Bounds
$r = [WinInput]::Rect([IntPtr]$pick.H).Split(',')
$left = [int]$r[0]; $top = [int]$r[1]; $right = [int]$r[2]; $bottom = [int]$r[3]
$w = $right - $left; $ht = $bottom - $top
"window rect=$left,$top,${w}x${ht} screen=$($scr.Width)x$($scr.Height)" | Out-File report/preflight.txt -Append -Encoding utf8
Write-Host "window rect=$left,$top,${w}x${ht} screen=$($scr.Width)x$($scr.Height)"
if ($w -le 0 -or $ht -le 0) {
  "window has no usable size" | Out-File report/preflight.txt -Append -Encoding utf8
  echo "::error title=preflight::window has no usable size; input was NOT sent"
  Stop-Transcript | Out-Null
  exit 1
}

$pt = { param($fx, $fy) @([int]($left + $w * $fx), [int]($top + $ht * $fy)) }
$acc = & $pt 0.50 0.655
$fracBtn = & $pt 0.41 0.86
$btn = $fracBtn
$pointsOk = $true
foreach ($p in @($acc, $btn)) {
  if ($p[0] -lt 0 -or $p[1] -lt 0 -or $p[0] -ge $scr.Width -or $p[1] -ge $scr.Height) { $pointsOk = $false }
}
"account_box=$($acc -join ',') login_button=$($btn -join ',') all_on_screen=$pointsOk" | Out-File report/preflight.txt -Append -Encoding utf8
Write-Host "account_box=$($acc -join ',') login_button=$($btn -join ',') all_on_screen=$pointsOk"
if (-not $pointsOk) {
  "target click points are outside the desktop; refusing to click" | Out-File report/preflight.txt -Append -Encoding utf8
  echo "::error title=preflight::click points off screen; input was NOT sent"
  Stop-Transcript | Out-Null
  exit 1
}

# capture only the part of the window that is on screen
$capLeft = [Math]::Max(0, $left); $capTop = [Math]::Max(0, $top)
$capRight = [Math]::Min($scr.Width, $right); $capBottom = [Math]::Min($scr.Height, $bottom)
$capW = $capRight - $capLeft; $capH = $capBottom - $capTop
"capture box=$capLeft,$capTop,${capW}x${capH}" | Out-File report/preflight.txt -Append -Encoding utf8

# ---- count bright pixels in a screen band (used to prove the fields really hold text) ----
function BrightCount([int]$bx, [int]$by, [int]$bw, [int]$bh) {
  $n = 0
  try {
    $bb = New-Object System.Drawing.Bitmap($bw, $bh)
    $bg = [System.Drawing.Graphics]::FromImage($bb)
    $bg.CopyFromScreen($bx, $by, 0, 0, $bb.Size)
    for ($yy = 0; $yy -lt $bh; $yy += 2) {
      for ($xx = 0; $xx -lt $bw; $xx += 2) {
        $pp = $bb.GetPixel($xx, $yy)
        if ($pp.R -gt 150 -and $pp.G -gt 150 -and $pp.B -gt 150) { $n++ }
      }
    }
    $bb.Dispose(); $bg.Dispose()
  } catch { $n = -1 }
  return $n
}

# ---- capture the empty fields, then type once and prove both fields changed ----
function CaptureBand([int]$bx, [int]$by, [int]$bw, [int]$bh) {
  $vals = New-Object System.Collections.Generic.List[string]
  try {
    $bb = New-Object System.Drawing.Bitmap($bw, $bh)
    $bg = [System.Drawing.Graphics]::FromImage($bb)
    $bg.CopyFromScreen($bx, $by, 0, 0, $bb.Size)
    for ($yy = 0; $yy -lt $bh; $yy += 2) {
      for ($xx = 0; $xx -lt $bw; $xx += 2) {
        $pp = $bb.GetPixel($xx, $yy)
        [void]$vals.Add("$($pp.R),$($pp.G),$($pp.B)")
      }
    }
    $bb.Dispose(); $bg.Dispose()
  } catch { }
  return $vals.ToArray()
}
function DiffCount($a, $b) {
  $n = 0
  $m = [Math]::Min($a.Count, $b.Count)
  for ($i = 0; $i -lt $m; $i++) { if ($a[$i] -ne $b[$i]) { $n++ } }
  return $n
}

Shot 'ready' $capLeft $capTop $capW $capH
$accX = $acc[0] - 45; $accY = $acc[1] - 14
$pwX = $acc[0] - 45; $pwY = $acc[1] + 34
$accEmpty = CaptureBand $accX $accY 90 28
$pwEmpty = CaptureBand $pwX $pwY 90 28
$fg0 = [WinEnum]::GetForegroundWindow().ToInt64()
Note "ui: baseline captured bands=($($accEmpty.Count)/$($pwEmpty.Count)) foreground=$fg0 client=$($pick.H)"
if ($fg0 -ne $pick.H) { Gate-Fail 'the client window did not hold the foreground before typing' }

$typedOk = $false
$accDiff = 0; $pwDiff = 0
for ($att = 1; $att -le 2; $att++) {
  [WinInput]::Click(($acc[0] - 20), $acc[1])
  Start-Sleep -Milliseconds 800
  $fgNow = [WinEnum]::GetForegroundWindow().ToInt64()
  Note "ui: attempt $($att) clicked id field foreground=$fgNow"
  if ($fgNow -ne $pick.H) { Gate-Fail 'focus moved away from the client right after clicking the ID field' }
  [System.Windows.Forms.SendKeys]::SendWait('^a'); Start-Sleep -Milliseconds 250
  [System.Windows.Forms.SendKeys]::SendWait('test'); Start-Sleep -Milliseconds 700
  $accDiff = DiffCount $accEmpty (CaptureBand $accX $accY 90 28)
  Note "ui: attempt $($att) id_field_changed_pixels=$accDiff"
  if ($accDiff -lt 25) {
    "typing attempt $($att): the ID field did not change (diff=$accDiff)" | Out-File report/preflight.txt -Append -Encoding utf8
    Start-Sleep -Milliseconds 600
    continue
  }
  [System.Windows.Forms.SendKeys]::SendWait('{TAB}'); Start-Sleep -Milliseconds 500
  [System.Windows.Forms.SendKeys]::SendWait('^a'); Start-Sleep -Milliseconds 250
  [System.Windows.Forms.SendKeys]::SendWait('1234'); Start-Sleep -Milliseconds 700
  $pwDiff = DiffCount $pwEmpty (CaptureBand $pwX $pwY 90 28)
  Note "ui: attempt $($att) password_field_changed_pixels=$pwDiff"
  if ($accDiff -ge 25 -and $pwDiff -ge 25) { $typedOk = $true; break }
  Start-Sleep -Milliseconds 500
}
"typing verification: id_changed_pixels=$accDiff password_changed_pixels=$pwDiff typed=$typedOk" | Out-File report/preflight.txt -Append -Encoding utf8
Note "ui: typed=$typedOk id_changed=$accDiff pw_changed=$pwDiff"
if (-not $typedOk) {
  Shot 'type_pw_tab' $capLeft $capTop $capW $capH
  Gate-Fail 'the ID or password field stayed empty - UI automation failure, no login click'
}
$fgTyped = [WinEnum]::GetForegroundWindow().ToInt64()
"after typing: foreground=$fgTyped client=$($pick.H)" | Out-File report/preflight.txt -Append -Encoding utf8
if ($fgTyped -ne $pick.H) { Gate-Fail 'the client lost focus after typing' }
Shot 'type_pw_tab' $capLeft $capTop $capW $capH
if (-not (Test-Path (Join-Path (Get-Location) 'report/type_pw_tab.jpg'))) {
  Gate-Fail 'the pre-click screenshot is missing, refusing to click login'
}

# ---- click point measured from a real 806x629 login frame (button centre x=0.437 y=0.932) ----
$btn = & $pt 0.437 0.932
$pxs = @()
foreach ($fp in @(@(0.437, 0.932), @(0.400, 0.925), @(0.470, 0.925))) {
  $p = & $pt $fp[0] $fp[1]
  $c0 = 'n/a'
  try {
    $fbm = New-Object System.Drawing.Bitmap 1,1
    $fgp = [System.Drawing.Graphics]::FromImage($fbm)
    $fgp.CopyFromScreen($p[0], $p[1], 0, 0, $fbm.Size)
    $pix = $fbm.GetPixel(0, 0)
    $c0 = "$($pix.R),$($pix.G),$($pix.B)"
    $fbm.Dispose(); $fgp.Dispose()
  } catch { $c0 = 'err' }
  $pxs += ("{0},{1}=[{2}]" -f $fp[0], $fp[1], $c0)
}
"login click point=$($btn -join ',') pixel_samples=$($pxs -join ' ')" | Out-File report/preflight.txt -Append -Encoding utf8
Write-Host "login click point=$($btn -join ',') pixel_samples=$($pxs -join ' ')"

# ---- watch the client's sockets closely while the click lands ----
if (Test-Path C:\sockwatch.txt) { Remove-Item C:\sockwatch.txt -Force }
$watchPid = $pickProc.Id
$watchPort = $tcpPort
$watch = Start-Job -ScriptBlock {
  param($tp, $out, $rport)
  $end = (Get-Date).AddSeconds(45)
  while ((Get-Date) -lt $end) {
    $ns = netstat -ano
    $rows = @()
    $rows += @($ns | Select-String -Pattern (":" + $rport + "\s") | ForEach-Object { "REMOTE " + $_.Line.Trim() })
    $rows += @($ns | Select-String -Pattern ("\s" + $tp + "\s*$") | ForEach-Object { "PID " + $_.Line.Trim() })
    if ($rows.Count -gt 0) { $rows | Out-File -Append -FilePath $out -Encoding ascii }
    Start-Sleep -Milliseconds 100
  }
} -ArgumentList $watchPid, 'C:\sockwatch.txt', $watchPort | Out-Null

Note "clicking login once at $($btn -join ',') (sl.dta -> $dtaExpect, relay $aliasIp -> ${serverIp}:$tcpPort)"
Write-Host "===== single login click ====="
[WinInput]::Click($btn[0], $btn[1])
"single login click at $($btn -join ',')" | Out-File report/preflight.txt -Append -Encoding utf8
for ($i = 1; $i -le 12; $i++) {
  Start-Sleep -Seconds 5
  $conns = @(Get-NetTCPConnection -OwningProcess $pickProc.Id -ErrorAction SilentlyContinue)
  Write-Host "  sample $($i): $($conns.Count) socket(s) for pid $($pickProc.Id)"
  foreach ($c in $conns) { Write-Host "  TCP $($c.LocalAddress):$($c.LocalPort) -> $($c.RemoteAddress):$($c.RemotePort) $($c.State)" }
  if ($i -eq 3) { Shot 'after_login_15s' $capLeft $capTop $capW $capH }
}
Shot 'after_login' $capLeft $capTop $capW $capH

# ---- what did the client actually dial? ----
try { Wait-Job $watch -Timeout 45 | Out-Null; Receive-Job $watch | Out-Null; Remove-Job $watch -Force } catch { }
$seen = @()
if (Test-Path C:\sockwatch.txt) {
  $seen = @(Get-Content C:\sockwatch.txt | Where-Object { $_.Trim().Length -gt 0 } | Sort-Object -Unique)
}
# ---- anything the client touched on disk after the click (its own failure log) ----
$cut = (Get-Date).AddMinutes(-5)
$touched = @(Get-ChildItem $root -Recurse -File -ErrorAction SilentlyContinue | Where-Object { $_.LastWriteTime -gt $cut } | Sort-Object LastWriteTime -Descending | Select-Object -First 20)
"socket rows seen for pid ${watchPid} / port ${watchPort}: $($seen.Count); files touched after the click: $($touched.Count)" | Out-File report/preflight.txt -Append -Encoding utf8
foreach ($tf in $touched) {
  $tline = "touched: " + $tf.FullName + " " + $tf.Length + " B " + $tf.LastWriteTime.ToString('HH:mm:ss')
  Write-Host "  $tline"
  $tline | Out-File report/preflight.txt -Append -Encoding utf8
}
foreach ($tf in $touched) {
  if ($tf.Length -le 61440 -and ($tf.Extension -match '^(\.log|\.txt|\.ini|\.cfg|\.xml|\.dta|\.dat)$')) {
    Write-Host "== $($tf.Name)"
    Get-Content $tf.FullName -TotalCount 40 -ErrorAction SilentlyContinue | ForEach-Object { Write-Host "   $_" }
  }
}
"socket rows seen for pid ${watchPid}: $($seen.Count)" | Out-File report/preflight.txt -Append -Encoding utf8
foreach ($sl in $seen) { Write-Host "  watch: $sl"; $sl | Out-File report/preflight.txt -Append -Encoding utf8 }

# ---- probe B after the click, to prove the endpoint is still open (probe only) ----
$probeB = 'fail'
try {
  $pb = New-Object System.Net.Sockets.TcpClient
  $ib = $pb.BeginConnect($serverIp, [int]$tcpPort, $null, $null)
  if ($ib.AsyncWaitHandle.WaitOne(8000)) { $pb.EndConnect($ib); $probeB = 'ok' }
  Start-Sleep -Milliseconds 300
  $pb.Close()
} catch { $probeB = 'error' }
"probe B (post-click) to ${serverIp}:$tcpPort = $probeB" | Out-File report/preflight.txt -Append -Encoding utf8
Write-Host "probe B (post-click) = $probeB"

# ---- ask the server job to snapshot proxy accounting + LoginServer log right now ----
"post run=$runId ts=$(Get-Date -Format o)" | Out-File "diag/post-$runId.txt" -Encoding ascii
try { git add -f "diag/post-$runId.txt" 2>&1 | Out-Null } catch { }
try { git commit -q -m "chore(diag): post-click [skip ci]" 2>&1 | Out-Null } catch { }
for ($pp2 = 1; $pp2 -le 3; $pp2++) {
  try { git pull --rebase -q origin arena/8225a827-lc 2>&1 | Out-Null } catch { }
  git push -q origin HEAD:arena/8225a827-lc 2>&1 | Out-Null
  if ($LASTEXITCODE -eq 0) { break }
  Start-Sleep -Seconds 3
}
Note "post marker pushed (exit=$LASTEXITCODE)"
$postAck = $null
for ($i = 0; $i -lt 18; $i++) {
  Start-Sleep -Seconds 10
  git fetch -q origin 2>$null
  $t2 = git show "origin/arena/8225a827-lc:diag/post-ack-$runId.txt" 2>$null
  if ($t2) { $postAck = ($t2 -join "`n"); break }
}
if ($postAck) {
  $postAck | Out-File report/preflight.txt -Append -Encoding utf8
  Write-Host $postAck
} else {
  "POST_CAPTURE=missing (no post-ack from the server job within 180s)" | Out-File report/preflight.txt -Append -Encoding utf8
  Write-Host "post capture missing"
}
Stop-Transcript | Out-Null
