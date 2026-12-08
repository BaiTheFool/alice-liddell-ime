# 爱丽丝·利德尔输入法

> 打拼音、正常选词，上屏出来的却是「另一个世界的样子」。

一个跑在 Windows 上的中文输入法外壳：引擎用 [Rime / 小狼毫](https://github.com/rime/weasel)，但我们把**上屏那一刻**的文字换成了乱码——也就是把中文字符的 UTF-8 字节，按 Shift_JIS(cp932) 的码表重新解一遍。

于是你输入 `nihao`，候选栏里是正常的「你好」，按空格上屏却变成 `菴�螂ｽ`。

![安装向导](docs/welcome.png)

---

## 它做了什么

- 输入、切分、词库、候选排序、全角标点，全部还是 Rime 那一套（luna_pinyin_simp）；
- 只在上屏（commit）的瞬间，用一个 Rime Lua 处理器（`lua_processor@*mojibake_commit`）把文本翻成乱码；
- 按 `Ctrl+Shift+M` 可以随时关掉/恢复转换，变回正常中文输入；
- 安装后在输入法列表里以独立条目出现：**爱丽丝·利德尔输入法**，小狼毫自己那条会被移除。

## 原理

```
「你好」 --UTF-8--> E4 BD A0 E5 A5 BD
                       ↓ 按 cp932 两字节一组查表
                    菴  �  螂  ｽ
```

- 一张 2 字节 → 1 字符的映射表覆盖 65536 种组合，编译进 Lua 里（约 133 KB）；
- cp932 里没有定义的字节对，会落到 `U+FFFD`（显示成 `�`）——这就是偶尔「缺一两个字」的原因；
- 也正因为如此，B 站之类把字节按日文字体渲染的场合，看着像日文，翻译过来反而能读。

## 安装

1. 下载 `Alice-IME-1.0.0-setup.exe`；
2. 双击，按提示安装（需要管理员权限，会装 Rime 引擎并注册输入法）；
3. `Win + 空格` 或 `Ctrl + Shift` 切到「爱丽丝·利德尔输入法」；
4. 打拼音、选词、上屏。

卸载：设置 → 应用 → 爱丽丝·利德尔输入法，或开始菜单里的卸载快捷方式。

> 系统要求：Windows 10 / 11 64 位。

## 目录结构

```
lua/mojibake_commit.lua      # 生成好的 Lua 处理器（含 133 KB 映射表，勿手改）
tools/build_lua.py           # 生成上面那个 Lua 的脚本
tools/deploy_real.py         # 开发用：直接调 librime 触发一次部署
tools/check_real.py          # 开发用：对真实安装做上屏回归
installer/installer.nsi      # NSIS 安装包脚本
installer/gen_nsi.py         # 生成 installer.nsi（文案、图标、两页竖图都在这）
installer/patch_mui.py       # 让完成页用独立竖图（MUI2 默认与欢迎页共用）
installer/setup.ps1          # 安装期：注册 TIP、改语言列表、部署索引
installer/uninstall.ps1      # 卸载期：反注册、清配置
installer/assets/            # 欢迎页 / 完成页竖图（164×314）
```

## 自己构建

1. 装 NSIS 3.10（可移植版即可）；
2. 从 [rime/weasel releases](https://github.com/rime/weasel/releases) 下载 `weasel-installer.exe`，放进 `installer/`；
3. `python installer/patch_mui.py`（给本地 NSIS 的 `Finish.nsh` 打补丁，只需一次）；
4. `python installer/gen_nsi.py && makensis installer.nsi`。

生成的安装包在 `installer/dist/`。

## 已知局限

- 托盘图标的右键菜单还是小狼毫的字样（那是引擎自己的资源，没改）；
- 安装包没有代码签名，首次运行会有 SmartScreen /「未知发布者」提示；
- 极少数字节对在 cp932 里没有定义，会显示成 `�`。

## 许可

本仓库里的脚本与 Lua 代码以 MIT 许可发布。

但它**捆绑并分发 Rime / 小狼毫（GPLv3）与 librime（BSD-3-Clause）**，因此整体分发需要遵守 GPLv3：保留版权声明、提供对应源码。详见 [rime/weasel](https://github.com/rime/weasel) 与 [rime/librime](https://github.com/rime/librime)。
