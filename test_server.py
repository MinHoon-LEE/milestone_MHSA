"""저장과 git 올리기 확인: python test_server.py"""
import shutil
import subprocess
import tempfile
from pathlib import Path

import server

real_root = server.ROOT

# 저장: 버전 충돌, 잘못된 데이터
with tempfile.TemporaryDirectory() as d:
    server.ROOT = Path(d)
    first = server.load("티또")
    assert server.save("티또", dict(first)) == 1
    assert server.save("티또", dict(first)) is None, "옛 버전이 덮어쓰면 안 됨"
    for owner, bad in [("티또", {"rev": 1}), ("../x", first)]:
        try:
            server.save(owner, bad)
            raise AssertionError("잘못된 저장이 통과됨")
        except ValueError:
            pass
    assert server.load("티또")["rev"] == 1
    assert server.load("삐눈")["rev"] == 0

# 올리기: 두 PC가 각자 올려도 둘 다 남는다
tmp = Path(tempfile.mkdtemp())


def run(cwd, *args):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


run(tmp, "init", "--bare", "-b", "main", "remote.git")
for pc in "ab":
    run(tmp, "clone", "remote.git", pc)
    run(tmp / pc, "symbolic-ref", "HEAD", "refs/heads/main")
    run(tmp / pc, "config", "user.name", pc)
    run(tmp / pc, "config", "user.email", f"{pc}@example.invalid")


def add(pc, owner):
    server.ROOT = tmp / pc
    data = server.load(owner)
    data["notes"][pc] = owner
    assert server.save(owner, data)
    assert server.sync() == "업데이트했습니다."


shutil.copy(real_root / ".gitattributes", tmp / "a")
run(tmp / "a", "add", ".gitattributes")
run(tmp / "a", "commit", "-m", "init")
add("a", "티또")
# b는 a의 커밋을 모르는 상태에서 올린다
add("b", "삐눈")
server.ROOT = tmp / "a"
server.pull()
assert server.load("티또")["notes"] == {"a": "티또"}
assert server.load("삐눈")["notes"] == {"b": "삐눈"}

# 같은 사람의 기록을 두 PC가 동시에 고쳐도 합쳐진다
GOAL = {"id": "g1", "cur": 0, "days": [], "log": {}}


def edit(pc, change):
    server.ROOT = tmp / pc
    data = server.load("티또")
    change(data)
    assert server.save("티또", data)


edit("a", lambda d: d["goals"].append(dict(GOAL, days=["2027-01-01"], log={"2027-01-09": 1})))
server.sync()
server.ROOT = tmp / "b"
server.pull()


def by_a(d):
    d["goals"][0]["days"].append("2027-01-02")
    d["goals"][0]["log"]["2027-01-05"] = 1
    del d["goals"][0]["log"]["2027-01-09"]


def by_b(d):
    d["goals"][0]["days"].append("2027-01-03")
    d["goals"][0]["cur"] = 3
    d["goals"].append(dict(GOAL, id="g2"))


edit("a", by_a)
server.sync()
edit("b", by_b)
stale = server.load("티또")  # b에 열려 있던 탭
server.pull()  # 앱을 켤 때. 아직 올리지 않은 기록이 있는 상태
merged = server.load("티또")
assert sorted(merged["goals"][0]["days"]) == ["2027-01-01", "2027-01-02", "2027-01-03"]
assert merged["goals"][0]["log"] == {"2027-01-05": 1}, "지운 기록이 되살아나면 안 됨"
assert merged["goals"][0]["cur"] == 3 and [g["id"] for g in merged["goals"]] == ["g1", "g2"]
assert server.save("티또", stale) is None, "합치기 전 탭이 덮어쓰면 안 됨"
server.sync()
server.ROOT = tmp / "a"
server.pull()
assert server.load("티또") == merged
server.ROOT = real_root
shutil.rmtree(tmp, ignore_errors=True)
print("OK")
