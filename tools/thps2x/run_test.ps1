param([string]$Tag = 'run', [int[]]$Shots = @(20, 45, 70, 95, 120), [hashtable]$Extra = @{}, [switch]$KeepOpen)
# Runs the dev build with only the test mod, screenshots at the given seconds.
$out = 'F:\recomp\Aggressive Inline\thps2x-test'
$rel = 'F:\recomp\Aggressive Inline\aggro-royale\build-menu\Release'
$x = Join-Path $rel 'aggro_royale.exe'
Add-Type -AssemblyName System.Drawing
Add-Type @'
using System;using System.Runtime.InteropServices;
public class W5 {
 [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
 [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h,IntPtr a,int x,int y,int cx,int cy,uint f);
 [DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr h,out RECT r);
 [DllImport("user32.dll")] public static extern bool ClientToScreen(IntPtr h,ref POINT p);
 [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
 public struct RECT{public int L,T,R,B;} public struct POINT{public int X,Y;}
}
'@
[void][W5]::SetProcessDPIAware()
if (Get-Process aggro_royale -ErrorAction SilentlyContinue) { 'game already running; stopping'; return }
$log = Join-Path $out "$Tag.log"
$sets = "set RECOMP_MODS=$out\!levels-menu;$out\mod`r`nset AR_SCENE_LOG=1`r`nset RECOMP_FOCUS_PAUSE=0`r`n"
foreach ($k in $Extra.Keys) { $sets += "set $k=$($Extra[$k])`r`n" }
$cmd = Join-Path $out 'tools\run_test.cmd'
[IO.File]::WriteAllText($cmd, "@echo off`r`ncd /d `"$rel`"`r`n$sets`"$x`" > `"$log`" 2>&1`r`n")
Start-Process cmd.exe -ArgumentList '/c', "`"$cmd`"" -WindowStyle Hidden | Out-Null
Start-Sleep 6
$g = Get-Process aggro_royale -ErrorAction SilentlyContinue | Where-Object { $_.Path -eq $x }
if (-not $g) { 'not running'; Get-Content $log -Tail 20; return }
$h = $g.MainWindowHandle
[void][W5]::SetWindowPos($h, [IntPtr](-1), 0, 0, 0, 0, 3)
[void][W5]::SetForegroundWindow($h)
$t = 6
foreach ($s in $Shots) {
    Start-Sleep ([Math]::Max(0, $s - $t)); $t = $s
    if ($g.HasExited) { "exited before ${s}s, code $($g.ExitCode)"; break }
    $r = New-Object W5+RECT; [void][W5]::GetClientRect($h, [ref]$r)
    $o = New-Object W5+POINT; [void][W5]::ClientToScreen($h, [ref]$o)
    $bmp = New-Object Drawing.Bitmap $r.R, $r.B
    $gr = [Drawing.Graphics]::FromImage($bmp)
    $gr.CopyFromScreen($o.X, $o.Y, 0, 0, $bmp.Size)
    $bmp.Save((Join-Path $out "$Tag-$s.png")); $gr.Dispose(); $bmp.Dispose()
    "shot $s"
}
if (-not $KeepOpen -and -not $g.HasExited) { [void]$g.CloseMainWindow(); if (-not $g.WaitForExit(8000)) { Stop-Process -Id $g.Id -Force; 'force-stopped my test process' } }
'--- log'
Select-String -Path $log -Pattern '\[scn\]|\[AR\]|mod:|dirty|Unable|rror|crash|exception|fault|hangar2x' | Select-Object -Last 30 | ForEach-Object { $l = $_.Line.Trim(); $l.Substring(0, [Math]::Min(180, $l.Length)) }
'--- tail'
Get-Content $log -Tail 12 | ForEach-Object { $_.Substring(0, [Math]::Min(180, $_.Length)) }
