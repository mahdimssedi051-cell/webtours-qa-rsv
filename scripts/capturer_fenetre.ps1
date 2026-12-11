param([string]$Sortie,[int]$ProcId)
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System;using System.Runtime.InteropServices;
public class W{[DllImport("user32.dll")]public static extern bool SetForegroundWindow(IntPtr h);
[DllImport("user32.dll")]public static extern bool ShowWindow(IntPtr h,int c);
[DllImport("user32.dll")]public static extern bool GetWindowRect(IntPtr h,out R r);
public struct R{public int L,T,Rt,B;}}
"@
$h=(Get-Process -Id $ProcId).MainWindowHandle
[W]::ShowWindow($h,3)|Out-Null; [W]::SetForegroundWindow($h)|Out-Null; Start-Sleep -Seconds 5
$r=New-Object W+R; [W]::GetWindowRect($h,[ref]$r)|Out-Null
$top=155;$w=$r.Rt-$r.L;$hh=$r.B-$r.T-$top;$r.T=$r.T+$top
$bmp=New-Object System.Drawing.Bitmap $w,$hh
$g=[System.Drawing.Graphics]::FromImage($bmp);$g.CopyFromScreen($r.L,$r.T,0,0,(New-Object System.Drawing.Size $w,$hh))
$bmp.Save($Sortie,[System.Drawing.Imaging.ImageFormat]::Png)
