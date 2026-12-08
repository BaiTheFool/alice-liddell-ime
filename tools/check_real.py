"""对真实安装（C:\\Program Files\\Rime\\weasel-0.17.4 + %APPDATA%\\Rime）跑一次上屏测试"""
import ctypes as C
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_engine import RimeTraits, RimeCommit, to_mojibake  # noqa: E402

WEASEL = r"C:\Program Files\Rime\weasel-0.17.4"
USERDIR = os.path.join(os.environ["APPDATA"], "Rime")
XK_RETURN = 0xFF0D
XK_ESCAPE = 0xFF1B

rime = C.CDLL(os.path.join(WEASEL, "rime.dll"))
for name, args, ret in [
    ("RimeSetup", [C.POINTER(RimeTraits)], None),
    ("RimeInitialize", [C.POINTER(RimeTraits)], None),
    ("RimeFinalize", [], None),
    ("RimeCreateSession", [], C.c_void_p),
    ("RimeDestroySession", [C.c_void_p], None),
    ("RimeSelectSchema", [C.c_void_p, C.c_char_p], C.c_int),
    ("RimeProcessKey", [C.c_void_p, C.c_int, C.c_int], C.c_int),
    ("RimeGetCommit", [C.c_void_p, C.POINTER(RimeCommit)], C.c_int),
    ("RimeSetOption", [C.c_void_p, C.c_char_p, C.c_int], None),
    ("RimeFreeCommit", [C.POINTER(RimeCommit)], None),
]:
    f = getattr(rime, name)
    f.argtypes = args
    f.restype = ret

traits = RimeTraits()
traits.data_size = C.sizeof(RimeTraits)
traits.shared_data_dir = os.path.join(WEASEL, "data").encode()
traits.user_data_dir = USERDIR.encode()
traits.distribution_name = b"Rime"
traits.distribution_code_name = b"weasel"
traits.distribution_version = b"0.17.4"
traits.app_name = b"rime.mojibake.check"
traits.min_log_level = 2
traits.log_dir = os.environ.get("TEMP", ".").encode()

rime.RimeSetup(C.byref(traits))
rime.RimeInitialize(C.byref(traits))


def commit(sid):
    c = RimeCommit()
    c.data_size = C.sizeof(RimeCommit)
    if rime.RimeGetCommit(sid, C.byref(c)) and c.text:
        s = c.text.decode("utf-8", "replace")
        rime.RimeFreeCommit(C.byref(c))
        return s
    return ""


def run(sid, keys, mojibake):
    rime.RimeSetOption(sid, b"mojibake_off", 0 if mojibake else 1)
    for ch in keys:
        rime.RimeProcessKey(sid, ord(ch), 0)
    rime.RimeProcessKey(sid, 0x20, 0)
    out = commit(sid)
    rime.RimeProcessKey(sid, XK_ESCAPE, 0)
    commit(sid)
    return out


try:
    sid = rime.RimeCreateSession()
    if not sid:
        print("no session")
        sys.exit(1)
    ok = rime.RimeSelectSchema(sid, b"luna_pinyin_simp")
    print("select schema ->", ok)

    fail = 0
    for word in ["shijie", "nihao", "chifan", "pengyou"]:
        plain = run(sid, word, False)
        got = run(sid, word, True)
        want = to_mojibake(plain) if plain and not plain.isascii() else plain
        good = got == want
        fail += 0 if good else 1
        print("%-9s 原生 %-8s 乱码 %-22r %s" % (word, plain, got, "OK" if good else "FAIL want %r" % want))
    print("=== %s ===" % ("ALL OK" if fail == 0 else "FAILED %d" % fail))
finally:
    rime.RimeFinalize()
