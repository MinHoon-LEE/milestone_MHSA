# 마일스톤

티또와 삐눈의 연간 목표 페이지. 실행: `python server.py` (http://localhost:8000)

- 기록: `data/티또.json`, `data/삐눈.json` (사람별)
- 화면에서는 누구든 양쪽 다 입력할 수 있다.
- 화면의 **업데이트** 버튼: data 파일만 커밋 → pull → push. 코드 변경은 따로 커밋한다.
- 삐눈이 저장소 주인(`MinHoon-LEE`)이고, 티또 PC는 `install.bat`로 설치한다. 설치와 문제 해결은 `SETUP.md`. 티또는 코딩을 모르니 쉽게 설명한다.
- 티또와 삐눈이 각자 PC에서 쓴다. 페이지를 열 때마다 `/pull`로 최신 기록을 받고, 같은 파일을 둘 다 고쳤으면 `server.merge`가 합친다(`.gitattributes`).
- 목표를 추가하거나 고치기 전에 `server.pull()`로 최신 기록부터 받는다.
- 저장소는 공개(public)이고 GitHub Pages로 누구나 볼 수 있다(사용자 결정). 비밀번호, 계좌번호 같은 것은 절대 넣지 않는다.
- localhost가 아닌 주소로 열면 index.html이 보기 전용이 된다(`VIEW`). 기록은 PC에서만 한다.

## 화면 디자인

- 흰 바탕, 얇은 선, Pretendard(`font/`, OFL). 사람별 색은 선택과 진행 표시에만 쓴다.
- 이모지, 겹친 카드, 파스텔 배경, 사용법 안내 문구, Claude 언급을 화면에 넣지 않는다.

## 목표 추가/수정은 Claude만 한다

화면에는 추가 버튼이 없다. JSON 파일을 직접 편집하지 말고 `server.save`로 저장한다
(rev가 올라가서 열린 탭이 옛 내용으로 덮어쓰지 못하고, .bak이 남는다).

```python
import uuid, server
d = server.load("티또")  # 티또 | 삐눈
d["goals"].append({"id": str(uuid.uuid4()), "year": 2027, "owner": "티또",
    "type": "done",  # done(달성형) | num(수치형, target>0) | list(목록형: 책 제목처럼 적은 개수를 센다) | habit(습관형) | log(기록형) | check(체크형: 날짜 없이 칸만) | note(기록 안 함, 달성률 제외)
    "title": "목표", "memo": "",  # title은 만다라트용 짧은 단어, 세부 기준은 memo
    "cat": "", "done": False, "cur": 0, "target": 0, "unit": "", "days": []})
    # log는 추가로: "dir": "max"(월 합계 limit 미만) | "min"(이상), "limit": 500000, "unit": "원"|"회"|"시간", "log": {}
    # check는 추가로: "target": 칸 수, "unit": "월"(12)|"분기"(4)|"주"(52)|"회", "checks": []
    # list는 추가로: "target": 12, "unit": "권", "items": []  (항목은 {"id", "text", "on": "2027-01-05"})
assert server.save("티또", d), "다시 load해서 재시도"
```

공통 목표는 없다. 누구의 목표인지 불분명하면 물어보고, 둘 다면 각각 하나씩 넣는다.

## 카테고리

`cat` 값은 아래 8개 중 하나만 쓴다: 운동, 건강, 금융, 커리어, 자기계발, 취미, 자기관리, 버킷리스트
불분명하면 물어본다.

## 카테고리 설명

만다라트 오른쪽에 뜨는 설명. 그 사람 파일의 notes에 저장한다.

```python
d = server.load("티또")
d["notes"]["2027|티또|운동"] = "설명"  # 연도|이름|카테고리
assert server.save("티또", d)
```
