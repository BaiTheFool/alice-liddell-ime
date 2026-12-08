<#
  爱丽丝·利德尔输入法 —— 卸载脚本
#>
$ErrorActionPreference = "Continue"
$tip    = "{A3F4CDED-B1E9-41EE-9CA6-7B4D0DE6CB0A}"
$alice  = "{B7C41E52-3F0A-4D6B-9E51-4C2A8D9F1A77}"
$langid = "0x00000804"
$tag    = "0804:$tip$alice"

try {
    $list = Get-WinUserLanguageList
    $zh = $list | Where-Object { $_.LanguageTag -eq "zh-Hans-CN" } | Select-Object -First 1
    if ($zh) {
        $tips = @($zh.InputMethodTips) | Where-Object { $_ -ne $tag }
        $zh.InputMethodTips.Clear()
        foreach ($t in $tips) { [void]$zh.InputMethodTips.Add($t) }
        Set-WinUserLanguageList $list -Force
    }
} catch { }

Remove-Item -Path "HKLM:\SOFTWARE\Microsoft\CTF\TIP\$tip\LanguageProfile\$langid\$alice" -Recurse -Force -ErrorAction SilentlyContinue
Remove-Item -Path "HKCU:\SOFTWARE\Microsoft\CTF\TIP\$tip\LanguageProfile\$langid\$alice" -Recurse -Force -ErrorAction SilentlyContinue

$dir = "C:\Program Files\Rime\weasel-0.17.4"
if (Test-Path (Join-Path $dir "uninstall.exe")) {
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = Join-Path $dir "uninstall.exe"
    $psi.Arguments = "/S"
    $psi.UseShellExecute = $false
    $p = [System.Diagnostics.Process]::Start($psi)
    [void]$p.WaitForExit(120000)
}
