"""Run in the existing Flask test environment."""
import sys,inspect,textwrap,itertools,json,ast
from pathlib import Path
src=Path(__file__).resolve().parents[3]/'perception/project/upstream/src'
sys.path.insert(0,str(src))
from flask.sessions import SessionInterface,SecureCookieSession
from flask import Flask
fn=SessionInterface.should_set_cookie
assert Path(inspect.getfile(fn)).resolve()==src/'flask/sessions.py'
source=textwrap.dedent(inspect.getsource(fn))
app=Flask(__name__)
outputs=[]
for modified,permanent,refresh in itertools.product([False,True],repeat=3):
    app.config['SESSION_REFRESH_EACH_REQUEST']=refresh
    session=SecureCookieSession()
    session.permanent=permanent
    session.modified=modified
    outputs.append(fn(app.session_interface,app,session))
print(json.dumps(dict(source=source,outputs=outputs)))


