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

function Run-Netsh([string]$cmdline, [int]$secs) {
  $outFile = 'C:\netsh.out'; $errFile = 'C:\netsh.err'
  if (Test-Path $outFile) { Remove-Item $outFile -Force -ErrorAction SilentlyContinue }
  if (Test-Path $errFile) { Remove-Item $errFile -Force -ErrorAction SilentlyContinue }
  try {
    $p = Start-Process -FilePath 'netsh' -ArgumentList $cmdline -NoNewWindow -PassThru -RedirectStandardOutput $outFile -RedirectStandardError $errFile
    if (-not $p.WaitForExit($secs * 1000)) {
      try { $p.Kill() } catch { }
      return 'TIMEOUT'
    }
    $txt = ''
    if (Test-Path $outFile) { $txt += (Get-Content $outFile -Raw -ErrorAction SilentlyContinue) }
    if (Test-Path $errFile) { $txt += (Get-Content $errFile -Raw -ErrorAction SilentlyContinue) }
    return ("exit=" + $p.ExitCode + " " + ($txt -replace "(`r)?`n", ' ')).Trim()
  } catch { return ('error: ' + $_.Exception.Message) }
}

$pre = @()
$addr = (Get-Content report/tunnel.txt -Raw).Trim()
$hostName, $tcpPort = $addr -split ':'
$serverIp = [System.Net.Dns]::GetHostAddresses($hostName)[0].IPAddressToString
$pre += "tunnel $addr -> ${serverIp}:$tcpPort"
Write-Host $pre[-1]

# ---- sl.dta (unchanged encoding, same as before) ----
$game0 = Get-ChildItem -Path . -Recurse -Filter 'Nksp.exe' -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $game0) { throw 'Nksp.exe not found in the downloaded client' }
$bin = $game0.Directory.FullName
$root = Split-Path $bin -Parent
# ---- the client refuses any login-server IP outside a hard-coded filter (10.1.90.x is always allowed),
# ---- so the runner takes 10.1.90.5 and relays it to the real tunnel endpoint (no protocol change)
$aliasIp = '10.1.90.5'
Note "alias: bound=$($aliasIp) tunnel=${serverIp}:$tcpPort"
$nicName = 'Ethernet'
try {
  $ni = [System.Net.NetworkInformation.NetworkInterface]::GetAllNetworkInterfaces() | Where-Object { $_.OperationalStatus -eq 'Up' -and $_.NetworkInterfaceType -ne 'Loopback' } | Select-Object -First 1
  if ($ni) { $nicName = $ni.Name }
} catch { }
Note "alias: nic=$nicName"
$nicQuoted = '"' + $nicName + '"'
$aliasRes = Run-Netsh ("interface ipv4 add address " + $nicQuoted + " " + $aliasIp + " 255.255.255.255") 40
Note "alias netsh add: $aliasRes"
$aliasOk = $aliasRes -match '^exit=0' -or $aliasRes -match 'already'
if (-not $aliasOk) {
  $aliasRes2 = Run-Netsh ("interface ipv4 add address `"Loopback Pseudo-Interface 1`" " + $aliasIp + " 255.255.255.255") 40
  Note "alias netsh add loopback fallback: $aliasRes2"
  $aliasOk = $aliasRes2 -match '^exit=0'
}
if ($aliasOk -and -not ($aliasRes -match '^exit=0')) { }
Note "alias result ok=$aliasOk"
$svc = 'skipped'
try {
  $sp = Start-Process -FilePath 'sc.exe' -ArgumentList 'start','iphlpsvc' -NoNewWindow -PassThru -RedirectStandardOutput C:\sc.out -RedirectStandardError C:\sc.err
  if (-not $sp.WaitForExit(30000)) { try { $sp.Kill() } catch { }; $svc = 'TIMEOUT' } else { $svc = 'exit=' + $sp.ExitCode }
} catch { $svc = 'error: ' + $_.Exception.Message }
Note "iphlpsvc: $svc"
$ppd = Run-Netsh ("interface portproxy delete v4tov4 listenaddress=$aliasIp listenport=$tcpPort") 30
Note "portproxy delete: $ppd"
$ppa = Run-Netsh ("interface portproxy add v4tov4 listenaddress=$aliasIp listenport=$tcpPort connectaddress=$serverIp connectport=$tcpPort") 30
Note "portproxy add: $ppa"
$pp = (Run-Netsh ("interface portproxy show v4tov4") 30)
Note "portproxy show: $pp"
"ip alias $aliasIp ok=$aliasOk ; portproxy:" | Out-File report/preflight.txt -Append -Encoding utf8
$pp | Out-File report/preflight.txt -Append -Encoding utf8
Write-Host "ip alias $aliasIp ok=$aliasOk"
Write-Host $pp
$dtaHost = $serverIp
if ($aliasOk) { $dtaHost = $aliasIp }
$line = [System.Text.Encoding]::ASCII.GetBytes("test $dtaHost $tcpPort 1000 0")
$dta = New-Object System.Collections.Generic.List[byte]
foreach ($i in 1..6) { $dta.Add(0) }
$dta.AddRange([BitConverter]::GetBytes([int]0)); $dta.Add(0)
$dta.AddRange([BitConverter]::GetBytes([int]1)); $dta.AddRange([BitConverter]::GetBytes([int]($line.Length + 1)))
$key = 0
foreach ($b in $line) { $v = ($b + $key) -band 0xFF; $dta.Add([byte]$v); $key = $v }
# the client picks its server file by brand/region: sl.dta, sl_Euro.dta (gamigo) or sl2.dta (region 1),
# and sl_d.dta selects the region, so every one of them gets the same content here
$preInv = @(Get-ChildItem $root -File -Filter '*.dta' -ErrorAction SilentlyContinue | ForEach-Object { $_.Name + '=' + $_.Length + 'B' })
$preInv2 = @(Get-ChildItem $bin -File -Filter '*.dta' -ErrorAction SilentlyContinue | ForEach-Object { $_.Name + '=' + $_.Length + 'B' })
$pre += "dta before (root): " + ($preInv -join ' ')
$pre += "dta before (bin ): " + ($preInv2 -join ' ')
Write-Host ("dta before (root): " + ($preInv -join ' '))
Write-Host ("dta before (bin ): " + ($preInv2 -join ' '))
$names = @('sl.dta', 'sl_Euro.dta', 'sl2.dta')
foreach ($t in @($root, $bin)) {
  foreach ($n in $names) { [System.IO.File]::WriteAllBytes((Join-Path $t $n), $dta.ToArray()) }
  [System.IO.File]::WriteAllText((Join-Path $t 'sl_d.dta'), "0")
}
$pre += "client root = $root"
$pre += "sl.dta + sl_Euro.dta + sl2.dta written to root and bin, sl_d.dta pinned to region 0"
$inv = @(Get-ChildItem $root -File -Filter '*.dta' -ErrorAction SilentlyContinue | ForEach-Object { $_.Name + '=' + $_.Length + 'B' })
$inv2 = @(Get-ChildItem $bin -File -Filter '*.dta' -ErrorAction SilentlyContinue | ForEach-Object { $_.Name + '=' + $_.Length + 'B' })
$pre += "dta in root: " + ($inv -join ' ')
$pre += "dta in bin : " + ($inv2 -join ' ')
Write-Host ("dta in root: " + ($inv -join ' '))
Write-Host ("dta in bin : " + ($inv2 -join ' '))

# ---- decode the target back out of sl.dta (host/port only, nothing else) ----
$sb = [System.IO.File]::ReadAllBytes((Join-Path $root 'sl.dta'))
$dlen = [BitConverter]::ToInt32($sb, 15)
$key = 0; $txt = ''
for ($i = 19; $i -lt (19 + $dlen - 1); $i++) {
  $v = ($sb[$i] - $key) -band 0xFF
  $key = $sb[$i]
  $txt += [char]$v
}
$parts = $txt.Trim() -split '\s+'
$dtaTarget = "$($parts[1]):$($parts[2])"
$dtaExpect = "$dtaHost`:$tcpPort"
"sl.dta target = $dtaTarget (fields: $($parts.Count))" | Out-File report/preflight.txt -Append -Encoding utf8
Write-Host "sl.dta target = $dtaTarget"
"endpoint $hostName`:$tcpPort resolves to $serverIp`:$tcpPort ; sl.dta points at $dtaExpect (client IP filter)" | Out-File report/preflight.txt -Append -Encoding utf8
if ($dtaTarget -ne $dtaExpect) {
  "sl.dta target does not match the current endpoint" | Out-File report/preflight.txt -Append -Encoding utf8
  echo "::error title=endpoint::sl.dta target mismatch; no login attempt"
  Stop-Transcript | Out-Null
  exit 1
}

# ---- tunnel health probe: one TCP connect, no application data ----
try {
  $pc = New-Object System.Net.Sockets.TcpClient
  $iar = $pc.BeginConnect($serverIp, [int]$tcpPort, $null, $null)
  $okc = $iar.AsyncWaitHandle.WaitOne(10000)
  if ($okc) { $pc.EndConnect($iar) }
  Start-Sleep -Milliseconds 500
  $pc.Close()
  "probe connect ok=$okc to ${serverIp}:$tcpPort (no data sent)" | Out-File report/preflight.txt -Append -Encoding utf8
  Write-Host "probe connect ok=$okc (no data sent)"
} catch {
  "probe connect failed: $($_.Exception.Message)" | Out-File report/preflight.txt -Append -Encoding utf8
  Write-Host "probe connect failed"
}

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

# ---- input (same verified sequence), and prove the text landed before clicking login ----
Shot 'ready' $capLeft $capTop $capW $capH
$typed = $false
$accBandN = 0; $pwBandN = 0
for ($att = 1; $att -le 3; $att++) {
  [WinInput]::Click($acc[0], $acc[1]); Start-Sleep -Milliseconds 700
  [System.Windows.Forms.SendKeys]::SendWait('^a'); [System.Windows.Forms.SendKeys]::SendWait('test')
  Start-Sleep -Milliseconds 500
  [System.Windows.Forms.SendKeys]::SendWait('{TAB}'); Start-Sleep -Milliseconds 300
  [System.Windows.Forms.SendKeys]::SendWait('^a'); [System.Windows.Forms.SendKeys]::SendWait('1234')
  Start-Sleep -Milliseconds 700
  $accBandN = BrightCount ($acc[0] - 70) ($acc[1] - 12) 140 26
  $pwBandN = BrightCount ($acc[0] - 70) ($acc[1] + 36) 140 26
  Write-Host "typing attempt $att : account_bright=$accBandN password_bright=$pwBandN"
  if ($accBandN -ge 5 -and $pwBandN -ge 5) { $typed = $true; break }
  Start-Sleep -Milliseconds 400
}
"typing attempt result: typed=$typed account_bright=$accBandN password_bright=$pwBandN" | Out-File report/preflight.txt -Append -Encoding utf8
if (-not $typed) {
  "the login fields are still empty - refusing to click login" | Out-File report/preflight.txt -Append -Encoding utf8
  Shot 'type_pw_tab' $capLeft $capTop $capW $capH
  echo "::error title=preflight::login fields empty; no login click"
  Stop-Transcript | Out-Null
  exit 1
}
Shot 'type_pw_tab' $capLeft $capTop $capW $capH
if (-not (Test-Path (Join-Path (Get-Location) 'report/type_pw_tab.jpg'))) {
  "screenshot before login FAILED - not clicking login" | Out-File report/preflight.txt -Append -Encoding utf8
  echo "::error title=preflight::no screenshot before login; input stopped"
  Stop-Transcript | Out-Null
  exit 1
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

# ---- probe through the alias first: proves the local relay really reaches the real proxy ----
$probeC = 'skip'
if ($aliasOk) {
  try {
    $pcc = New-Object System.Net.Sockets.TcpClient
    $icc = $pcc.BeginConnect($aliasIp, [int]$tcpPort, $null, $null)
    if ($icc.AsyncWaitHandle.WaitOne(8000)) { $pcc.EndConnect($icc); $probeC = 'ok' }
    Start-Sleep -Milliseconds 300
    $pcc.Close()
  } catch { $probeC = 'error' }
}
"probe C (alias ${aliasIp}:$tcpPort -> tunnel) = $probeC" | Out-File report/preflight.txt -Append -Encoding utf8
Write-Host "probe C (alias) = $probeC"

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
Stop-Transcript | Out-Null
