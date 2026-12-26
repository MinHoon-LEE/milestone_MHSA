@echo off
rem Milestone installer. The PowerShell part below is UTF-8. See SETUP.md in the repository.
set "SELF=%~f0"
powershell -NoProfile -ExecutionPolicy Bypass -Command "$t=[IO.File]::ReadAllText($env:SELF,[Text.Encoding]::UTF8); Invoke-Expression $t.Substring($t.IndexOf('#PS'+'BEGIN'))"
pause
exit /b
#PSBEGIN
# 마일스톤 설치 (티또 PC용, Windows 10/11)
# 하는 일: Git과 Python 확인(없으면 설치) → 저장소 내려받기 → GitHub 로그인과 권한 확인
#          → 커밋에 쓸 비공개용 이메일 설정 → 바탕화면 아이콘 만들기 → 실행
# 여러 번 실행해도 된다. 이미 끝난 단계는 건너뛰고, 기존 기록은 지우지 않는다.
# 관리자 권한, 비밀번호 입력을 요구하지 않는다. GitHub 로그인은 GitHub 공식 창에서 한다.

$repo = 'MinHoon-LEE/milestone_MHSA'
$dir  = Join-Path $env:USERPROFILE 'milestone'   # 바탕화면은 OneDrive와 겹칠 수 있어 피한다
$desktop = [Environment]::GetFolderPath('Desktop')
[Net.ServicePointManager]::SecurityProtocol = 'Tls12'

function Step($text) { Write-Host "`n$text" -ForegroundColor Cyan }
function Update-EnvPath { $env:Path = [Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [Environment]::GetEnvironmentVariable('Path','User') }
function Find-Python {
  # Microsoft Store로 연결만 되는 가짜 python은 실행 결과가 없어서 걸러진다
  foreach ($c in @(@('py','-3'), @('python'))) {
    if (-not (Get-Command $c[0] -ErrorAction SilentlyContinue)) { continue }
    $rest = @($c | Select-Object -Skip 1) + @('-c', 'import sys; print(sys.executable if sys.version_info >= (3, 9) else str())')
    $out = & $c[0] @rest 2>$null
    if ($LASTEXITCODE -eq 0 -and $out -and (Test-Path $out)) { return "$out" }
  }
}
function Install-App($id, $name, $page) {
  Write-Host "$name 설치 중입니다. 몇 분 걸릴 수 있고, 허용할지 묻는 창이 뜨면 '예'를 누르세요."
  if (Get-Command winget -ErrorAction SilentlyContinue) {
    winget install --id $id -e --source winget --accept-package-agreements --accept-source-agreements | Out-Host
    Update-EnvPath
  } else {
    Start-Process $page
    throw "$name 을(를) 자동으로 설치할 수 없습니다. 방금 열린 페이지에서 설치한 뒤 이 파일을 다시 실행하세요."
  }
}

try {
  Step '1/6  Git 확인'
  if (-not (Get-Command git -ErrorAction SilentlyContinue)) { Install-App 'Git.Git' 'Git' 'https://git-scm.com/download/win' }
  if (-not (Get-Command git -ErrorAction SilentlyContinue)) { throw 'Git을 찾지 못했습니다. PC를 다시 시작한 뒤 이 파일을 다시 실행하세요.' }
  git --version

  Step '2/6  Python 확인'
  $python = Find-Python
  if (-not $python) { Install-App 'Python.Python.3.13' 'Python' 'https://www.python.org/downloads/windows/'; $python = Find-Python }
  if (-not $python) { throw 'Python을 찾지 못했습니다. PC를 다시 시작한 뒤 이 파일을 다시 실행하세요.' }
  Write-Host $python

  Step '3/6  마일스톤 내려받기'
  if (Test-Path (Join-Path $dir '.git')) {
    if ("$(git -C $dir remote get-url origin)" -notlike "*$repo*") { throw "$dir 폴더에 다른 프로젝트가 있습니다. 폴더 이름을 바꾼 뒤 다시 실행하세요." }
    Write-Host "이미 있습니다: $dir"
  } else {
    if ((Test-Path $dir) -and (Get-ChildItem $dir -Force)) { throw "$dir 폴더가 비어 있지 않습니다. 폴더 이름을 바꾼 뒤 다시 실행하세요." }
    git clone "https://github.com/$repo.git" $dir
    if ($LASTEXITCODE) { throw '내려받지 못했습니다. 인터넷 연결을 확인하세요.' }
  }

  Step '4/6  GitHub 아이디'
  if (-not (git -C $dir config --local user.email)) {
    # 저장소가 공개라서 진짜 이메일 대신 GitHub의 비공개용 이메일을 쓴다
    while ($true) {
      $id = (Read-Host '본인의 GitHub 아이디를 입력하세요 (이메일 말고 아이디)').Trim()
      if ($id -notmatch '^[A-Za-z0-9-]{1,39}$') { Write-Host '영어, 숫자, - 로 된 아이디를 입력하세요.'; continue }
      try { $user = Invoke-RestMethod "https://api.github.com/users/$id" -UseBasicParsing; break }
      catch { if ($_.Exception.Response.StatusCode.value__ -eq 404) { Write-Host '없는 아이디입니다. 다시 확인하세요.' } else { throw 'GitHub에 연결하지 못했습니다. 잠시 뒤 다시 실행하세요.' } }
    }
    git -C $dir config --local user.name $user.login
    git -C $dir config --local user.email "$($user.id)+$($user.login)@users.noreply.github.com"
  }
  Write-Host "커밋에 남는 이름: $(git -C $dir config --local user.name) / $(git -C $dir config --local user.email)"

  Step '5/6  GitHub 로그인과 권한 확인'
  Write-Host '로그인 창이 뜨면 Sign in with your browser를 눌러 본인 계정으로 로그인하세요.'
  git -C $dir push --dry-run origin HEAD:main   # 실제로 올리지는 않고 권한만 확인
  if ($LASTEXITCODE) {
    # 올릴 게 뒤처져서 거절된 것은 권한 문제가 아니므로, 최신으로 맞추고 한 번 더 확인
    git -C $dir fetch -q origin
    git -C $dir push --dry-run origin origin/main:main
    if ($LASTEXITCODE) {
      Start-Process "https://github.com/$repo/invitations"
      throw '저장소에 올릴 권한이 없습니다. 삐눈에게 초대를 받았는지 확인하고, 방금 열린 페이지에서 초대를 수락한 뒤 이 파일을 다시 실행하세요.'
    }
  }

  Step '6/6  바탕화면 아이콘'
  $s = (New-Object -ComObject WScript.Shell).CreateShortcut((Join-Path $desktop '마일스톤.lnk'))
  $s.TargetPath = $python
  $s.Arguments = 'server.py'
  $s.WorkingDirectory = $dir
  $s.IconLocation = "$dir\icon.ico,0"
  $s.WindowStyle = 7   # 최소화
  $s.Save()
  Start-Process (Join-Path $desktop '마일스톤.lnk')

  Write-Host "`n설치가 끝났습니다. 앞으로는 바탕화면의 '마일스톤' 아이콘을 누르세요." -ForegroundColor Green
} catch {
  Write-Host "`n설치를 멈췄습니다: $($_.Exception.Message)" -ForegroundColor Yellow
  Write-Host '해결이 어려우면 이 창의 내용을 복사해서 AI에게 SETUP.md와 함께 보여주세요.'
}
