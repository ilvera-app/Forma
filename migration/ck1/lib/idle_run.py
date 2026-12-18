"""run a command at Idle priority: python idle_run.py cmd args... (CPU rule)"""
import sys, subprocess, ctypes
subprocess.run(sys.argv[1:], check=False) if not ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x40) is None else None
