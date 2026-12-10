# Read the text of any window/dialog a running process owns (diagnostic only).
# The client shows a modal "Error!" box before it can start, so the message body
# is the decisive evidence about which data file it cannot open.
param(
    [Parameter(Mandatory = $true)][int]$ProcessId,
    [string]$OutFile = ''
)

Add-Type -TypeDefinition @'
using System;
using System.Text;
using System.Collections.Generic;
using System.Runtime.InteropServices;

public class WinText
{
    public delegate bool EnumProc(IntPtr hWnd, IntPtr lParam);

    [DllImport("user32.dll")] static extern bool EnumWindows(EnumProc cb, IntPtr lParam);
    [DllImport("user32.dll")] static extern bool EnumChildWindows(IntPtr hWnd, EnumProc cb, IntPtr lParam);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern int GetWindowTextW(IntPtr hWnd, StringBuilder text, int count);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern int GetClassNameW(IntPtr hWnd, StringBuilder text, int count);
    [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint pid);
    [DllImport("user32.dll")] static extern IntPtr SendMessageW(IntPtr hWnd, uint msg, IntPtr wParam, IntPtr lParam);

    static string Text(IntPtr hWnd)
    {
        var sb = new StringBuilder(4096);
        GetWindowTextW(hWnd, sb, 4000);
        if (sb.Length == 0)
        {
            // WM_GETTEXT works for a few owner-drawn controls that report no title.
            var buf = new StringBuilder(4096);
            SendMessageW(hWnd, 0x000D, (IntPtr)4000, IntPtr.Zero);
        }
        return sb.ToString();
    }

    static string Class(IntPtr hWnd)
    {
        var sb = new StringBuilder(256);
        GetClassNameW(hWnd, sb, 200);
        return sb.ToString();
    }

    public static string[] Dump(uint target)
    {
        var lines = new List<string>();
        EnumWindows((hWnd, lParam) =>
        {
            uint pid;
            GetWindowThreadProcessId(hWnd, out pid);
            if (pid != target) return true;
            lines.Add("TOP[" + Class(hWnd) + "] " + Text(hWnd));
            EnumChildWindows(hWnd, (child, l2) =>
            {
                lines.Add("  CHILD[" + Class(child) + "] " + Text(child));
                return true;
            }, IntPtr.Zero);
            return true;
        }, IntPtr.Zero);
        return lines.ToArray();
    }
}
'@

$lines = [WinText]::Dump([uint32]$ProcessId)
$local = [System.Collections.Generic.List[string]]::new()
foreach ($line in $lines) {
    $clean = $line.Replace("`r", ' ').Replace("`n", ' | ')
    if ($clean.Length -gt 2000) { $clean = $clean.Substring(0, 2000) }
    Write-Output $clean
    $local.Add($clean)
}
Write-Output ("WINDOW_COUNT " + $local.Count)
if ($OutFile) { $local | Out-File -FilePath $OutFile -Encoding utf8 }
