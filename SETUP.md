# 마일스톤: 티또 PC 설치 안내

## 티또에게

1. 삐눈에게 본인의 GitHub 아이디를 알려주고 초대를 받으세요. 계정이 없으면 https://github.com/signup 에서 먼저 만드세요.
2. 이메일로 온 초대를 열어 **Accept invitation**을 누르세요.
3. `install.bat`를 더블클릭하세요. "Windows의 PC 보호" 창이 뜨면 **추가 정보 → 실행**을 누르세요.
4. 화면에서 물어보면 GitHub 아이디를 입력하고, 로그인 창이 뜨면 로그인하세요.
5. 바탕화면에 **마일스톤** 아이콘이 생기고 화면이 열리면 끝입니다.

**매일 쓰는 법**: 아이콘을 누르고 → 기록하고 → 오른쪽 위 **업데이트**를 누릅니다.
업데이트를 눌러야 삐눈의 PC와 휴대폰 페이지에도 보입니다.

막히면 이 파일과 설치 창에 나온 글을 AI에게 그대로 보여주고 "이 안내대로 도와줘"라고 하세요.

---

## AI에게

여기부터는 티또를 돕는 AI가 읽는 부분이다. 티또는 코딩을 모른다.

### 돕는 방식

- 전문 용어 대신 쉬운 한국어로, 한 번에 한 단계씩 안내한다.
- 파일을 직접 실행할 수 있으면 직접 하고, 못 하면 누를 버튼과 붙여넣을 명령을 정확히 알려준다.
- 비밀번호, 토큰, 인증 코드를 채팅에 쓰게 하지 않는다. 로그인은 티또가 GitHub 공식 창에서 직접 한다.
- 화면에 나온 오류를 먼저 확인하고 고친다. 추측으로 다시 설치하거나 폴더를 지우지 않는다. 폴더에는 아직 올리지 않은 기록이 있을 수 있다.

### 무엇인가

티또와 삐눈 두 사람의 연간 목표를 기록하는 웹 페이지다. 각자 자기 PC에서 켜서 기록하고, GitHub 저장소를 거쳐 서로 맞춘다.

| 항목 | 값 |
|---|---|
| 저장소 | https://github.com/MinHoon-LEE/milestone_MHSA (공개, 브랜치 `main`) |
| 저장소 주인 | 삐눈 (`MinHoon-LEE`) |
| 티또의 권한 | 초대받은 공동 작업자(collaborator). 초대를 수락해야 올릴 수 있다 |
| 티또 PC 설치 위치 | `%USERPROFILE%\milestone` |
| 이 PC에서 여는 주소 | http://localhost:8000 (기록 가능) |
| 밖에서 보는 주소 | https://minhoon-lee.github.io/milestone_MHSA/ (보기 전용) |
| 필요한 것 | Windows 10/11, Git, Python 3.9 이상. 추가 패키지는 없다 |

### 기록이 오가는 순서

1. 바탕화면 아이콘이 `python server.py`를 실행하고 브라우저를 연다. 최소화된 검은 창이 서버이고, 닫으면 꺼진다.
2. 페이지가 열릴 때마다 저장소의 최신 기록을 받아 이 PC의 기록과 합친다.
3. 기록하면 이 PC의 `data/티또.json`, `data/삐눈.json`에만 저장된다. 화면에서는 두 사람 것 모두 입력할 수 있다.
4. **업데이트**를 누르면 `data` 파일만 커밋해서 저장소에 올린다. 올리는 것은 자동이 아니다.
5. 몇 분 안에 보기 전용 페이지에 반영되고, 삐눈은 다음에 페이지를 열 때 받는다.

두 PC에서 같은 파일을 고쳐도 `server.py`의 `merge`가 항목별로 합친다. 같은 값을 서로 다르게 고친 경우에만 나중에 합치는 쪽이 남는다.

### 설치

`install.bat` 하나로 끝난다. 여러 번 실행해도 안전하다. 순서는 다음과 같다.

1. Git이 없으면 winget으로 설치
2. Python 3.9 이상이 없으면 winget으로 설치
3. `%USERPROFILE%\milestone`에 저장소 내려받기
4. GitHub 아이디를 물어보고, 그 폴더에만 커밋 이름과 비공개용 이메일(`번호+아이디@users.noreply.github.com`) 설정
5. `git push --dry-run`으로 로그인하고 올릴 권한 확인. 실제로 올리지는 않는다
6. 바탕화면에 `마일스톤` 바로가기를 만들고 실행

`install.bat`가 없으면 https://raw.githubusercontent.com/MinHoon-LEE/milestone_MHSA/main/install.bat 를 내려받는다.

자동 설치가 안 되면 PowerShell에서 직접 한다. `아이디`와 `번호`는 티또의 것으로 바꾼다. 번호는 `https://api.github.com/users/아이디`의 `id` 값이다.

```powershell
winget install --id Git.Git -e
winget install --id Python.Python.3.13 -e
# 설치 후 PowerShell 창을 새로 연다
git clone https://github.com/MinHoon-LEE/milestone_MHSA.git "$env:USERPROFILE\milestone"
cd "$env:USERPROFILE\milestone"
git config --local user.name "아이디"
git config --local user.email "번호+아이디@users.noreply.github.com"
git push --dry-run origin main   # 로그인 창이 뜬다
python server.py
```

바로가기는 대상 `python.exe`의 전체 경로, 인수 `server.py`, 시작 위치 `%USERPROFILE%\milestone`, 아이콘 `icon.ico`로 만든다.

### 다 됐는지 확인

- 바탕화면 아이콘을 누르면 http://localhost:8000 이 열리고 두 사람의 만다라트가 보인다.
- "최신 기록을 받는 중입니다." 알림이 오류 없이 사라진다.
- **업데이트**를 누르면 "업데이트했습니다."가 나온다.
- 설치 폴더에서 `git config --local user.email`이 `@users.noreply.github.com`으로 끝난다.

확인하려고 가짜 기록을 넣지 않는다. 저장소가 공개라서 지워도 커밋 기록에 남는다.

### 문제가 생기면

| 증상 | 원인과 해결 |
|---|---|
| 설치 중 "권한이 없습니다", 또는 업데이트할 때 `403`, `Permission denied` | 초대를 수락하지 않았거나 다른 GitHub 계정으로 로그인했다. https://github.com/MinHoon-LEE/milestone_MHSA/invitations 에서 수락한다. 계정이 다르면 Windows의 **자격 증명 관리자 → Windows 자격 증명**에서 `git:https://github.com`을 지우고 `install.bat`를 다시 실행한다 |
| 초대 페이지가 404 | 초대가 없거나, 7일이 지나 만료됐거나, 다른 계정으로 로그인했다. 계정을 확인하고 삐눈에게 다시 초대해 달라고 한다 |
| "최신 기록을 받지 못했습니다" | 대부분 인터넷 문제다. 인터넷이 되는데도 계속되면 설치 폴더에서 `git status`와 `git pull --rebase --autostash` 결과를 본다 |
| 업데이트할 때 `Please tell me who you are` | 커밋 이름과 이메일이 없다. `install.bat`를 다시 실행한다 |
| 아이콘을 눌러도 열리지 않음 | 설치 폴더에서 `python server.py`를 직접 실행해 오류를 본다. 폴더를 옮겼거나 Python을 다시 설치했다면 `install.bat`를 다시 실행한다 |
| 전혀 다른 화면이 열림 | 다른 프로그램이 8000번 포트를 쓰고 있다. 그 프로그램을 끄고 다시 연다 |
| `python`을 입력하면 Microsoft Store가 열림 | 진짜 Python이 없는 상태다. `install.bat`를 다시 실행한다 |
| 화면은 열리는데 새 기능이 안 됨 | 검은 서버 창을 닫고 아이콘을 다시 누른다 |

### 하면 안 되는 것

- `git push --force`, `git reset --hard`, 설치 폴더 삭제. 두 사람의 기록이 사라질 수 있다.
- `data/*.json` 직접 편집. 목표를 추가하거나 고치는 방법은 `CLAUDE.md`에 있다.
- 비밀번호, 계좌번호, 전화번호, 진짜 이메일을 기록이나 코드에 넣기. 저장소와 페이지는 누구나 볼 수 있다.
- 저장소를 비공개로 바꾸기. 보기 전용 페이지가 꺼진다.
- 화면이나 `server.py`를 티또 PC에서 고치기. 꼭 필요하면 삐눈과 먼저 이야기한다.

### 목표를 추가하거나 고쳐 달라고 하면

화면에는 추가 버튼이 없고 AI가 대신 한다. 설치 폴더에서 `CLAUDE.md`를 먼저 읽고 그대로 따른다.

1. `server.pull()`로 최신 기록을 받는다.
2. `server.load("티또")`로 읽어 고치고 `server.save("티또", d)`로 저장한다.
3. 티또에게 페이지를 새로고침해 확인한 뒤 **업데이트**를 누르라고 한다.

Claude Code를 쓰면 설치 폴더에서 열기만 해도 `CLAUDE.md`를 자동으로 읽는다. 다른 AI라면 `CLAUDE.md`를 읽으라고 알려준다.
