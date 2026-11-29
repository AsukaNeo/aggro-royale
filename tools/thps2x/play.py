"""Plays the dev build with nobody at it: a scripted pad, shots taken from the window.
  play.py start TAG        launch, without taking the focus
  play.py press a down:300 lleft+x:800   append presses (button[+button][:hold ms])
  play.py shot NAME        save live/NAME.png
  play.py alive            is it running; last log lines
  play.py stop             close my test process
"""
import ctypes, os, subprocess, sys, time
from ctypes import wintypes as W
T = r"F:\recomp\Aggressive Inline\thps2x-test"
REL = r"F:\recomp\Aggressive Inline\aggro-royale\build-menu\Release"
EXE = os.path.join(REL, "aggro_royale.exe")
LIVE = os.path.join(T, "live")
STATE = os.path.join(LIVE, "state.txt")
u = ctypes.WinDLL("user32", use_last_error=True); g = ctypes.WinDLL("gdi32"); k = ctypes.WinDLL("kernel32")
u.SetProcessDPIAware()
u.PrintWindow.argtypes = [W.HWND, W.HDC, W.UINT]
u.GetDC.argtypes = [W.HWND]; u.GetDC.restype = W.HDC
u.ReleaseDC.argtypes = [W.HWND, W.HDC]
g.CreateCompatibleDC.argtypes = [W.HDC]; g.CreateCompatibleDC.restype = W.HDC
g.CreateCompatibleBitmap.argtypes = [W.HDC, ctypes.c_int, ctypes.c_int]; g.CreateCompatibleBitmap.restype = W.HBITMAP
g.SelectObject.argtypes = [W.HDC, W.HGDIOBJ]; g.SelectObject.restype = W.HGDIOBJ
g.GetDIBits.argtypes = [W.HDC, W.HBITMAP, W.UINT, W.UINT, ctypes.c_void_p, ctypes.c_void_p, W.UINT]
g.DeleteObject.argtypes = [W.HGDIOBJ]; g.DeleteDC.argtypes = [W.HDC]
u.SetWindowPos.argtypes = [W.HWND, W.HWND, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_int, W.UINT]
k.OpenProcess.restype = W.HANDLE


def state():
    pid, tag = open(STATE).read().split()
    return int(pid), tag


def running(pid):
    h = k.OpenProcess(0x1000, False, pid)
    if not h:
        return False
    code = W.DWORD()
    k.GetExitCodeProcess(W.HANDLE(h), ctypes.byref(code))
    k.CloseHandle(W.HANDLE(h))
    return code.value == 259


def window(pid):
    found = []
    def cb(h, _):
        p = W.DWORD()
        u.GetWindowThreadProcessId(h, ctypes.byref(p))
        if p.value == pid and u.IsWindowVisible(h):
            found.append(h)
        return True
    u.EnumWindows(ctypes.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM)(cb), 0)
    return found[0] if found else None


def start(tag, extra):
    subprocess.run(["tasklist"], capture_output=True)
    if subprocess.run(["tasklist", "/FI", "IMAGENAME eq aggro_royale.exe"], capture_output=True, text=True).stdout.count("aggro_royale"):
        sys.exit("a game is already running; leaving it alone")
    pad = os.path.join(LIVE, tag + ".pad"); open(pad, "w").close()
    env = dict(os.environ, RECOMP_MODS=T + r"\!levels-menu;" + T + r"\mod", AR_SCENE_LOG="1", RECOMP_FOCUS_PAUSE="0",
               RECOMP_INI=T + r"\tools\test.ini", RECOMP_PAD_LIVE=pad)
    for kv in extra:
        a, b = kv.split("=", 1); env[a] = b
    si = subprocess.STARTUPINFO(); si.dwFlags = 1; si.wShowWindow = 4      # SW_SHOWNOACTIVATE
    log = open(os.path.join(T, tag + ".log"), "wb")
    p = subprocess.Popen([EXE], cwd=REL, env=env, stdout=log, stderr=log, startupinfo=si, creationflags=0x00000208)
    open(STATE, "w").write("%d %s" % (p.pid, tag))
    for _ in range(40):
        h = window(p.pid)
        if h:
            u.SetWindowPos(h, 1, 0, 0, 0, 0, 0x13)     # bottom, no move, no size, no activate
            break
        time.sleep(.25)
    print("pid", p.pid, "window", bool(h), "foreground is mine:", u.GetForegroundWindow() == h)


def shot(name):
    from PIL import Image
    pid, _ = state()
    h = window(pid)
    if not h:
        sys.exit("no window")
    r = W.RECT(); u.GetClientRect(h, ctypes.byref(r)); w, ht = r.right, r.bottom
    d = u.GetDC(h); m = g.CreateCompatibleDC(d); b = g.CreateCompatibleBitmap(d, w, ht); g.SelectObject(m, b)
    ok = u.PrintWindow(h, m, 3)                         # client area, render full content
    head = (ctypes.c_uint32 * 10)(40, w, -ht & 0xFFFFFFFF, 1 | 32 << 16, 0, 0, 0, 0, 0, 0)
    px = ctypes.create_string_buffer(w * ht * 4)
    g.GetDIBits(m, b, 0, ht, px, head, 0)
    g.DeleteObject(b); g.DeleteDC(m); u.ReleaseDC(h, d)
    path = os.path.join(LIVE, name + ".png")
    Image.frombuffer("RGBA", (w, ht), px, "raw", "BGRA", 0, 1).convert("RGB").save(path)
    print(path, w, ht, "printwindow", ok)


def main():
    c = sys.argv[1]
    if c == "start":
        start(sys.argv[2], sys.argv[3:])
        return
    pid, tag = state()
    if c == "press":
        with open(os.path.join(LIVE, tag + ".pad"), "a") as f:
            f.write("".join(a + "\n" for a in sys.argv[2:]))
    elif c == "shot":
        shot(sys.argv[2])
    elif c == "alive":
        print("running" if running(pid) else "exited", pid)
        print("".join(open(os.path.join(T, tag + ".log"), errors="replace").readlines()[-int(sys.argv[2]) if len(sys.argv) > 2 else -6:]))
    elif c == "stop":
        if running(pid):
            subprocess.run(["taskkill", "/PID", str(pid), "/F"], capture_output=True)
            print("stopped", pid)


main()
