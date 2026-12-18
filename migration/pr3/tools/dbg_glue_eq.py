"""PR3 debug: like dbg_glue.py, plus: when an inv check with inv_eqn(x,y) is not unsat, write simplified x and y (after the EQ substitution)."""
import sys, os
exec(open((__import__('os').environ.get('FORMA_MIGRATION_ROOT', __import__('pathlib').Path(__file__).resolve().parents[2].as_posix()) + '/pr3/tools/dbg_glue.py')).read().replace("runpy.run_path(", "_install_eqdump()\nrunpy.run_path(").replace('"""PR3 debug', '"""(inner) PR3 debug', 1).replace("import sys, os, time, runpy", "import sys, os, time, runpy\nfrom dbg_eqdump import _install_eqdump", 1))
