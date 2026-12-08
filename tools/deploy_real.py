"""
用 librime 直接对真实用户目录做一次部署（WeaselDeployer /deploy 没反应时用这个）
用法：build\py32\python.exe build\deploy_real.py
"""
import ctypes as C
import os
import sys

WEASEL = r"C:\Program Files\Rime\weasel-0.17.4"
USERDIR = os.path.join(os.environ["APPDATA"], "Rime")

rime = C.CDLL(os.path.join(WEASEL, "rime.dll"))


class RimeTraits(C.Structure):
    _fields_ = [
        ("data_size", C.c_int),
        ("shared_data_dir", C.c_char_p),
        ("user_data_dir", C.c_char_p),
        ("distribution_name", C.c_char_p),
        ("distribution_code_name", C.c_char_p),
        ("distribution_version", C.c_char_p),
        ("app_name", C.c_char_p),
        ("modules", C.c_char_p),
        ("min_log_level", C.c_int),
        ("log_dir", C.c_char_p),
        ("prebuilt_data_dir", C.c_char_p),
        ("staging_dir", C.c_char_p),
    ]


def setup():
    for name, args, restype in [
        ("RimeSetup", [C.POINTER(RimeTraits)], None),
        ("RimeInitialize", [C.POINTER(RimeTraits)], None),
        ("RimeStartMaintenance", [C.c_bool], C.c_bool),
        ("RimeJoinMaintenanceThread", [], None),
        ("RimeFinalize", [], None),
    ]:
        f = getattr(rime, name)
        f.argtypes = args
        f.restype = restype

    t = RimeTraits()
    t.data_size = C.sizeof(RimeTraits)
    t.shared_data_dir = os.path.join(WEASEL, "data").encode()
    t.user_data_dir = USERDIR.encode()
    t.distribution_name = b"Rime"
    t.distribution_code_name = b"weasel"
    t.distribution_version = b"0.17.4"
    t.app_name = b"rime.mojibake.deploy"
    t.min_log_level = 2
    t.log_dir = os.environ.get("TEMP", ".").encode()
    rime.RimeSetup(C.byref(t))
    rime.RimeInitialize(C.byref(t))


def main():
    setup()
    print("start maintenance ...")
    ok = rime.RimeStartMaintenance(True)
    print("RimeStartMaintenance ->", bool(ok))
    rime.RimeJoinMaintenanceThread()
    print("maintenance done")
    rime.RimeFinalize()
    return 0


if __name__ == "__main__":
    sys.exit(main())
