# กดปุ่ม OK ของไดอะล็อกที่ค้างอยู่ (diagnostic helper)
param(
    [Parameter(Mandatory = $true)][int]$ProcessId
)

Add-Type -TypeDefinition @'
using System;
using System.Text;
using System.Collections.Generic;
using System.Runtime.InteropServices;

public class WinClick
{
    public delegate bool EnumProc(IntPtr hWnd, IntPtr lParam);

    [DllImport("user32.dll")] static extern bool EnumWindows(EnumProc cb, IntPtr lParam);
    [DllImport("user32.dll")] static extern bool EnumChildWindows(IntPtr hWnd, EnumProc cb, IntPtr lParam);
    [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern int GetClassNameW(IntPtr hWnd, StringBuilder text, int count);
    [DllImport("user32.dll")] static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint pid);
    [DllImport("user32.dll")] static extern IntPtr SendMessageW(IntPtr hWnd, uint msg, IntPtr wParam, IntPtr lParam);
    [DllImport("user32.dll")] static extern bool PostMessageW(IntPtr hWnd, uint msg, IntPtr wParam, IntPtr lParam);

    const uint BM_CLICK = 0x00F5;
    const uint WM_CLOSE = 0x0010;
    const uint WM_COMMAND = 0x0111;

    static string Class(IntPtr hWnd)
    {
        var sb = new StringBuilder(256);
        GetClassNameW(hWnd, sb, 200);
        return sb.ToString();
    }

    public static int ClickOk(uint target)
    {
        int clicked = 0;
        EnumWindows((hWnd, lParam) =>
        {
            uint pid;
            GetWindowThreadProcessId(hWnd, out pid);
            if (pid != target) return true;
            if (Class(hWnd) != "#32770") return true;
            EnumChildWindows(hWnd, (child, l2) =>
            {
                if (Class(child) == "Button")
                {
                    SendMessageW(child, BM_CLICK, IntPtr.Zero, IntPtr.Zero);
                    PostMessageW(hWnd, WM_COMMAND, (IntPtr)1, child);
                    clicked++;
                }
                return true;
            }, IntPtr.Zero);
            PostMessageW(hWnd, WM_CLOSE, IntPtr.Zero, IntPtr.Zero);
            return true;
        }, IntPtr.Zero);
        return clicked;
    }
}
'@

$count = [WinClick]::ClickOk([uint32]$ProcessId)
Write-Output "CLICKED $count"
