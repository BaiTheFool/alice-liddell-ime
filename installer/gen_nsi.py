# -*- coding: utf-8 -*-
"""生成 installer.nsi（UTF-8 with BOM，CRLF）。"""
import io

BS = chr(92)
NL = "$" + BS + "r" + "$" + BS + "n"

# 产品名（乱码形态）。用户给定的字面量：
NAME = "辷ｱ荳ｽ荳�蛻ｩ蠕ｷ蜆ｿ霎灘�･豕�"
# 「爱丽丝·利德尔」的乱码前缀
CUT = NAME.index("ｿ") if "ｿ" in NAME else 8
SHORT = NAME[:8]

wt_title = "欢迎使用" + NAME
wtxt = NL + NL.join([
    "",
    "欢迎来到不可思议之国！",
    "这是一个输入法呢，切换到这个输入法之后，您可以输入中文，而打出来将会是……呵呵，一些比较有趣的东西。",
    "如果您想要恢复正常了，就试试按 Ctrl+Shift+M，反之亦然。",
    "点「下一步」继续。",
])

ft_title = "恭喜您了，您被选作了这个故事的主人公"
ftxt = NL + NL.join([
    "",
    "请按 Win+空格 或 Ctrl+Shift 切换到「%s」。" % SHORT,
    "直接输入中文就可以哦，打出来的内容会很有趣呢。",
    "再提醒一下吧，Ctrl+Shift+M 可以切回正常中文。",
    "……差不多要开幕了。什么开幕？……是故事要开始了哟。",
])

L = []
L.append('!include "MUI2.nsh"')
L.append("Unicode true")
L.append('Name "%s"' % NAME)
L.append('OutFile "dist\\Alice-IME-1.0.0-setup.exe"')
L.append('InstallDir "C:\\Program Files\\Rime\\weasel-0.17.4"')
L.append("RequestExecutionLevel admin")
L.append("SetCompressor /SOLID lzma")
L.append('!define MUI_ICON "alice.ico"')
L.append("!define MUI_ABORTWARNING")
L.append('!define MUI_WELCOMEPAGE_TITLE "%s"' % wt_title)
L.append('!define MUI_WELCOMEPAGE_TEXT "%s"' % wtxt)
L.append('!define MUI_FINISHPAGE_TITLE "%s"' % ft_title)
L.append('!define MUI_FINISHPAGE_TEXT "%s"' % ftxt)
L.append('!define MUI_WELCOMEFINISHPAGE_BITMAP "assets\\welcome.bmp"')
L.append("!insertmacro MUI_PAGE_WELCOME")
L.append("!insertmacro MUI_PAGE_INSTFILES")
L.append("!undef MUI_WELCOMEFINISHPAGE_BITMAP")
L.append('!define MUI_WELCOMEFINISHPAGE_BITMAP "assets\\finish.bmp"')
L.append("!insertmacro MUI_PAGE_FINISH")
L.append("!insertmacro MUI_UNPAGE_CONFIRM")
L.append("!insertmacro MUI_UNPAGE_INSTFILES")
L.append('!insertmacro MUI_LANGUAGE "SimpChinese"')
L.append("")
L += [
    'Section "Install"',
    '  IfFileExists "$INSTDIR\\WeaselServer.exe" have_engine',
    '    SetOutPath "$PLUGINSDIR"',
    '    File "weasel-installer.exe"',
    '    ExecWait \'"$PLUGINSDIR\\weasel-installer.exe" /S\' $0',
    "    Sleep 5000",
    "  have_engine:",
    "",
    '  nsExec::ExecToLog \'"$SYSDIR\\taskkill.exe" /F /IM WeaselServer.exe\'',
    "  Sleep 1000",
    "",
    '  SetOutPath "$INSTDIR"',
    '  File "alice.ico"',
    '  File "setup.ps1"',
    '  File "uninstall.ps1"',
    "",
    '  SetOutPath "$APPDATA\\Rime\\lua"',
    '  File "mojibake_commit.lua"',
    '  SetOutPath "$APPDATA\\Rime"',
    '  File "default.custom.yaml"',
    '  File "luna_pinyin.custom.yaml"',
    '  File "luna_pinyin_simp.custom.yaml"',
    "",
    '  nsExec::ExecToLog \'powershell -NoProfile -ExecutionPolicy Bypass -File "$INSTDIR\\setup.ps1"\'',
    "",
    '  WriteUninstaller "$INSTDIR\\AliceUninstall.exe"',
    '  CreateDirectory "$SMPROGRAMS\\%s"' % NAME,
    '  CreateShortcut "$SMPROGRAMS\\%s\\卸载 %s.lnk" "$INSTDIR\\AliceUninstall.exe"' % (NAME, SHORT),
    "SectionEnd",
    "",
    'Section "Uninstall"',
    '  nsExec::ExecToLog \'powershell -NoProfile -ExecutionPolicy Bypass -File "$INSTDIR\\uninstall.ps1"\'',
    '  Delete "$SMPROGRAMS\\%s\\卸载 %s.lnk"' % (NAME, SHORT),
    '  RMDir "$SMPROGRAMS\\%s"' % NAME,
    '  Delete "$INSTDIR\\AliceUninstall.exe"',
    '  Delete "$INSTDIR\\setup.ps1"',
    '  Delete "$INSTDIR\\uninstall.ps1"',
    '  Delete "$INSTDIR\\alice.ico"',
    '  Delete "$APPDATA\\Rime\\lua\\mojibake_commit.lua"',
    "SectionEnd",
]

txt = "\r\n".join(L) + "\r\n"
io.open("installer.nsi", "w", encoding="utf-8-sig", newline="").write(txt)
print("name :", ascii(NAME))
print("short:", ascii(SHORT))
print("bytes:", len(txt.encode("utf-8")))
