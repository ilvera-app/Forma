# Reproduction ledger

Independent issue/revision comparisons.

A passing transition tests only the listed condition. No project was edited. Crash disappearance is counted separately from a positive output or predicate.

| Project | Issues | Submitted | Positive checks | Crash checks |
|---|---:|---:|---:|---:|
| Python-Markdown/markdown | 56 | 8 | 0 | 1 |
| andialbrecht/sqlparse | 66 | 9 | 1 | 3 |
| dateutil/dateutil | 2 | 0 | 0 | 0 |
| jmespath/jmespath.py | 19 | 1 | 0 | 1 |
| jsvine/markovify | 1 | 0 | 0 | 0 |
| mahmoud/boltons | 6 | 1 | 0 | 1 |
| pallets/click | 5 | 1 | 0 | 0 |
| pypa/packaging | 2 | 1 | 0 | 0 |
| python-attrs/attrs | 15 | 1 | 0 | 0 |
| python-babel/babel | 23 | 3 | 0 | 0 |
| python-jsonschema/jsonschema | 9 | 0 | 0 | 0 |
| tartley/colorama | 3 | 0 | 0 | 0 |

## Frozen checks that reproduced

### andialbrecht/sqlparse #284

[Issue](https://github.com/andialbrecht/sqlparse/issues/284) · [Base revision](https://github.com/andialbrecht/sqlparse/commit/e29fbf01a7eba050782eca3e0a3c250763ce23ac) · [Developer revision](https://github.com/andialbrecht/sqlparse/commit/31830af6355557ec159d2173b12ad1437f49b447)

The submitted relation was **completes**. It came from inline reported exception.

~~~python
from sqlparse import parse
observation = parse('select x as')
~~~

~~~text
Expected operand 'TypeError'
Before  TypeError
After  (<Statement 'select...' at 0xAB56F0>,)
~~~

Changed source paths reached during the action include `sqlparse/engine/grouping.py`.

### andialbrecht/sqlparse #359

[Issue](https://github.com/andialbrecht/sqlparse/issues/359) · [Base revision](https://github.com/andialbrecht/sqlparse/commit/d7a290c43708b3a743472db34e0519159d8ee134) · [Developer revision](https://github.com/andialbrecht/sqlparse/commit/097478e47fbc0423118f82a0a7b458c2e9dbea7b)

The submitted relation was **completes**. It came from inline reported exception.

~~~python
import sqlparse
observation = sqlparse.parse('SELECT @min_price:=MIN(price), @max_price:=MAX(price) FROM shop;')
~~~

~~~text
Expected operand 'IndexError'
Before  IndexError
After  (<Statement 'SELECT...' at 0xBA1AE0>,)
~~~

Changed source paths reached during the action include `sqlparse/engine/grouping.py`.

### andialbrecht/sqlparse #672

[Issue](https://github.com/andialbrecht/sqlparse/issues/672) · [Base revision](https://github.com/andialbrecht/sqlparse/commit/8ce446ed3f945f697a166551447f203510f25f2d) · [Developer revision](https://github.com/andialbrecht/sqlparse/commit/fac38cd03bea712e096222f16199a7482a4837da)

The submitted relation was **completes**. It came from reported exception.

~~~python
import sqlparse
import copy
ic_var_0 = 'SELECT * FROM adults WHERE age < 20'
ic_var_1 = sqlparse.parse(ic_var_0)[0]
observation = copy.deepcopy(ic_var_1)
~~~

~~~text
Expected operand 'TypeError'
Before  TypeError
After  <Statement 'SELECT...' at 0xBD2D30>
~~~

Changed source paths reached during the action include `sqlparse/tokens.py`.

### andialbrecht/sqlparse #772

[Issue](https://github.com/andialbrecht/sqlparse/issues/772) · [Base revision](https://github.com/andialbrecht/sqlparse/commit/5a24e36d19ae10e9663d379fd981b4a9c8d39f6d) · [Developer revision](https://github.com/andialbrecht/sqlparse/commit/8b0342730b2e53dcc7887e5b4563d479444ec0ba)

The submitted relation was **equal**. It came from expected transcript.

~~~python
import sqlparse
observation = sqlparse.format('SELECT 1/*bar*/ AS foo', strip_comments=True)
~~~

~~~text
Expected operand "'SELECT 1 AS foo'"
Before  'SELECT 1AS foo'
After  'SELECT 1 AS foo'
~~~

Changed source paths reached during the action include `sqlparse/engine/grouping.py`, `sqlparse/sql.py`.

### Python-Markdown/markdown #1705

[Issue](https://github.com/Python-Markdown/markdown/issues/1705) · [Base revision](https://github.com/Python-Markdown/markdown/commit/a4d442886060b28f5b51458b00c9c48ca27fe82c) · [Developer revision](https://github.com/Python-Markdown/markdown/commit/dc26ab5c5926bcce53bddf715c590511c8a55dce)

The submitted relation was **completes**. It came from reported exception.

~~~python
import markdown
from markdown.extensions import attr_list, toc
observation = markdown.markdown('#d {id}', extensions=[attr_list.AttrListExtension(), toc.TocExtension()])
~~~

~~~text
Expected operand 'TypeError'
Before  TypeError
After  '<h1 id="d">d</h1>'
~~~

Changed source paths reached during the action include `markdown/extensions/toc.py`.

### mahmoud/boltons #284

[Issue](https://github.com/mahmoud/boltons/issues/284) · [Base revision](https://github.com/mahmoud/boltons/commit/2c51dddb869eb7c0d05b4739d34406e20a0e03b8) · [Developer revision](https://github.com/mahmoud/boltons/commit/8177b933b418d91c7280909690f45589fbe004d2)

The submitted relation was **completes**. It came from inline reported exception.

~~~python
from boltons.dictutils import OrderedMultiDict
ic_var_0 = OrderedMultiDict()
ic_var_0.addlist(1, [])
ic_var_0.popall(2, None)
observation = ic_var_0.popall(1, None)
~~~

~~~text
Expected operand 'KeyError'
Before  KeyError
After  None
~~~

Changed source paths reached during the action include `boltons/dictutils.py`.

### jmespath/jmespath.py #65

[Issue](https://github.com/jmespath/jmespath.py/issues/65) · [Base revision](https://github.com/jmespath/jmespath.py/commit/5f2c698bedf6f9b97786a521830cff2bfaca1f06) · [Developer revision](https://github.com/jmespath/jmespath.py/commit/142dc2893d25bde693343e029b9b322a860e25d9)

The submitted relation was **completes**. It came from inline reported exception.

~~~python
import jmespath
jmespath.search('sort(@)', ['b', 'a', 'd', 'c'])
observation = jmespath.search('max(@)', ['b', 'a', 'd', 'c'])
~~~

~~~text
Expected operand 'JMESPathTypeError'
Before  JMESPathTypeError
After  'd'
~~~

Changed source paths reached during the action include `jmespath/functions.py`.

## All outcomes

| Issue | Probes | Decision | Category |
|---|---:|---|---|
| [andialbrecht/sqlparse #212](https://github.com/andialbrecht/sqlparse/issues/212) | 5 | hold |  |
| [andialbrecht/sqlparse #213](https://github.com/andialbrecht/sqlparse/issues/213) | 0 | hold |  |
| [andialbrecht/sqlparse #222](https://github.com/andialbrecht/sqlparse/issues/222) | 0 | hold |  |
| [andialbrecht/sqlparse #226](https://github.com/andialbrecht/sqlparse/issues/226) | 2 | still_failing | equal |
| [andialbrecht/sqlparse #230](https://github.com/andialbrecht/sqlparse/issues/230) | 0 | hold |  |
| [andialbrecht/sqlparse #273](https://github.com/andialbrecht/sqlparse/issues/273) | 0 | hold |  |
| [andialbrecht/sqlparse #277](https://github.com/andialbrecht/sqlparse/issues/277) | 0 | hold |  |
| [andialbrecht/sqlparse #283](https://github.com/andialbrecht/sqlparse/issues/283) | 1 | hold |  |
| [andialbrecht/sqlparse #284](https://github.com/andialbrecht/sqlparse/issues/284) | 16 | reproduced | completes |
| [andialbrecht/sqlparse #286](https://github.com/andialbrecht/sqlparse/issues/286) | 0 | hold |  |
| [andialbrecht/sqlparse #288](https://github.com/andialbrecht/sqlparse/issues/288) | 0 | hold |  |
| [andialbrecht/sqlparse #294](https://github.com/andialbrecht/sqlparse/issues/294) | 0 | hold |  |
| [andialbrecht/sqlparse #296](https://github.com/andialbrecht/sqlparse/issues/296) | 0 | hold |  |
| [andialbrecht/sqlparse #297](https://github.com/andialbrecht/sqlparse/issues/297) | 0 | hold |  |
| [andialbrecht/sqlparse #315](https://github.com/andialbrecht/sqlparse/issues/315) | 0 | hold |  |
| [andialbrecht/sqlparse #324](https://github.com/andialbrecht/sqlparse/issues/324) | 0 | hold |  |
| [andialbrecht/sqlparse #327](https://github.com/andialbrecht/sqlparse/issues/327) | 0 | hold |  |
| [andialbrecht/sqlparse #329](https://github.com/andialbrecht/sqlparse/issues/329) | 0 | hold |  |
| [andialbrecht/sqlparse #337](https://github.com/andialbrecht/sqlparse/issues/337) | 0 | hold |  |
| [andialbrecht/sqlparse #344](https://github.com/andialbrecht/sqlparse/issues/344) | 0 | hold |  |
| [andialbrecht/sqlparse #349](https://github.com/andialbrecht/sqlparse/issues/349) | 0 | hold |  |
| [andialbrecht/sqlparse #359](https://github.com/andialbrecht/sqlparse/issues/359) | 19 | reproduced | completes |
| [andialbrecht/sqlparse #372](https://github.com/andialbrecht/sqlparse/issues/372) | 0 | hold |  |
| [andialbrecht/sqlparse #399](https://github.com/andialbrecht/sqlparse/issues/399) | 0 | hold |  |
| [andialbrecht/sqlparse #408](https://github.com/andialbrecht/sqlparse/issues/408) | 0 | hold |  |
| [andialbrecht/sqlparse #421](https://github.com/andialbrecht/sqlparse/issues/421) | 0 | hold |  |
| [andialbrecht/sqlparse #425](https://github.com/andialbrecht/sqlparse/issues/425) | 0 | hold |  |
| [andialbrecht/sqlparse #446](https://github.com/andialbrecht/sqlparse/issues/446) | 0 | hold |  |
| [andialbrecht/sqlparse #455](https://github.com/andialbrecht/sqlparse/issues/455) | 4 | still_failing | equal |
| [andialbrecht/sqlparse #469](https://github.com/andialbrecht/sqlparse/issues/469) | 0 | hold |  |
| [andialbrecht/sqlparse #484](https://github.com/andialbrecht/sqlparse/issues/484) | 0 | hold |  |
| [andialbrecht/sqlparse #485](https://github.com/andialbrecht/sqlparse/issues/485) | 0 | hold |  |
| [andialbrecht/sqlparse #487](https://github.com/andialbrecht/sqlparse/issues/487) | 0 | hold |  |
| [andialbrecht/sqlparse #489](https://github.com/andialbrecht/sqlparse/issues/489) | 1 | hold |  |
| [andialbrecht/sqlparse #491](https://github.com/andialbrecht/sqlparse/issues/491) | 0 | hold |  |
| [andialbrecht/sqlparse #496](https://github.com/andialbrecht/sqlparse/issues/496) | 0 | hold |  |
| [andialbrecht/sqlparse #532](https://github.com/andialbrecht/sqlparse/issues/532) | 0 | hold |  |
| [andialbrecht/sqlparse #537](https://github.com/andialbrecht/sqlparse/issues/537) | 0 | hold |  |
| [andialbrecht/sqlparse #542](https://github.com/andialbrecht/sqlparse/issues/542) | 0 | hold |  |
| [andialbrecht/sqlparse #580](https://github.com/andialbrecht/sqlparse/issues/580) | 0 | hold |  |
| [andialbrecht/sqlparse #581](https://github.com/andialbrecht/sqlparse/issues/581) | 0 | hold |  |
| [andialbrecht/sqlparse #583](https://github.com/andialbrecht/sqlparse/issues/583) | 2 | still_failing | equal |
| [andialbrecht/sqlparse #584](https://github.com/andialbrecht/sqlparse/issues/584) | 0 | hold |  |
| [andialbrecht/sqlparse #586](https://github.com/andialbrecht/sqlparse/issues/586) | 0 | hold |  |
| [andialbrecht/sqlparse #588](https://github.com/andialbrecht/sqlparse/issues/588) | 0 | hold |  |
| [andialbrecht/sqlparse #641](https://github.com/andialbrecht/sqlparse/issues/641) | 0 | hold |  |
| [andialbrecht/sqlparse #672](https://github.com/andialbrecht/sqlparse/issues/672) | 9 | reproduced | completes |
| [andialbrecht/sqlparse #677](https://github.com/andialbrecht/sqlparse/issues/677) | 0 | hold |  |
| [andialbrecht/sqlparse #682](https://github.com/andialbrecht/sqlparse/issues/682) | 0 | hold |  |
| [andialbrecht/sqlparse #701](https://github.com/andialbrecht/sqlparse/issues/701) | 0 | hold |  |
| [andialbrecht/sqlparse #730](https://github.com/andialbrecht/sqlparse/issues/730) | 0 | hold |  |
| [andialbrecht/sqlparse #740](https://github.com/andialbrecht/sqlparse/issues/740) | 0 | hold |  |
| [andialbrecht/sqlparse #742](https://github.com/andialbrecht/sqlparse/issues/742) | 0 | hold |  |
| [andialbrecht/sqlparse #745](https://github.com/andialbrecht/sqlparse/issues/745) | 1 | hold |  |
| [andialbrecht/sqlparse #756](https://github.com/andialbrecht/sqlparse/issues/756) | 0 | hold |  |
| [andialbrecht/sqlparse #762](https://github.com/andialbrecht/sqlparse/issues/762) | 0 | hold |  |
| [andialbrecht/sqlparse #772](https://github.com/andialbrecht/sqlparse/issues/772) | 2 | reproduced | equal |
| [andialbrecht/sqlparse #782](https://github.com/andialbrecht/sqlparse/issues/782) | 0 | hold |  |
| [andialbrecht/sqlparse #783](https://github.com/andialbrecht/sqlparse/issues/783) | 0 | hold |  |
| [andialbrecht/sqlparse #784](https://github.com/andialbrecht/sqlparse/issues/784) | 0 | hold |  |
| [andialbrecht/sqlparse #785](https://github.com/andialbrecht/sqlparse/issues/785) | 0 | hold |  |
| [andialbrecht/sqlparse #809](https://github.com/andialbrecht/sqlparse/issues/809) | 30 | still_failing | implication |
| [andialbrecht/sqlparse #812](https://github.com/andialbrecht/sqlparse/issues/812) | 0 | hold |  |
| [andialbrecht/sqlparse #826](https://github.com/andialbrecht/sqlparse/issues/826) | 3 | still_failing | equal |
| [andialbrecht/sqlparse #827](https://github.com/andialbrecht/sqlparse/issues/827) | 7 | hold |  |
| [andialbrecht/sqlparse #845](https://github.com/andialbrecht/sqlparse/issues/845) | 12 | hold |  |
| [Python-Markdown/markdown #1118](https://github.com/Python-Markdown/markdown/issues/1118) | 14 | hold |  |
| [Python-Markdown/markdown #1124](https://github.com/Python-Markdown/markdown/issues/1124) | 0 | hold |  |
| [Python-Markdown/markdown #1131](https://github.com/Python-Markdown/markdown/issues/1131) | 7 | hold |  |
| [Python-Markdown/markdown #1156](https://github.com/Python-Markdown/markdown/issues/1156) | 0 | hold |  |
| [Python-Markdown/markdown #1160](https://github.com/Python-Markdown/markdown/issues/1160) | 16 | hold |  |
| [Python-Markdown/markdown #1209](https://github.com/Python-Markdown/markdown/issues/1209) | 7 | unverified | implication |
| [Python-Markdown/markdown #1224](https://github.com/Python-Markdown/markdown/issues/1224) | 7 | hold |  |
| [Python-Markdown/markdown #1240](https://github.com/Python-Markdown/markdown/issues/1240) | 0 | hold |  |
| [Python-Markdown/markdown #1244](https://github.com/Python-Markdown/markdown/issues/1244) | 2 | still_failing | equal |
| [Python-Markdown/markdown #1246](https://github.com/Python-Markdown/markdown/issues/1246) | 14 | still_failing | implication |
| [Python-Markdown/markdown #1247](https://github.com/Python-Markdown/markdown/issues/1247) | 0 | hold |  |
| [Python-Markdown/markdown #1261](https://github.com/Python-Markdown/markdown/issues/1261) | 14 | hold |  |
| [Python-Markdown/markdown #1263](https://github.com/Python-Markdown/markdown/issues/1263) | 0 | hold |  |
| [Python-Markdown/markdown #1267](https://github.com/Python-Markdown/markdown/issues/1267) | 0 | hold |  |
| [Python-Markdown/markdown #1274](https://github.com/Python-Markdown/markdown/issues/1274) | 7 | hold |  |
| [Python-Markdown/markdown #1300](https://github.com/Python-Markdown/markdown/issues/1300) | 14 | unverified | implication |
| [Python-Markdown/markdown #1305](https://github.com/Python-Markdown/markdown/issues/1305) | 0 | hold |  |
| [Python-Markdown/markdown #1329](https://github.com/Python-Markdown/markdown/issues/1329) | 1 | hold |  |
| [Python-Markdown/markdown #1353](https://github.com/Python-Markdown/markdown/issues/1353) | 0 | hold |  |
| [Python-Markdown/markdown #1358](https://github.com/Python-Markdown/markdown/issues/1358) | 0 | hold |  |
| [Python-Markdown/markdown #1360](https://github.com/Python-Markdown/markdown/issues/1360) | 0 | hold |  |
| [Python-Markdown/markdown #1367](https://github.com/Python-Markdown/markdown/issues/1367) | 0 | hold |  |
| [Python-Markdown/markdown #1425](https://github.com/Python-Markdown/markdown/issues/1425) | 0 | hold |  |
| [Python-Markdown/markdown #1433](https://github.com/Python-Markdown/markdown/issues/1433) | 28 | negative_only | exclude |
| [Python-Markdown/markdown #1438](https://github.com/Python-Markdown/markdown/issues/1438) | 2 | hold |  |
| [Python-Markdown/markdown #1444](https://github.com/Python-Markdown/markdown/issues/1444) | 2 | hold |  |
| [Python-Markdown/markdown #1460](https://github.com/Python-Markdown/markdown/issues/1460) | 0 | hold |  |
| [Python-Markdown/markdown #1481](https://github.com/Python-Markdown/markdown/issues/1481) | 0 | hold |  |
| [Python-Markdown/markdown #1493](https://github.com/Python-Markdown/markdown/issues/1493) | 0 | hold |  |
| [Python-Markdown/markdown #1495](https://github.com/Python-Markdown/markdown/issues/1495) | 0 | hold |  |
| [Python-Markdown/markdown #1501](https://github.com/Python-Markdown/markdown/issues/1501) | 14 | hold |  |
| [Python-Markdown/markdown #1502](https://github.com/Python-Markdown/markdown/issues/1502) | 0 | hold |  |
| [Python-Markdown/markdown #1507](https://github.com/Python-Markdown/markdown/issues/1507) | 0 | hold |  |
| [Python-Markdown/markdown #1512](https://github.com/Python-Markdown/markdown/issues/1512) | 0 | hold |  |
| [Python-Markdown/markdown #1514](https://github.com/Python-Markdown/markdown/issues/1514) | 2 | hold |  |
| [Python-Markdown/markdown #1526](https://github.com/Python-Markdown/markdown/issues/1526) | 0 | hold |  |
| [Python-Markdown/markdown #1528](https://github.com/Python-Markdown/markdown/issues/1528) | 3 | still_failing | equal |
| [Python-Markdown/markdown #1537](https://github.com/Python-Markdown/markdown/issues/1537) | 0 | hold |  |
| [Python-Markdown/markdown #1571](https://github.com/Python-Markdown/markdown/issues/1571) | 0 | hold |  |
| [Python-Markdown/markdown #1573](https://github.com/Python-Markdown/markdown/issues/1573) | 0 | hold |  |
| [Python-Markdown/markdown #1578](https://github.com/Python-Markdown/markdown/issues/1578) | 0 | hold |  |
| [Python-Markdown/markdown #1586](https://github.com/Python-Markdown/markdown/issues/1586) | 0 | hold |  |
| [Python-Markdown/markdown #1590](https://github.com/Python-Markdown/markdown/issues/1590) | 0 | hold |  |
| [Python-Markdown/markdown #1604](https://github.com/Python-Markdown/markdown/issues/1604) | 0 | hold |  |
| [Python-Markdown/markdown #1620](https://github.com/Python-Markdown/markdown/issues/1620) | 0 | hold |  |
| [Python-Markdown/markdown #1643](https://github.com/Python-Markdown/markdown/issues/1643) | 0 | hold |  |
| [Python-Markdown/markdown #1647](https://github.com/Python-Markdown/markdown/issues/1647) | 0 | hold |  |
| [Python-Markdown/markdown #1651](https://github.com/Python-Markdown/markdown/issues/1651) | 0 | hold |  |
| [Python-Markdown/markdown #1668](https://github.com/Python-Markdown/markdown/issues/1668) | 28 | hold |  |
| [Python-Markdown/markdown #1681](https://github.com/Python-Markdown/markdown/issues/1681) | 3 | hold |  |
| [Python-Markdown/markdown #1690](https://github.com/Python-Markdown/markdown/issues/1690) | 16 | still_failing | equal |
| [Python-Markdown/markdown #1700](https://github.com/Python-Markdown/markdown/issues/1700) | 16 | hold |  |
| [Python-Markdown/markdown #1705](https://github.com/Python-Markdown/markdown/issues/1705) | 16 | reproduced | completes |
| [Python-Markdown/markdown #1712](https://github.com/Python-Markdown/markdown/issues/1712) | 7 | hold |  |
| [Python-Markdown/markdown #1713](https://github.com/Python-Markdown/markdown/issues/1713) | 7 | hold |  |
| [Python-Markdown/markdown #1725](https://github.com/Python-Markdown/markdown/issues/1725) | 0 | hold |  |
| [pypa/packaging #1449](https://github.com/pypa/packaging/issues/1449) | 10 | unverified | completes |
| [pypa/packaging #1500](https://github.com/pypa/packaging/issues/1500) | 3 | hold |  |
| [mahmoud/boltons #284](https://github.com/mahmoud/boltons/issues/284) | 3 | reproduced | completes |
| [mahmoud/boltons #294](https://github.com/mahmoud/boltons/issues/294) | 0 | hold |  |
| [mahmoud/boltons #319](https://github.com/mahmoud/boltons/issues/319) | 0 | hold |  |
| [mahmoud/boltons #340](https://github.com/mahmoud/boltons/issues/340) | 2 | hold |  |
| [mahmoud/boltons #363](https://github.com/mahmoud/boltons/issues/363) | 0 | hold |  |
| [mahmoud/boltons #393](https://github.com/mahmoud/boltons/issues/393) | 0 | hold |  |
| [python-attrs/attrs #1228](https://github.com/python-attrs/attrs/issues/1228) | 0 | hold |  |
| [python-attrs/attrs #1230](https://github.com/python-attrs/attrs/issues/1230) | 0 | hold |  |
| [python-attrs/attrs #1243](https://github.com/python-attrs/attrs/issues/1243) | 0 | hold |  |
| [python-attrs/attrs #1246](https://github.com/python-attrs/attrs/issues/1246) | 0 | hold |  |
| [python-attrs/attrs #1271](https://github.com/python-attrs/attrs/issues/1271) | 0 | hold |  |
| [python-attrs/attrs #1284](https://github.com/python-attrs/attrs/issues/1284) | 0 | hold |  |
| [python-attrs/attrs #1295](https://github.com/python-attrs/attrs/issues/1295) | 8 | hold |  |
| [python-attrs/attrs #1313](https://github.com/python-attrs/attrs/issues/1313) | 0 | hold |  |
| [python-attrs/attrs #1326](https://github.com/python-attrs/attrs/issues/1326) | 0 | hold |  |
| [python-attrs/attrs #1354](https://github.com/python-attrs/attrs/issues/1354) | 0 | hold |  |
| [python-attrs/attrs #1375](https://github.com/python-attrs/attrs/issues/1375) | 0 | hold |  |
| [python-attrs/attrs #1400](https://github.com/python-attrs/attrs/issues/1400) | 0 | hold |  |
| [python-attrs/attrs #1427](https://github.com/python-attrs/attrs/issues/1427) | 1 | hold |  |
| [python-attrs/attrs #1479](https://github.com/python-attrs/attrs/issues/1479) | 0 | hold |  |
| [python-attrs/attrs #1664](https://github.com/python-attrs/attrs/issues/1664) | 5 | still_failing | completes |
| [pallets/click #3403](https://github.com/pallets/click/issues/3403) | 0 | hold |  |
| [pallets/click #3571](https://github.com/pallets/click/issues/3571) | 0 | hold |  |
| [pallets/click #3572](https://github.com/pallets/click/issues/3572) | 0 | hold |  |
| [pallets/click #3802](https://github.com/pallets/click/issues/3802) | 0 | hold |  |
| [pallets/click #3822](https://github.com/pallets/click/issues/3822) | 4 | still_failing | equal |
| [jmespath/jmespath.py #3](https://github.com/jmespath/jmespath.py/issues/3) | 0 | hold |  |
| [jmespath/jmespath.py #4](https://github.com/jmespath/jmespath.py/issues/4) | 0 | hold |  |
| [jmespath/jmespath.py #19](https://github.com/jmespath/jmespath.py/issues/19) | 0 | hold |  |
| [jmespath/jmespath.py #49](https://github.com/jmespath/jmespath.py/issues/49) | 0 | hold |  |
| [jmespath/jmespath.py #58](https://github.com/jmespath/jmespath.py/issues/58) | 0 | hold |  |
| [jmespath/jmespath.py #65](https://github.com/jmespath/jmespath.py/issues/65) | 5 | reproduced | completes |
| [jmespath/jmespath.py #68](https://github.com/jmespath/jmespath.py/issues/68) | 0 | hold |  |
| [jmespath/jmespath.py #83](https://github.com/jmespath/jmespath.py/issues/83) | 0 | hold |  |
| [jmespath/jmespath.py #85](https://github.com/jmespath/jmespath.py/issues/85) | 0 | hold |  |
| [jmespath/jmespath.py #86](https://github.com/jmespath/jmespath.py/issues/86) | 0 | hold |  |
| [jmespath/jmespath.py #89](https://github.com/jmespath/jmespath.py/issues/89) | 0 | hold |  |
| [jmespath/jmespath.py #98](https://github.com/jmespath/jmespath.py/issues/98) | 2 | hold |  |
| [jmespath/jmespath.py #100](https://github.com/jmespath/jmespath.py/issues/100) | 1 | hold |  |
| [jmespath/jmespath.py #117](https://github.com/jmespath/jmespath.py/issues/117) | 0 | hold |  |
| [jmespath/jmespath.py #120](https://github.com/jmespath/jmespath.py/issues/120) | 0 | hold |  |
| [jmespath/jmespath.py #124](https://github.com/jmespath/jmespath.py/issues/124) | 0 | hold |  |
| [jmespath/jmespath.py #133](https://github.com/jmespath/jmespath.py/issues/133) | 0 | hold |  |
| [jmespath/jmespath.py #187](https://github.com/jmespath/jmespath.py/issues/187) | 0 | hold |  |
| [jmespath/jmespath.py #210](https://github.com/jmespath/jmespath.py/issues/210) | 0 | hold |  |
| [tartley/colorama #110](https://github.com/tartley/colorama/issues/110) | 0 | hold |  |
| [tartley/colorama #142](https://github.com/tartley/colorama/issues/142) | 0 | hold |  |
| [tartley/colorama #147](https://github.com/tartley/colorama/issues/147) | 0 | hold |  |
| [python-jsonschema/jsonschema #1124](https://github.com/python-jsonschema/jsonschema/issues/1124) | 4 | hold |  |
| [python-jsonschema/jsonschema #1125](https://github.com/python-jsonschema/jsonschema/issues/1125) | 4 | hold |  |
| [python-jsonschema/jsonschema #1126](https://github.com/python-jsonschema/jsonschema/issues/1126) | 1 | hold |  |
| [python-jsonschema/jsonschema #1157](https://github.com/python-jsonschema/jsonschema/issues/1157) | 0 | hold |  |
| [python-jsonschema/jsonschema #1250](https://github.com/python-jsonschema/jsonschema/issues/1250) | 0 | hold |  |
| [python-jsonschema/jsonschema #1257](https://github.com/python-jsonschema/jsonschema/issues/1257) | 0 | hold |  |
| [python-jsonschema/jsonschema #1325](https://github.com/python-jsonschema/jsonschema/issues/1325) | 0 | hold |  |
| [python-jsonschema/jsonschema #1328](https://github.com/python-jsonschema/jsonschema/issues/1328) | 0 | hold |  |
| [python-jsonschema/jsonschema #1389](https://github.com/python-jsonschema/jsonschema/issues/1389) | 1 | hold |  |
| [dateutil/dateutil #1157](https://github.com/dateutil/dateutil/issues/1157) | 0 | hold |  |
| [dateutil/dateutil #1284](https://github.com/dateutil/dateutil/issues/1284) | 0 | hold |  |
| [jsvine/markovify #90](https://github.com/jsvine/markovify/issues/90) | 0 | hold |  |
| [python-babel/babel #946](https://github.com/python-babel/babel/issues/946) | 0 | hold |  |
| [python-babel/babel #962](https://github.com/python-babel/babel/issues/962) | 0 | hold |  |
| [python-babel/babel #969](https://github.com/python-babel/babel/issues/969) | 0 | hold |  |
| [python-babel/babel #982](https://github.com/python-babel/babel/issues/982) | 0 | hold |  |
| [python-babel/babel #990](https://github.com/python-babel/babel/issues/990) | 7 | still_failing | completes |
| [python-babel/babel #1014](https://github.com/python-babel/babel/issues/1014) | 0 | hold |  |
| [python-babel/babel #1040](https://github.com/python-babel/babel/issues/1040) | 0 | hold |  |
| [python-babel/babel #1076](https://github.com/python-babel/babel/issues/1076) | 0 | hold |  |
| [python-babel/babel #1087](https://github.com/python-babel/babel/issues/1087) | 10 | still_failing | completes |
| [python-babel/babel #1123](https://github.com/python-babel/babel/issues/1123) | 3 | still_failing | equal |
| [python-babel/babel #1139](https://github.com/python-babel/babel/issues/1139) | 12 | hold |  |
| [python-babel/babel #1152](https://github.com/python-babel/babel/issues/1152) | 0 | hold |  |
| [python-babel/babel #1162](https://github.com/python-babel/babel/issues/1162) | 9 | hold |  |
| [python-babel/babel #1178](https://github.com/python-babel/babel/issues/1178) | 1 | hold |  |
| [python-babel/babel #1192](https://github.com/python-babel/babel/issues/1192) | 2 | hold |  |
| [python-babel/babel #1195](https://github.com/python-babel/babel/issues/1195) | 0 | hold |  |
| [python-babel/babel #1217](https://github.com/python-babel/babel/issues/1217) | 3 | hold |  |
| [python-babel/babel #1219](https://github.com/python-babel/babel/issues/1219) | 0 | hold |  |
| [python-babel/babel #1224](https://github.com/python-babel/babel/issues/1224) | 0 | hold |  |
| [python-babel/babel #1234](https://github.com/python-babel/babel/issues/1234) | 28 | hold |  |
| [python-babel/babel #1237](https://github.com/python-babel/babel/issues/1237) | 0 | hold |  |
| [python-babel/babel #1260](https://github.com/python-babel/babel/issues/1260) | 6 | hold |  |
| [python-babel/babel #1413](https://github.com/python-babel/babel/issues/1413) | 0 | hold |  |
