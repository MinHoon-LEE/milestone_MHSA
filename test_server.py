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


add("a", "티또")
# b는 a의 커밋을 모르는 상태에서 올린다
add("b", "삐눈")
server.ROOT = tmp / "a"
server.pull()
assert server.load("티또")["notes"] == {"a": "티또"}
assert server.load("삐눈")["notes"] == {"b": "삐눈"}
server.ROOT = real_root
shutil.rmtree(tmp, ignore_errors=True)
print("OK")
