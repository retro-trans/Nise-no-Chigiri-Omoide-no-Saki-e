"""Start/stop this project's own muted PPSSPP (never touches another instance).
  python tools/emu.py start [iso] | stop
  NC_EMU=headless (default, no window, port 46710; headless_2 = 46511 ...) or NC_EMU=ppsspp (window, port 45897)"""
import os, shutil, subprocess, sys, time, glob
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INST = os.environ.get("NC_EMU", "headless"); HEADLESS = INST.startswith("headless")
PORT = 45897 if not HEADLESS else 46710 + (int(INST.split("_")[1]) - 1 if "_" in INST else 0)
E = os.path.join(ROOT, "work", "emulator")
EXE = os.path.join(E, "headless", "PPSSPPHeadless.exe") if HEADLESS else os.path.join(E, INST, "PPSSPPWindows64.exe")
PID = os.path.join(E, "owned-pid-%s.txt" % INST)
def port_owner(port):
    """process id listening on the port, or None"""
    for l in subprocess.run(["netstat", "-ano", "-p", "TCP"], capture_output=True, text=True).stdout.splitlines():
        f = l.split()
        if len(f) == 5 and f[3] == "LISTENING" and f[1].endswith(":%d" % port): return f[4]
def check_owned():
    """Refuse to talk to an emulator that this project did not start."""
    own = open(PID).read().strip() if os.path.exists(PID) else None; o = port_owner(PORT)
    if o is None: raise OSError("nothing listens on port %d" % PORT)
    if o != own: sys.exit("port %d belongs to process %s, not to this project's emulator (%s): not touching it" % (PORT, o, own))
def alive(pid):
    """pid runs and is this project's emulator (full path compared)"""
    import ctypes; k = ctypes.windll.kernel32; h = k.OpenProcess(0x1000, False, int(pid))
    if not h: return False
    b = ctypes.create_unicode_buffer(1024); n = ctypes.c_ulong(1024); ok = k.QueryFullProcessImageNameW(h, 0, b, ctypes.byref(n))
    c = ctypes.c_ulong(); k.GetExitCodeProcess(h, ctypes.byref(c)); k.CloseHandle(h)
    return bool(ok) and c.value == 259 and os.path.normcase(b.value) == os.path.normcase(EXE)
def stop():
    if not os.path.exists(PID): return
    pid = open(PID).read().strip()
    if alive(pid):
        subprocess.run(["taskkill", "/F", "/PID", pid], capture_output=True)
        for _ in range(40):
            if not alive(pid): break
            time.sleep(0.1)
        else: sys.exit("could not stop pid " + pid)
        print("stopped", pid)
    os.remove(PID)
def start(iso):
    stop()
    for _ in range(20):
        if not port_owner(PORT): break
        time.sleep(.3)
    if port_owner(PORT): sys.exit("port %d is in use by another process; set NC_EMU=headless_2 ..." % PORT)
    si = subprocess.STARTUPINFO(); si.dwFlags = 1; si.wShowWindow = 4
    cmd = [EXE, os.path.abspath(iso)]; out = None
    if HEADLESS:
        ms = os.path.join(E, "headless", ("fresh_" if os.environ.get("NC_FRESH") else "ms_") + INST)
        if os.environ.get("NC_FRESH"): shutil.rmtree(ms, ignore_errors=True)       # clean test memory stick, never the ordinary one
        os.makedirs(ms, exist_ok=True)
        cmd = [EXE, "--graphics=" + os.environ.get("NC_GFX", "vulkan"), "--memstick=" + ms, "--debugger-run=%d" % PORT, "--realtime", "--speed=" + os.environ.get("NC_SPEED", "600"), "--timeout-wall=5400", "--log", "--loglevel=2"] + (["--state=" + os.environ["NC_STATE"]] if os.environ.get("NC_STATE") else []) + [cmd[1]]
        out = open(os.path.join(E, "headless", INST + ".log"), "wb")
    p = subprocess.Popen(cmd, startupinfo=si, creationflags=0x08000208 if HEADLESS else 0x208, close_fds=True, stdin=subprocess.DEVNULL, stdout=out, stderr=out)
    open(PID, "w").write(str(p.pid)); print("pid", p.pid, "port", PORT)
if __name__ == "__main__":
    if sys.argv[1] == "stop": stop()
    else: start(sys.argv[2] if len(sys.argv) > 2 else glob.glob(os.path.join(ROOT, "*(Japan)*.iso"))[0])
