"""Run a program on a hidden Windows desktop: python hidden.py SECONDS EXE ARGS...
No window goes to the user's screen. After SECONDS the script stops only the process tree that it started. Exit code: that of the program, 124 after a timeout."""
import ctypes as C, subprocess, sys
from ctypes import wintypes as W
k, u = C.WinDLL('kernel32', use_last_error=True), C.WinDLL('user32', use_last_error=True)
class SI(C.Structure):
    _fields_ = [('cb', W.DWORD), ('r', W.LPWSTR), ('desk', W.LPWSTR), ('title', W.LPWSTR)] + [(n, W.DWORD) for n in 'x y xs ys xc yc fill flags'.split()] + [('show', W.WORD), ('cb2', W.WORD), ('r2', C.c_void_p), ('i', W.HANDLE), ('o', W.HANDLE), ('e', W.HANDLE)]
class PI(C.Structure):
    _fields_ = [('p', W.HANDLE), ('t', W.HANDLE), ('pid', W.DWORD), ('tid', W.DWORD)]
class LIM(C.Structure):  # JOBOBJECT_EXTENDED_LIMIT_INFORMATION, 64 bit
    _fields_ = [('a', C.c_int64 * 2), ('flags', W.DWORD), ('rest', C.c_byte * 124)]
def ok(v):
    if not v: raise C.WinError(C.get_last_error())
    return v
u.CreateDesktopW.restype = k.CreateJobObjectW.restype = C.c_void_p
u.CreateDesktopW.argtypes = [W.LPCWSTR, C.c_void_p, C.c_void_p, W.DWORD, W.DWORD, C.c_void_p]
k.SetInformationJobObject.argtypes = [C.c_void_p, C.c_int, C.c_void_p, W.DWORD]
k.AssignProcessToJobObject.argtypes = [C.c_void_p, W.HANDLE]
k.TerminateJobObject.argtypes = [C.c_void_p, W.UINT]
name = 'hidden15'
desk = ok(u.CreateDesktopW(name, None, None, 0, 0x10000000, None))
job = ok(k.CreateJobObjectW(None, None)); lim = LIM(); lim.flags = 0x2000; assert C.sizeof(LIM) == 144  # kill the tree when this script ends
ok(k.SetInformationJobObject(job, 9, C.byref(lim), 144))
si, pi = SI(), PI(); si.cb = C.sizeof(SI); si.desk = name
ok(k.CreateProcessW(None, C.create_unicode_buffer(subprocess.list2cmdline(sys.argv[2:])), None, None, False, 0x08000004, None, None, C.byref(si), C.byref(pi)))
ok(k.AssignProcessToJobObject(job, pi.p)); k.ResumeThread(pi.t); print('pid', pi.pid, flush=True)
code = W.DWORD(124)
if k.WaitForSingleObject(pi.p, int(float(sys.argv[1]) * 1000)) == 0: k.GetExitCodeProcess(pi.p, C.byref(code))
else: k.TerminateJobObject(job, 124)
sys.exit(code.value)
