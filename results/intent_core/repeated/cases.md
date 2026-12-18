# Reproduction ledger

Development material.

A passing transition tests only the listed condition. No project was edited. Crash disappearance is counted separately from a positive output or predicate.

| Project | Issues | Submitted | Positive checks | Crash checks |
|---|---:|---:|---:|---:|
| more-itertools/more-itertools | 1 | 1 | 1 | 0 |
| python-humanize/humanize | 1 | 0 | 0 | 0 |
| python-semver/python-semver | 37 | 12 | 7 | 2 |

## Frozen checks that reproduced

### more-itertools/more-itertools #1336

[Issue](https://github.com/more-itertools/more-itertools/issues/1336) · [Base revision](https://github.com/more-itertools/more-itertools/commit/4aeb4338ae1407d8da9723e86da99efeb446f719) · [Developer revision](https://github.com/more-itertools/more-itertools/commit/af341af7fd98bd77246930eed7260ee64f83201e)

The submitted relation was **same**. It came from contrast with working case.

~~~python
from more_itertools import replace
observation = list(replace([], lambda *args: False, [9])) == list(replace([], lambda *args: True, [9], window_size=2))
~~~

~~~text
Expected operand True
Before  False
After  True
~~~

Changed source paths reached during the action include `more_itertools/more.py`.

### python-semver/python-semver #194

[Issue](https://github.com/python-semver/python-semver/issues/194) · [Base revision](https://github.com/python-semver/python-semver/commit/9e4ebcfa33ec1ea43b900c20e55ba0e399f70ca5) · [Developer revision](https://github.com/python-semver/python-semver/commit/017e29633562acc8ae9a76c7c8389424263dafd0)

The submitted relation was **completes**. It came from inline reported exception.

~~~python
import semver
semver.parse('0.1.0-20191919191919.1fe6b123')
observation = semver.parse('0.1.0-20191919191919.0fe6b123')
~~~

~~~text
Expected operand 'ValueError'
Before  ValueError
After  {'major': 0, 'minor': 1, 'patch': 0, 'prerelease': '20191919191919.0fe6b123', 'build': None}
~~~

Changed source paths reached during the action include `semver.py`.

### python-semver/python-semver #244

[Issue](https://github.com/python-semver/python-semver/issues/244) · [Base revision](https://github.com/python-semver/python-semver/commit/d69e7c44507b389c8148a92a6058da742c479169) · [Developer revision](https://github.com/python-semver/python-semver/commit/7057dc5fde9858aaed472f6d28c5d002af86256b)

The submitted relation was **completes**. It came from inline reported exception.

~~~python
import semver
ic_var_0 = semver.VersionInfo.parse('1.2.3')
observation = ic_var_0 < [1, 2, 4]
~~~

~~~text
Expected operand 'TypeError'
Before  TypeError
After  True
~~~

Changed source paths reached during the action include `semver.py`.

### python-semver/python-semver #260

[Issue](https://github.com/python-semver/python-semver/issues/260) · [Base revision](https://github.com/python-semver/python-semver/commit/69d1cf205aba68f2e20f0d321d740db5ddce36a1) · [Developer revision](https://github.com/python-semver/python-semver/commit/f332326e54a5582092b50c8fa113d11bbdf1a9e6)

The submitted relation was **equal**. It came from sentence expectation.

~~~python
from semver import VersionInfo
observation = VersionInfo(0, 1, 0, 'r.1')[2]
~~~

~~~text
Expected operand '0'
Before  IndexError
After  0
~~~

Changed source paths reached during the action include `semver.py`.

### python-semver/python-semver #291

[Issue](https://github.com/python-semver/python-semver/issues/291) · [Base revision](https://github.com/python-semver/python-semver/commit/dd110f1dbde444e714b589dede5d323a8b6165a0) · [Developer revision](https://github.com/python-semver/python-semver/commit/0309c63ce834b7d35aa3e29b8d5bb0357532b016)

The submitted relation was **raises**. It came from requested exception.

~~~python
import semver
observation = semver.VersionInfo(-2)
~~~

~~~text
Expected operand 'ValueError'
Before  VersionInfo(major=-2, minor=0, patch=0, prerelease=None, build=None)
After  ValueError
~~~

Changed source paths reached during the action include `semver.py`.

### python-semver/python-semver #344

[Issue](https://github.com/python-semver/python-semver/issues/344) · [Base revision](https://github.com/python-semver/python-semver/commit/bee273e9a5b825ff410e3405eb41a339814813d1) · [Developer revision](https://github.com/python-semver/python-semver/commit/f8a182f5ec52ba29c60059d40a91e749d0f56df9)

The submitted relation was **equal**. It came from requested representation.

~~~python
import semver
ic_var_0 = semver.VersionInfo.parse('1.0.0')
observation = str(ic_var_0.bump_prerelease(''))
~~~

~~~text
Expected operand "'1.0.0-1'"
Before  '1.0.0-rc.1'
After  '1.0.0-1'
~~~

Changed source paths reached during the action include `src/semver/version.py`.

### python-semver/python-semver #484

[Issue](https://github.com/python-semver/python-semver/issues/484) · [Base revision](https://github.com/python-semver/python-semver/commit/f53d13d13814a180a464763d6363bacb8a9f6c7f) · [Developer revision](https://github.com/python-semver/python-semver/commit/8c0a3f7d80b98962b9db2861a02a035af831b2ac)

The submitted relation was **predicate**. It came from ordered change.

~~~python
import semver
ic_var_0 = semver.Version.parse('0.1.2-rc3')
observation = ic_var_0.next_version('prerelease') >= ic_var_0
~~~

~~~text
Expected operand True
Before  False
After  True
~~~

Changed source paths reached during the action include `src/semver/version.py`.

### python-semver/python-semver #497

[Issue](https://github.com/python-semver/python-semver/issues/497) · [Base revision](https://github.com/python-semver/python-semver/commit/94debf9d3e714ccb08ca7c0199b5bce96cfd7687) · [Developer revision](https://github.com/python-semver/python-semver/commit/bcd151fa63df3053b9f30e698e9ae1020187be1a)

The submitted relation was **predicate**. It came from ordered change.

~~~python
from semver import Version
ic_var_0 = Version.parse('1.2.3-rc.1')
observation = ic_var_0.next_version('prerelease', prerelease_token='alpha') > ic_var_0
~~~

~~~text
Expected operand True
Before  False
After  True
~~~

Changed source paths reached during the action include `src/semver/version.py`.

### python-semver/python-semver #515

[Issue](https://github.com/python-semver/python-semver/issues/515) · [Base revision](https://github.com/python-semver/python-semver/commit/49a14e0872c877ae20fdcaa207a25975173ad14b) · [Developer revision](https://github.com/python-semver/python-semver/commit/a4b7d337b1eb699ad4bad532a4b3fc68f8ec2408)

The submitted relation was **implication**. It came from conditional relation.

~~~python
from semver import Version
ic_var_0 = Version(1, 2, 3, prerelease='007')
ic_var_1 = Version(1, 2, 3, prerelease='7')
observation = (ic_var_0 == ic_var_1, hash(ic_var_0) == hash(ic_var_1))
~~~

~~~text
Expected operand True
Before  (True, False)
After  (True, True)
~~~

Changed source paths reached during the action include `src/semver/version.py`.

### python-semver/python-semver #529

[Issue](https://github.com/python-semver/python-semver/issues/529) · [Base revision](https://github.com/python-semver/python-semver/commit/72aba3e5f24239a1e7e6494d4a0845c59e33559e) · [Developer revision](https://github.com/python-semver/python-semver/commit/011d37aced80bd24b6744717132b0126aa537967)

The submitted relation was **raises**. It came from requested exception.

~~~python
from semver import Version
ic_var_0 = Version.parse('1.2.3')
observation = ic_var_0[0:5]
~~~

~~~text
Expected operand 'IndexError'
Before  (1, 2, 3)
After  IndexError
~~~

Changed source paths reached during the action include `src/semver/version.py`.

## All outcomes

| Issue | Probes | Decision | Category |
|---|---:|---|---|
| [more-itertools/more-itertools #1336](https://github.com/more-itertools/more-itertools/issues/1336) | 2 | reproduced | same |
| [python-humanize/humanize #210](https://github.com/python-humanize/humanize/issues/210) | 1 | hold |  |
| [python-semver/python-semver #135](https://github.com/python-semver/python-semver/issues/135) | 0 | hold |  |
| [python-semver/python-semver #154](https://github.com/python-semver/python-semver/issues/154) | 0 | hold |  |
| [python-semver/python-semver #167](https://github.com/python-semver/python-semver/issues/167) | 0 | hold |  |
| [python-semver/python-semver #176](https://github.com/python-semver/python-semver/issues/176) | 0 | hold |  |
| [python-semver/python-semver #191](https://github.com/python-semver/python-semver/issues/191) | 0 | hold |  |
| [python-semver/python-semver #194](https://github.com/python-semver/python-semver/issues/194) | 5 | reproduced | completes |
| [python-semver/python-semver #201](https://github.com/python-semver/python-semver/issues/201) | 0 | hold |  |
| [python-semver/python-semver #208](https://github.com/python-semver/python-semver/issues/208) | 3 | still_failing | completes |
| [python-semver/python-semver #225](https://github.com/python-semver/python-semver/issues/225) | 0 | hold |  |
| [python-semver/python-semver #236](https://github.com/python-semver/python-semver/issues/236) | 0 | hold |  |
| [python-semver/python-semver #244](https://github.com/python-semver/python-semver/issues/244) | 4 | reproduced | completes |
| [python-semver/python-semver #251](https://github.com/python-semver/python-semver/issues/251) | 0 | hold |  |
| [python-semver/python-semver #252](https://github.com/python-semver/python-semver/issues/252) | 0 | hold |  |
| [python-semver/python-semver #258](https://github.com/python-semver/python-semver/issues/258) | 4 | still_failing | equal |
| [python-semver/python-semver #260](https://github.com/python-semver/python-semver/issues/260) | 1 | reproduced | equal |
| [python-semver/python-semver #274](https://github.com/python-semver/python-semver/issues/274) | 7 | hold |  |
| [python-semver/python-semver #284](https://github.com/python-semver/python-semver/issues/284) | 0 | hold |  |
| [python-semver/python-semver #291](https://github.com/python-semver/python-semver/issues/291) | 1 | reproduced | raises |
| [python-semver/python-semver #305](https://github.com/python-semver/python-semver/issues/305) | 0 | hold |  |
| [python-semver/python-semver #309](https://github.com/python-semver/python-semver/issues/309) | 0 | hold |  |
| [python-semver/python-semver #310](https://github.com/python-semver/python-semver/issues/310) | 0 | hold |  |
| [python-semver/python-semver #315](https://github.com/python-semver/python-semver/issues/315) | 5 | hold |  |
| [python-semver/python-semver #316](https://github.com/python-semver/python-semver/issues/316) | 2 | still_failing | completes |
| [python-semver/python-semver #344](https://github.com/python-semver/python-semver/issues/344) | 3 | reproduced | equal |
| [python-semver/python-semver #410](https://github.com/python-semver/python-semver/issues/410) | 0 | hold |  |
| [python-semver/python-semver #426](https://github.com/python-semver/python-semver/issues/426) | 0 | hold |  |
| [python-semver/python-semver #448](https://github.com/python-semver/python-semver/issues/448) | 0 | hold |  |
| [python-semver/python-semver #456](https://github.com/python-semver/python-semver/issues/456) | 0 | hold |  |
| [python-semver/python-semver #457](https://github.com/python-semver/python-semver/issues/457) | 0 | hold |  |
| [python-semver/python-semver #460](https://github.com/python-semver/python-semver/issues/460) | 0 | hold |  |
| [python-semver/python-semver #463](https://github.com/python-semver/python-semver/issues/463) | 0 | hold |  |
| [python-semver/python-semver #484](https://github.com/python-semver/python-semver/issues/484) | 4 | reproduced | predicate |
| [python-semver/python-semver #497](https://github.com/python-semver/python-semver/issues/497) | 13 | reproduced | predicate |
| [python-semver/python-semver #515](https://github.com/python-semver/python-semver/issues/515) | 9 | reproduced | implication |
| [python-semver/python-semver #529](https://github.com/python-semver/python-semver/issues/529) | 10 | reproduced | raises |
| [python-semver/python-semver #530](https://github.com/python-semver/python-semver/issues/530) | 14 | hold |  |
| [python-semver/python-semver #546](https://github.com/python-semver/python-semver/issues/546) | 0 | hold |  |
