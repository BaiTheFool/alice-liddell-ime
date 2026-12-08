# -*- coding: utf-8 -*-
"""让 MUI2 的完成页使用自己的竖图（默认它与欢迎页共用一张）。

改法：把 Finish.nsh 里对共用符号/文件名/守卫名的那几处，换成 finish 专用的。
只动一份本地副本，可重复执行（幂等）。
"""
import io, os

P = r"C:\Users\lenovo\Documents\deepseek-harness\default-workspace\mojibake-ime\build\nsis\nsis-3.10\Contrib\Modern UI 2\Pages\Finish.nsh"

s = io.open(P, encoding="utf-8", errors="strict", newline="").read()
orig = s

# 1) 守卫名改为 finish 专用，避免与欢迎页共用同一个 function
s = s.replace("!ifndef MUI_${MUI_PAGE_UNINSTALLER_PREFIX}WELCOMEFINISHPAGE_GUINIT",
              "!ifndef MUI_${MUI_PAGE_UNINSTALLER_PREFIX}WELCOMEFINISHPAGE_FINISH_GUINIT")
s = s.replace("!define MUI_${MUI_PAGE_UNINSTALLER_PREFIX}WELCOMEFINISHPAGE_GUINIT",
              "!define MUI_${MUI_PAGE_UNINSTALLER_PREFIX}WELCOMEFINISHPAGE_FINISH_GUINIT")

# 2) 完成页把图写到独立文件名
s = s.replace('File "/oname=$PLUGINSDIR\\modern-wizard.bmp" "${MUI_${MUI_PAGE_UNINSTALLER_PREFIX}WELCOMEFINISHPAGE_BITMAP}"',
              'File "/oname=$PLUGINSDIR\\modern-finish.bmp" "${MUI_${MUI_PAGE_UNINSTALLER_PREFIX}WELCOMEFINISHPAGE_BITMAP}"')

# 3) 完成页加载这个独立文件（只改 FinishPage 那一处）
s = s.replace("$mui.FinishPage.Image $PLUGINSDIR\\modern-wizard.bmp",
              "$mui.FinishPage.Image $PLUGINSDIR\\modern-finish.bmp")

if s == orig:
    print("no change (already patched?)")
else:
    io.open(P, "w", encoding="utf-8", newline="").write(s)
    print("patched Finish.nsh")
