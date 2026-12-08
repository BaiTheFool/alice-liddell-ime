# -*- coding: utf-8 -*-
"""生成 mojibake_commit.lua（乱码输入法的 Rime Lua 处理器）。

语义必须与 mojibake.py / mojibake.html 完全一致，即：
    text.encode("utf-8").decode("cp932", errors="replace")

CPython 的 cp932 解码器是"流式"的，遇到未定义的字节对只吃一个字节：
  · b <= 0x7F            -> 单字节解码（= 本身）
  · 0xA1 <= b <= 0xDF    -> 单字节解码（半角片假名 U+FF61..U+FF9F）
  · b 是前导字节(81-9F,E0-FC) 且下一字节是合法尾字节(40-7E,80-FC)
        -> 若该字节对有定义，吃掉两个字节输出一个字符
           若未定义，只吃前导字节，输出一个 U+FFFD，尾字节留给下一轮
  · 其余                 -> 输出 U+FFFD，吃一个字节

所以 Lua 侧只需要两张表：单字节表(256 项) 与"已定义字节对"表
（未定义项用空串占位，Lua 里遇到空串就按"只吃一个字节"处理）。

表打包成一个字符串 SRC：每项固定 3 字节（UTF-8 字节 + \\0 补齐），
下标 0..255 为单字节表，256.. 为按 (前导字节, 尾字节) 顺序的双字节表。
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "lua", "mojibake_commit.lua")

LEADS = list(range(0x81, 0xA0)) + list(range(0xE0, 0xFD))
TRAILS = list(range(0x40, 0x7F)) + list(range(0x80, 0xFD))

FFFD = "\ufffd"


def dec_single(b):
    return bytes([b]).decode("cp932", errors="replace")


def dec_pair(b1, b2):
    return bytes([b1, b2]).decode("cp932", errors="replace")


def slot(text):
    """把一个条目打成 3 字节槽位。空串表示"未定义字节对"。"""
    if text == "":
        return b"\x00\x00\x00"
    raw = text.encode("utf-8")
    assert len(raw) <= 3, (text, raw)
    assert b"\x00" not in raw, (text, raw)
    return raw + b"\x00" * (3 - len(raw))


def build_blob():
    blob = bytearray()
    singles = []
    for b in range(256):
        s = dec_single(b)
        singles.append(s)
        if b == 0:
            blob += b"\x00\x00\x00"   # NUL 字符，Lua 侧单独特判
        else:
            blob += slot(s)
    defined, undefined = 0, 0
    for lead in LEADS:
        for trail in TRAILS:
            s = dec_pair(lead, trail)
            if len(s) == 1:
                defined += 1
            else:
                # 未定义：CPython 只吃前导字节，尾字节留到下一轮
                undefined += 1
                s = ""
            blob += slot(s)
    return bytes(blob), singles, defined, undefined


def lua_string_literal(blob):
    return '"' + "".join("\\%d" % b for b in blob) + '"'


LUA_BODY = r'''
-- =====================================================================
--  mojibake_commit.lua  ——  「乱码输入法」的 Rime Lua 处理器
--  打字、选词、候选框全部正常，只在**上屏那一刻**把文字换成乱码。
--  乱码 = 文本的 utf-8 字节被当成 Shift_JIS(cp932) 解码的结果。
--  纯 Lua 5.1 语法，不依赖 utf8 / bit / string.pack 等新库。
--  本文件由 build/build_lua.py 生成，请勿手改。
-- =====================================================================
local SRC = %(blob)s

local FFFD = "\239\191\189"   -- U+FFFD

-- ---------- 建表 ----------
local TRAILS, LEADS = {}, {}
for b = 0x40, 0x7E do TRAILS[#TRAILS + 1] = b end
for b = 0x80, 0xFC do TRAILS[#TRAILS + 1] = b end
for b = 0x81, 0x9F do LEADS[#LEADS + 1] = b end
for b = 0xE0, 0xFC do LEADS[#LEADS + 1] = b end

-- 取出第 i 个槽位；空串表示"该字节对在 cp932 里没有定义"
local function slot(i)
  if i == 0 then return "\0" end
  local s = SRC:sub(i * 3 + 1, i * 3 + 3)
  local z = s:find("\0", 1, true)
  if z then s = s:sub(1, z - 1) end
  return s
end

local SINGLE = {}
for b = 0, 255 do SINGLE[b] = slot(b) end

local PAIR = {}
do
  local i = 256
  for li = 1, #LEADS do
    local base = LEADS[li] * 256
    for ti = 1, #TRAILS do
      PAIR[base + TRAILS[ti]] = slot(i)
      i = i + 1
    end
  end
end

local function is_lead(b)
  return (b >= 0x81 and b <= 0x9F) or (b >= 0xE0 and b <= 0xFC)
end

local function is_trail(b)
  return (b >= 0x40 and b <= 0x7E) or (b >= 0x80 and b <= 0xFC)
end

-- ---------- 转换 ----------
local function convert(s)
  if not s or s == "" then return s end
  local out, n = {}, 0
  local len = #s
  local i = 1
  while i <= len do
    local b = s:byte(i)
    local ch, step = nil, 1
    if is_lead(b) and i < len and is_trail(s:byte(i + 1)) then
      local p = PAIR[b * 256 + s:byte(i + 1)]
      if p ~= "" then ch, step = p, 2 end
    end
    if not ch then
      local one = SINGLE[b]
      if one ~= "" then ch = one end
    end
    if not ch then ch = FFFD end
    n = n + 1
    out[n] = ch
    i = i + step
  end
  return table.concat(out)
end

-- ---------- 读候选词 ----------
local function try(f)
  local ok, v = pcall(f)
  if ok then return v end
  return nil
end

local function back_segment(ctx)
  local comp = ctx.composition
  if not comp then return nil end
  return try(function() return comp:back() end)
end

local function cand_text(ctx, idx)
  local seg = back_segment(ctx)
  if not seg then return nil end
  local cand = try(function() return seg:get_candidate_at(idx) end)
  if cand then return cand.text end
  return nil
end

local function selected_text(ctx)
  local seg = back_segment(ctx)
  if not seg then return nil end
  local idx = try(function() return seg.selected_index end)
  if type(idx) ~= "number" or idx < 0 then idx = 0 end
  return cand_text(ctx, idx)
end

local function menu_count(ctx)
  local seg = back_segment(ctx)
  if not seg then return 0 end
  local menu = try(function() return seg.menu end)
  if not menu then return 0 end
  local n = try(function() return menu:candidate_count() end)
  if type(n) ~= "number" then return 0 end
  return n
end

-- ---------- 标点：自己上屏，绕过 Rime 的 punctuator，让标点也变乱码 ----------
local PUNCT = {
  period = "\227\128\130",       -- 。
  comma = "\239\188\140",        -- ，
  question = "\239\188\159",     -- ？
  exclam = "\239\188\129",       -- ！
  colon = "\239\188\154",        -- ：
  semicolon = "\239\188\155",    -- ；
  slash = "\227\128\129",        -- 、
  asciitilde = "\239\189\158",   -- ～
}

-- ---------- 上屏 ----------
local function emit(env, ctx, text)
  if not text or text == "" then return 2 end
  env.engine:commit_text(convert(text))
  ctx:clear()
  return 1
end

local function func(key, env)
  local ctx = env.engine.context

  -- 开关：Ctrl+Shift+M 切换，关掉后与原生输入法完全一致
  if try(function() return ctx:get_option("mojibake_off") end) then
    return 2
  end

  -- 英文模式（ascii_mode）下不管，保持原样
  if try(function() return ctx:get_option("ascii_mode") end) then
    return 2
  end

  local rep = try(function() return key:repr() end)
  if type(rep) ~= "string" or rep == "" then return 2 end
  local punct = PUNCT[rep]

  if not ctx:is_composing() then
    -- 不在组词中：只接管标点，其余按键一律放行
    if punct then
      env.engine:commit_text(convert(punct))
      return 1
    end
    return 2
  end

  -- 组词中
  if rep == "space" then
    return emit(env, ctx, selected_text(ctx) or ctx.input)
  elseif rep == "Return" then
    local t = ctx.input
    if not t or t == "" then t = selected_text(ctx) end
    return emit(env, ctx, t)
  elseif rep:match("^%%d$") then
    -- Rime 选词键 1..9 对应候选 1..9，"0" 对应第 10 个
    local idx = tonumber(rep)
    if idx == 0 then idx = 9 else idx = idx - 1 end
    local t = cand_text(ctx, idx)
    if t then return emit(env, ctx, t) end
    return 2   -- 越界就交回给 Rime 自己
  elseif punct then
    return emit(env, ctx, (selected_text(ctx) or ctx.input) .. punct)
  end

  return 2
end

-- ---------- librime-lua 的接口约定 ----------
-- 方案里写 lua_processor@*mojibake_commit 时，rime 会 require("mojibake_commit"),
-- 然后调用返回表里的 func(key, env)；返回值 0=rejected 1=accepted 2=noop。
local M = {
  convert = convert,
  func = func,
}

-- init 可选，这里留个入口，方便以后加状态
function M.init(env) end

return M
'''

def main():
    blob, singles, defined, undefined = build_blob()
    text = LUA_BODY % {"blob": lua_string_literal(blob)}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("singles=256  pairs_defined=%d  pairs_undefined=%d" % (defined, undefined))
    print("blob bytes: %d ; lua file: %d bytes" % (len(blob), os.path.getsize(OUT)))
    # 单字节表小抄
    odd = [(b, singles[b]) for b in range(0x80, 0x100) if singles[b] in ("\ufffd",)]
    print("undefined single bytes:", ", ".join("0x%02X" % b for b, _ in odd))
    print("wrote", OUT)


if __name__ == "__main__":
    sys.exit(main())
