import sys, faulthandler
faulthandler.dump_traceback_later(int(sys.argv[2]), exit=True)
sys.argv = ['fdtv.py', sys.argv[1]]
sys.path.insert(0, 'tv')
exec(open('tv/fdtv.py').read())
