import os, ctypes
os.environ.setdefault('OMP_NUM_THREADS', '2')
try:
    k = ctypes.windll.kernel32
    k.SetPriorityClass(k.GetCurrentProcess(), 0x40)   # IDLE_PRIORITY_CLASS
except Exception:
    pass
