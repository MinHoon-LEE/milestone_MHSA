"""마일스톤 로컬 서버. 실행: python server.py

기록은 사람별 파일(data/이름.json)에 나눠 저장한다. 누구든 양쪽 다 입력할 수 있다.
"""
import json
import os
import subprocess
import sys
import threading
import webbrowser
from urllib.parse import unquote
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).parent
OWNERS = ["티또", "삐눈"]
PORT = 8000
LOCK = threading.RLock()
# 두 PC가 같은 기록 파일을 고쳤을 때 git이 부르는 합치기 명령 (.gitattributes의 merge=milestone)
MERGE = f'merge.milestone.driver="{Path(sys.executable).as_posix()}" "{Path(__file__).resolve().as_posix()}" --merge %O %A %B'
GONE = object()


def data_file(owner):
    if owner not in OWNERS:
        raise ValueError("unknown owner")
    return ROOT / "data" / f"{owner}.json"


def load(owner):
    f = data_file(owner)
    if not f.exists():
        return {"rev": 0, "years": [2027, 2028, 2029], "goals": [], "notes": {}}
    return json.loads(f.read_text(encoding="utf-8"))


def save(owner, new):
    """저장하고 새 rev 반환. 다른 탭이 먼저 저장했으면 None."""
    if not (isinstance(new, dict) and isinstance(new.get("goals"), list) and isinstance(new.get("years"), list)):
        raise ValueError("bad data")
    f = data_file(owner)
    with LOCK:
        old = load(owner)
        if new.get("rev") != old["rev"]:
            return None
        new["rev"] += 1
        f.parent.mkdir(exist_ok=True)
        # 임시 파일에 쓰고 교체: 저장 중에 꺼져도 파일은 안 깨짐
        tmp = f.with_suffix(".tmp")
        tmp.write_text(json.dumps(new, ensure_ascii=False, indent=1), encoding="utf-8")
        if f.exists():
            f.with_suffix(".bak").write_bytes(f.read_bytes())
        os.replace(tmp, f)
        return new["rev"]


def merge(base, a, b):
    """양쪽 변경을 합친다. 같은 값을 서로 다르게 고쳤으면 b(지금 올리는 쪽), 한쪽만 지웠으면 고친 쪽을 남긴다."""
    if a == b or b == base:
        return a
    if a == base:
        return b
    if isinstance(a, dict) and isinstance(b, dict):
        base = base if isinstance(base, dict) else {}
        out = {k: merge(base.get(k, GONE), a.get(k, GONE), b.get(k, GONE)) for k in {**a, **b}}
        if "rev" in a and "rev" in b:
            out["rev"] = max(a["rev"], b["rev"]) + 1  # 합치기 전에 열어 둔 탭이 덮어쓰지 못하게
        return {k: v for k, v in out.items() if v is not GONE}
    if isinstance(a, list) and isinstance(b, list):
        def keyed(items):
            return {x["id"] if isinstance(x, dict) else x: x for x in items} if isinstance(items, list) else {}
        return list(merge(keyed(base), keyed(a), keyed(b)).values())
    return a if b is GONE else b


def git(*args):
    return subprocess.run(["git", "-c", MERGE, *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=60, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})


def must(*args):
    r = git(*args)
    if r.returncode:
        raise RuntimeError((r.stderr or r.stdout).strip()[-300:])
    return r.stdout.strip()


def commit():
    paths = [p for p in (f"data/{o}.json" for o in OWNERS) if (ROOT / p).exists()]
    if paths:
        must("add", "--", *paths)
        if git("diff", "--cached", "--quiet", "--", *paths).returncode:
            must("commit", "-m", "기록 업데이트", "--", *paths)


def pull():
    """원격의 변경을 받아 이 PC의 기록과 합친다. 원격이 없거나 비어 있으면 아무것도 안 함."""
    if not (ROOT / ".git").exists() or not git("remote").stdout.strip():
        return
    with LOCK:
        if (ROOT / ".git" / "rebase-merge").exists():  # 받는 도중에 꺼졌던 경우
            git("rebase", "--abort")
        branch = must("symbolic-ref", "--short", "HEAD")
        if not must("ls-remote", "--heads", "origin", branch):
            return
        commit()
        r = git("pull", "--rebase", "--autostash", "origin", branch)
        if r.returncode:
            git("rebase", "--abort")
            raise RuntimeError((r.stderr or r.stdout).strip()[-300:])


def sync():
    """기록만 커밋 → 상대 변경 받기 → push. 화면에 보여줄 문장을 반환."""
    if not (ROOT / ".git").exists():
        raise RuntimeError("연결된 git 저장소가 없습니다.")
    with LOCK:
        if not git("remote").stdout.strip():
            commit()
            return "이 PC에만 저장했습니다. 원격 저장소가 연결되어 있지 않습니다."
        pull()
        commit()  # 원격이 비어 있으면 pull이 커밋하지 않는다
        must("push", "-u", "origin", "HEAD")
    return "업데이트했습니다."


class Handler(BaseHTTPRequestHandler):
    def reply(self, code, body=b"", ctype="application/json"):
        if isinstance(body, dict):
            body = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", ctype if ctype.startswith("font/") else ctype + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "max-age=31536000" if ctype.startswith("font/") else "no-store")
        self.end_headers()
        self.wfile.write(body)

    def allowed(self, ctype=None):
        # Host 확인: DNS 속임수 차단. Content-Type 확인: 다른 사이트의 몰래 요청 차단
        return (self.headers.get("Host") in (f"localhost:{PORT}", f"127.0.0.1:{PORT}")
                and (ctype is None or self.headers.get("Content-Type") == ctype))

    def body(self):
        size = int(self.headers["Content-Length"])
        if not 0 <= size <= 5_000_000:
            raise ValueError("too big")
        return self.rfile.read(size)

    def do_GET(self):
        if not self.allowed():
            return self.reply(403)
        if self.path == "/":
            return self.reply(200, (ROOT / "index.html").read_bytes(), "text/html")
        if self.path == "/font.woff2":
            return self.reply(200, (ROOT / "font" / "PretendardVariable.woff2").read_bytes(), "font/woff2")
        if self.path == "/data":
            try:
                with LOCK:  # 받는 중인 파일을 읽지 않게
                    return self.reply(200, {"users": {o: load(o) for o in OWNERS}})
            except (OSError, ValueError):
                return self.reply(500)
        self.reply(404)

    def do_PUT(self):
        if not self.allowed("application/json"):
            return self.reply(403)
        if not self.path.startswith("/data/"):
            return self.reply(404)
        owner = unquote(self.path[len("/data/"):])
        try:
            rev = save(owner, json.loads(self.body()))
        except (OSError, ValueError, TypeError, KeyError):
            return self.reply(400)
        if rev is None:
            return self.reply(409)
        self.reply(200, {"rev": rev})

    def do_POST(self):
        try:
            if not self.allowed("application/json"):
                return self.reply(403)
            if self.path == "/sync":
                self.body()
                return self.reply(200, {"message": sync()})
            if self.path == "/pull":
                self.body()
                page = (ROOT / "index.html").read_bytes()
                pull()
                return self.reply(200, {"reload": page != (ROOT / "index.html").read_bytes()})
        except (RuntimeError, subprocess.TimeoutExpired, OSError) as e:
            return self.reply(500, {"message": str(e)})
        except (ValueError, TypeError, KeyError):
            return self.reply(400)
        self.reply(404)

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    if sys.argv[1:2] == ["--merge"]:
        files = [Path(p) for p in sys.argv[2:5]]
        # 양쪽에서 새로 생긴 파일이면 base가 비어 있다
        merged = merge(*(json.loads(f.read_text(encoding="utf-8") or "{}") for f in files))
        files[1].write_text(json.dumps(merged, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")
        raise SystemExit
    url = f"http://localhost:{PORT}"
    # Windows에서는 이 값이 켜져 있으면 서버가 같은 포트에 두 개 뜬다
    ThreadingHTTPServer.allow_reuse_address = os.name != "nt"
    try:
        server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    except OSError:  # 이미 켜져 있으면 화면만 연다
        webbrowser.open(url)
        raise SystemExit
    # 최신 기록은 페이지가 열릴 때마다 /pull로 받는다
    print(f"마일스톤: {url}  (이 창을 닫으면 꺼집니다)")
    webbrowser.open(url)
    server.serve_forever()
