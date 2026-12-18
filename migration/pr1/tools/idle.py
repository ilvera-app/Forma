"""run a command at Idle priority (children inherit), OMP_NUM_THREADS=2. usage: python idle.py cmd args..."""
import subprocess, sys, os
env = dict(os.environ, OMP_NUM_THREADS='2', NODE_PATH=(__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/tsmeasure/tools/node_modules'), TZ='UTC')
sys.exit(subprocess.run(sys.argv[1:], env=env, creationflags=0x40).returncode)
