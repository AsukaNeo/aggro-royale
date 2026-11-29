"""Read-only look at the running game's memory: finds guest RAM and float triples."""
import ctypes, struct, os, pickle
from ctypes import wintypes as W
import numpy as np
k = ctypes.WinDLL("kernel32", use_last_error=True)
k.OpenProcess.restype = W.HANDLE
k.ReadProcessMemory.argtypes = [W.HANDLE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t)]
k.VirtualQueryEx.argtypes = [W.HANDLE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t]
k.VirtualQueryEx.restype = ctypes.c_size_t
class MBI(ctypes.Structure):
    _fields_ = [("Base", ctypes.c_void_p), ("Alloc", ctypes.c_void_p), ("AllocProt", W.DWORD), ("Part", W.WORD), ("Size", ctypes.c_size_t), ("State", W.DWORD), ("Protect", W.DWORD), ("Type", W.DWORD)]
T = r"F:\recomp\Aggressive Inline\thps2x-test"
def pid():
    return int(open(os.path.join(T, "live", "state.txt")).read().split()[0])
def handle():
    return k.OpenProcess(0x0410, False, pid())   # query, read only
def regions(h):
    a = 0; m = MBI(); out = []
    while k.VirtualQueryEx(h, ctypes.c_void_p(a), ctypes.byref(m), ctypes.sizeof(m)):
        base = m.Base or 0
        if m.State == 0x1000 and m.Protect & 0xCC and not m.Protect & 0x100:
            out.append((base, m.Size))
        a = base + m.Size
        if a >= 1 << 47: break
    return out
def read(h, a, n):
    b = ctypes.create_string_buffer(n); got = ctypes.c_size_t()
    k.ReadProcessMemory(h, ctypes.c_void_p(a), b, n, ctypes.byref(got))
    return b.raw[:got.value]
