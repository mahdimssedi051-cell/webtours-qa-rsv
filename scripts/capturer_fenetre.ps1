# Capture la fenetre Chrome dont le titre contient -Titre (zone page, sans onglets/barre d'adresse)
param([string]$Sortie,[string]$Titre)
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System;using System.Text;using System.Collections.Generic;using System.Runtime.InteropServices;
public class W{
public delegate bool EP(IntPtr h,IntPtr l);
[DllImport("user32.dll")]public static extern bool EnumWindows(EP p,IntPtr l);
[DllImport("user32.dll")]public static extern bool IsWindowVisible(IntPtr h);
[DllImport("user32.dll",CharSet=CharSet.Unicode)]public static extern int GetWindowText(IntPtr h,StringBuilder s,int n);
[DllImport("user32.dll",CharSet=CharSet.Unicode)]public static extern int GetClassName(IntPtr h,StringBuilder s,int n);
[DllImport("user32.dll")]public static extern bool SetForegroundWindow(IntPtr h);
[DllImport("user32.dll")]public static extern bool ShowWindow(IntPtr h,int c);
[DllImport("user32.dll")]public static extern bool GetWindowRect(IntPtr h,out R r);
public struct R{public int L,T,Rt,B;}
public static IntPtr Find(string t){IntPtr f=IntPtr.Zero;EnumWindows((h,l)=>{if(!IsWindowVisible(h))return true;var c=new StringBuilder(64);GetClassName(h,c,64);if(c.ToString()!="Chrome_WidgetWin_1")return true;var s=new StringBuilder(256);GetWindowText(h,s,256);if(s.ToString().Contains(t)){f=h;return false;}return true;},IntPtr.Zero);return f;}
}
"@
$h=[W]::Find($Titre); if($h -eq [IntPtr]::Zero){throw "fenetre introuvable: $Titre"}
[W]::ShowWindow($h,3)|Out-Null; [W]::SetForegroundWindow($h)|Out-Null; Start-Sleep -Seconds 4
$r=New-Object W+R; [W]::GetWindowRect($h,[ref]$r)|Out-Null
$top=155;$w=$r.Rt-$r.L;$hh=$r.B-$r.T-$top
$bmp=New-Object System.Drawing.Bitmap $w,$hh
$g=[System.Drawing.Graphics]::FromImage($bmp);$g.CopyFromScreen($r.L,$r.T+$top,0,0,(New-Object System.Drawing.Size $w,$hh))
$bmp.Save($Sortie,[System.Drawing.Imaging.ImageFormat]::Png)
