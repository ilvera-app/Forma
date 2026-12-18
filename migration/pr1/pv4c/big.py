"""launcher: run rust_p2.py in a thread with a big stack and a high recursion limit (deep symbolic terms of the unrolled table loops)"""
import sys, threading, runpy
sys.setrecursionlimit(1000000)
threading.stack_size(128 * 1024 * 1024)
sys.argv = ['rust_p2.py'] + sys.argv[1:]
err = []
def go():
    try: runpy.run_path('rust_p2.py', run_name='__main__')
    except SystemExit: pass
    except BaseException as e:
        import traceback; traceback.print_exc()
t = threading.Thread(target=go); t.start(); t.join()
