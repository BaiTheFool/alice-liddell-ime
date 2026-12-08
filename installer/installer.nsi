!include "MUI2.nsh"
Unicode true
Name "辷ｱ荳ｽ荳�蛻ｩ蠕ｷ蜆ｿ霎灘�･豕�"
OutFile "dist\Alice-IME-1.0.0-setup.exe"
InstallDir "C:\Program Files\Rime\weasel-0.17.4"
RequestExecutionLevel admin
SetCompressor /SOLID lzma
!define MUI_ICON "alice.ico"
!define MUI_ABORTWARNING
!define MUI_WELCOMEPAGE_TITLE "欢迎使用辷ｱ荳ｽ荳�蛻ｩ蠕ｷ蜆ｿ霎灘�･豕�"
!define MUI_WELCOMEPAGE_TEXT "$\r$\n$\r$\n欢迎来到不可思议之国！$\r$\n这是一个输入法呢，切换到这个输入法之后，您可以输入中文，而打出来将会是……呵呵，一些比较有趣的东西。$\r$\n如果您想要恢复正常了，就试试按 Ctrl+Shift+M，反之亦然。$\r$\n点「下一步」继续。"
!define MUI_FINISHPAGE_TITLE "恭喜您了，您被选作了这个故事的主人公"
!define MUI_FINISHPAGE_TEXT "$\r$\n$\r$\n请按 Win+空格 或 Ctrl+Shift 切换到「辷ｱ荳ｽ荳�蛻ｩ」。$\r$\n直接输入中文就可以哦，打出来的内容会很有趣呢。$\r$\n再提醒一下吧，Ctrl+Shift+M 可以切回正常中文。$\r$\n……差不多要开幕了。什么开幕？……是故事要开始了哟。"
!define MUI_WELCOMEFINISHPAGE_BITMAP "assets\welcome.bmp"
!insertmacro MUI_PAGE_WELCOME
!insertmacro MUI_PAGE_INSTFILES
!undef MUI_WELCOMEFINISHPAGE_BITMAP
!define MUI_WELCOMEFINISHPAGE_BITMAP "assets\finish.bmp"
!insertmacro MUI_PAGE_FINISH
!insertmacro MUI_UNPAGE_CONFIRM
!insertmacro MUI_UNPAGE_INSTFILES
!insertmacro MUI_LANGUAGE "SimpChinese"

Section "Install"
  IfFileExists "$INSTDIR\WeaselServer.exe" have_engine
    SetOutPath "$PLUGINSDIR"
    File "weasel-installer.exe"
    ExecWait '"$PLUGINSDIR\weasel-installer.exe" /S' $0
    Sleep 5000
  have_engine:

  nsExec::ExecToLog '"$SYSDIR\taskkill.exe" /F /IM WeaselServer.exe'
  Sleep 1000

  SetOutPath "$INSTDIR"
  File "alice.ico"
  File "setup.ps1"
  File "uninstall.ps1"

  SetOutPath "$APPDATA\Rime\lua"
  File "mojibake_commit.lua"
  SetOutPath "$APPDATA\Rime"
  File "default.custom.yaml"
  File "luna_pinyin.custom.yaml"
  File "luna_pinyin_simp.custom.yaml"

  nsExec::ExecToLog 'powershell -NoProfile -ExecutionPolicy Bypass -File "$INSTDIR\setup.ps1"'

  WriteUninstaller "$INSTDIR\AliceUninstall.exe"
  CreateDirectory "$SMPROGRAMS\辷ｱ荳ｽ荳�蛻ｩ蠕ｷ蜆ｿ霎灘�･豕�"
  CreateShortcut "$SMPROGRAMS\辷ｱ荳ｽ荳�蛻ｩ蠕ｷ蜆ｿ霎灘�･豕�\卸载 辷ｱ荳ｽ荳�蛻ｩ.lnk" "$INSTDIR\AliceUninstall.exe"
SectionEnd

Section "Uninstall"
  nsExec::ExecToLog 'powershell -NoProfile -ExecutionPolicy Bypass -File "$INSTDIR\uninstall.ps1"'
  Delete "$SMPROGRAMS\辷ｱ荳ｽ荳�蛻ｩ蠕ｷ蜆ｿ霎灘�･豕�\卸载 辷ｱ荳ｽ荳�蛻ｩ.lnk"
  RMDir "$SMPROGRAMS\辷ｱ荳ｽ荳�蛻ｩ蠕ｷ蜆ｿ霎灘�･豕�"
  Delete "$INSTDIR\AliceUninstall.exe"
  Delete "$INSTDIR\setup.ps1"
  Delete "$INSTDIR\uninstall.ps1"
  Delete "$INSTDIR\alice.ico"
  Delete "$APPDATA\Rime\lua\mojibake_commit.lua"
SectionEnd
