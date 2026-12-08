<#
  爱丽丝·利德尔输入法 —— 安装期配置脚本
#>
$ErrorActionPreference = "Stop"
$Dir = "C:\Program Files\Rime\weasel-0.17.4"
$log = Join-Path $env:TEMP "alice-setup.log"
function W([string]$m) { "{0} {1}" -f (Get-Date -Format "HH:mm:ss"), $m | Out-File -FilePath $log -Append -Encoding utf8 }
W "start"

$tip     = "{A3F4CDED-B1E9-41EE-9CA6-7B4D0DE6CB0A}"
$alice   = "{B7C41E52-3F0A-4D6B-9E51-4C2A8D9F1A77}"
$weasel  = "{3D02CAB6-2B8E-4781-BA20-1C9267529467}"
$langid  = "0x00000804"

# 1) 注册独立语言配置
$key = "HKLM:\SOFTWARE\Microsoft\CTF\TIP\$tip\LanguageProfile\$langid\$alice"
New-Item -Path $key -Force | Out-Null
Set-ItemProperty -Path $key -Name Description -Value "辷ｱ荳ｽ荳�蛻ｩ蠕ｷ蜆ｿ霎灘�･豕�"
Set-ItemProperty -Path $key -Name IconFile    -Value (Join-Path $Dir "alice.ico")
Set-ItemProperty -Path $key -Name IconIndex   -Value 0 -Type DWord
Set-ItemProperty -Path $key -Name Enable      -Value 1 -Type DWord
W "profile-key ok"

# 2) 写进中文语言列表，并把「小狼毫」那条从列表里移除
$tag      = "0804:$tip$alice"
$weaselTag = "0804:$tip$weasel"
try {
    $list = Get-WinUserLanguageList
    $zh = $list | Where-Object { $_.LanguageTag -eq "zh-Hans-CN" } | Select-Object -First 1
    if (-not $zh) { W "no zh-Hans-CN"; throw "no zh" }
    $tips = @($zh.InputMethodTips) | Where-Object { $_ -ne $weaselTag }
    if ($tips -notcontains $tag) { $tips += $tag }
    $zh.InputMethodTips.Clear()
    foreach ($t in $tips) { [void]$zh.InputMethodTips.Add($t) }
    Set-WinUserLanguageList $list -Force
    W ("langlist ok: " + ($tips -join " | "))
} catch {
    W ("langlist failed: " + $_.Exception.Message)
}

# 3) 部署 Rime（生成 build/ 索引）
function Deploy {
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = Join-Path $Dir "WeaselDeployer.exe"
    $psi.Arguments = "/deploy"
    $psi.UseShellExecute = $false
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    $psi.CreateNoWindow = $true
    $p = [System.Diagnostics.Process]::Start($psi)
    $null = $p.StandardOutput.ReadToEnd()
    $null = $p.StandardError.ReadToEnd()
    if (-not $p.WaitForExit(180000)) { $p.Kill(); W "deploy timeout" } else { W ("deploy exit " + $p.ExitCode) }
}
$schema = Join-Path $env:APPDATA "Rime\build\luna_pinyin_simp.schema.yaml"
for ($i = 1; $i -le 2; $i++) {
    $server = Get-Process WeaselServer -ErrorAction SilentlyContinue
    if ($server) { Stop-Process -Id $server.Id -Force -ErrorAction SilentlyContinue; Start-Sleep -Seconds 2; W "server stopped" }
    Deploy
    Start-Sleep -Seconds 2
    if ((Test-Path $schema) -and (Select-String -Path $schema -Pattern "mojibake_commit" -Quiet)) { W "build ok"; break }
    W "build missing mojibake, retry"
}
if (Test-Path $schema) {
    if (Select-String -Path $schema -Pattern "mojibake_commit" -Quiet) { W "verify ok" } else { W "verify FAILED: no lua_processor in build" }
} else { W "verify FAILED: no build dir" }

# 4) 起服务
try {
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = Join-Path $Dir "WeaselServer.exe"
    $psi.UseShellExecute = $true
    $psi.WindowStyle = "Hidden"
    [void][System.Diagnostics.Process]::Start($psi)
    W "server started"
} catch { W ("server start failed: " + $_.Exception.Message) }

# 5) 去掉引擎自带的品牌痕迹（控制面板条目、开始菜单目录）
$unPaths = @(
  "HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\Weasel",
  "HKLM:\SOFTWARE\WOW6432Node\Microsoft\Windows\CurrentVersion\Uninstall\Weasel",
  "HKCU:\SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall\Weasel"
)
foreach ($un in $unPaths) {
    if (Test-Path $un) {
        Set-ItemProperty -Path $un -Name DisplayName -Value "辷ｱ荳ｽ荳�蛻ｩ蠕ｷ蜆ｿ霎灘�･豕�" -ErrorAction SilentlyContinue
        Set-ItemProperty -Path $un -Name DisplayIcon -Value (Join-Path $Dir "alice.ico") -ErrorAction SilentlyContinue
        Set-ItemProperty -Path $un -Name Publisher   -Value "辷ｱ荳ｽ荳�蛻ｩ蠕ｷ蜆" -ErrorAction SilentlyContinue
        Set-ItemProperty -Path $un -Name DisplayVersion -Value "1.0.0" -ErrorAction SilentlyContinue
        W ("uninstall-entry rebranded: " + $un)
    }
}
try {
    $old = Join-Path $env:ProgramData "Microsoft\Windows\Start Menu\Programs\小狼毫输入法"
    if (Test-Path $old) { Remove-Item $old -Recurse -Force -ErrorAction SilentlyContinue; W "old start menu removed" }
} catch { }
W "done"
