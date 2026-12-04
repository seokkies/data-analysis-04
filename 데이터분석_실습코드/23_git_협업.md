# 23. git 협업 - Collaborator · 브랜치 · Pull Request · 충돌 · Fork  (교재 30단원)

혼자 쓰던 git 을 여러 사람이 같이 쓰는 법을 배웁니다.
22 파일까지는 분석 코드를 혼자 만들었습니다. 팀에서는 같은 저장소에 여러 사람이 코드를 올립니다.
누가 무엇을 바꿨는지, 두 사람이 같은 줄을 고치면 어떻게 되는지를 터미널에서 직접 겪어 봅니다.

**기억할 문장 하나: "commit 하기 전에 pull, 병합한 뒤에도 pull."**
원격 저장소는 내 컴퓨터와 저절로 맞춰지지 않습니다. 남이 올린 것은 내가 받아 와야(pull) 내 쪽에 생깁니다.

**헷갈리는 세 쌍을 구별하세요.**

| 둘 | 차이 |
|---|---|
| Collaborator · Fork | Collaborator 는 남의 원격 저장소 하나를 **같이** 씁니다(push 권한을 받음). Fork 는 원격 저장소를 **통째로 복사해 내 것으로** 만든 뒤 거기서 일합니다. 소규모 팀은 Collaborator, 대규모·외부 기여는 Fork |
| push · Pull Request | push 는 내 커밋을 원격에 올리는 것. Pull Request(PR)는 "내 브랜치를 main 에 합쳐 주세요" 라고 **허락을 구하는 요청**입니다. PR 은 GitHub 화면에서 만듭니다(git 명령이 아님) |
| fetch · pull | fetch 는 원격의 새 커밋을 **받아만** 옵니다(내 파일은 안 바뀜). pull 은 fetch + 내 브랜치에 **합치기**까지 합니다 |

**주의: 이 파일에서 조심할 것은 에러가 아니라 '에러 없이 틀린 상태' 입니다.**
- 충돌 표시줄(`<<<<<<<` · `=======` · `>>>>>>>`)을 남긴 채 `git add` 해도 git 은 막지 않습니다 ([11])
- PR 을 GitHub 에서 병합해도 내 컴퓨터의 main 은 옛날 그대로입니다 ([9])
- Fork 저장소에서 `git status` 는 원본이 앞서 나가도 "up to date" 라고 말합니다 ([15])

## 준비물

- Git (터미널에서 `git --version` 이 나오면 됩니다. 이 문서는 git 2.56 에서 돌렸습니다)
- 터미널: 윈도우는 **Git Bash**, 맥은 기본 터미널. 아래 명령은 모두 Git Bash 기준입니다(`echo` · `printf` · `cat` 이 그대로 됩니다).
- GitHub 계정: 교재의 Collaborator 등록 · Pull Request · Fork 는 GitHub 웹 화면에서 합니다. 그 단계는 **화면에서 누르는 순서와 명령만** 적었습니다.

## 이 문서의 실습 방식 - GitHub 없이 내 컴퓨터 안에서

GitHub 에 올리는 연습을 하다 보면 계정·권한·네트워크 때문에 막히기 쉽고, 연습용 커밋이 진짜 저장소에 남습니다.
그래서 이 문서는 **내 컴퓨터 안에 '원격 저장소 역할을 하는 빈 저장소(bare 저장소)'** 를 만들고, 폴더 몇 개를 서로 다른 사람으로 정해 협업을 흉내 냅니다.
push · pull · fetch · 충돌은 GitHub 과 똑같이 일어납니다. 주소만 `https://github.com/...` 대신 `remote/project.git` 입니다.

| 폴더 | 역할 |
|---|---|
| `git-lab/remote/project.git` | GitHub 의 원본 원격 저장소 대신 |
| `git-lab/owner` | 저장소 주인(팀장)의 컴퓨터 |
| `git-lab/studentA` · `git-lab/studentB` | Collaborator 로 등록된 팀원 두 명의 컴퓨터 |
| `git-lab/remote/fork.git` · `git-lab/myfork` | studentB 가 Fork 한 저장소와 그 clone ([13]~[15]) |
| `git-lab/me` | 실습 ①② 용 내 폴더 |

> 한 컴퓨터에서 여러 사람인 척하므로, 폴더마다 `git config --local user.name` 으로 이름을 따로 줍니다.
> `--local` 은 "이 폴더(저장소)에만" 이라는 뜻입니다. 내 컴퓨터 전체 설정(`--global`)은 건드리지 않습니다.
> 이름과 메일은 연습용 가짜(`studentA@example.com` 등)입니다.

## 출력을 읽기 전에

- 커밋 해시(`34476a4` 같은 7자리)는 **사람마다 다르게** 나옵니다. 커밋 시각이 해시 계산에 들어가기 때문입니다. 자리와 모양만 맞으면 됩니다.
- 출력의 `<연습폴더>` 는 각자 `git-lab` 을 만든 위치입니다. 실제 화면에는 `C:/Users/.../git-lab/...` 같은 전체 경로가 찍힙니다. 이 문서에서는 길어서 줄였습니다.
- 윈도우에서는 `git add` 때 `warning: in the working copy of 'README.md', LF will be replaced by CRLF ...` 가 나올 수 있습니다. 줄바꿈 문자를 윈도우식으로 바꾼다는 안내일 뿐 실습에는 영향이 없습니다(이 문서의 출력에는 없습니다).
- git 이 한국어로 설정돼 있으면 메시지가 한국어로 나옵니다. 이 문서는 영어 메시지 기준입니다.

## 이 파일에서 할 것

| 섹션 | 내용 | 주요 명령 |
|---|---|---|
| [0] | 협업 방법론 - Waterfall · Agile · Scrum · Kanban | (명령 없음) |
| [1]~[3] | 연습장 만들기, 첫 커밋, 팀원 clone (Collaborator) | `init --bare` · `clone` · `config --local` |
| [4]~[6] | 두 사람이 같은 main 에 push - 거절과 해결 | `push` · `pull` · `fetch` · `status` |
| [7] | 내 이름 브랜치로 올리기 (교재 실습1) | `switch -c` · `push -u` · `branch -a` |
| [8]·[9] | Pull Request 와 병합 뒤 정리 | `merge --no-ff` · `branch -d` · `fetch -p` |
| [10]~[12] | 충돌 만들고 풀기 (dog · cat) | `merge` · `status` · `diff --check` |
| [13]~[15] | Fork · 원본에 PR · Sync fork | `clone --bare` · `remote add upstream` |
| [16] | 협력자 삭제 · 명령 한눈에 | |
| 함정 | 네 가지 | |
| 실습 ①② | 내 브랜치 올리기 · 충돌 직접 풀기 | |

**공부하는 법**: 각 섹션의 "치는 명령" 을 Git Bash 에 한 줄씩 치고, "이렇게 나오면 맞습니다" 와 비교한 뒤 "읽는 법" 을 읽습니다.
섹션은 이어집니다. 앞 섹션을 건너뛰면 뒤 섹션의 출력이 달라집니다. 처음부터 다시 하고 싶으면 `git-lab` 폴더를 지우고 [1]부터 하세요.
"이렇게 나오면 맞습니다" 의 `$` 로 시작하는 줄이 내가 친 명령이고, 그 아래가 git 이 찍은 결과입니다.

---

## 0. 협업 방법론 - 폭포수와 애자일

코드를 같이 쓰기 전에 "일을 어떤 순서로 나눌까" 부터 정합니다. 교재는 두 큰 갈래를 봅니다.

**Waterfall(폭포수 모델)** - 요구 분석 → 설계 → 개발 → 테스트 → 배포를 **한 번씩, 순서대로** 합니다. 물이 위에서 아래로만 흐르듯 앞 단계로 돌아가지 않습니다.

| 장점 | 단점 |
|---|---|
| 단순해서 이해가 쉽다 | 중간에 요구가 바뀌면 받아들이기 어렵다 |
| 단계마다 정해진 문서가 남는다 | 실제로 돌아가는 결과를 후반에야 볼 수 있다 |
| 지금 어느 단계인지 한눈에 보인다 | 큰 프로젝트에 맞지 않고 일정이 밀리기 쉽다 |

**Agile(애자일)** - 짧은 주기로 설계 · 개발 · 테스트 · 배포를 **여러 번 반복**하며 큰 프로젝트를 완성합니다. 요구를 작게 쪼개 빨리 만들어 보여 주고, 피드백을 받아 다음 주기에 반영합니다. 대표 방식이 Scrum 과 Kanban 입니다.

**Scrum(스크럼)** - **스프린트(Sprint)** 라는 고정된 반복 주기(보통 2~4주)로 일합니다.

| 구성 요소 | 뜻 |
|---|---|
| 제품 백로그 (Product Backlog) | 제품에 필요한 기능 · 개선 · 버그 수정의 전체 목록 |
| 스프린트 백로그 (Sprint Backlog) | 이번 스프린트에서 할 일만 골라 낸 목록 |
| 스프린트 계획 회의 (Sprint Planning) | 이번 스프린트에서 무엇을 할지 정한다 |
| 데일리 스크럼 (Daily Scrum) | 매일 15분 안팎, 진행 상황과 막힌 점을 나눈다 |
| 스프린트 리뷰 (Sprint Review) | 결과물을 시연하고 피드백을 모은다 |
| 스프린트 회고 (Sprint Retrospective) | 일하는 방식에서 고칠 점을 이야기한다 |

스프린트의 특징 셋: **기간을 바꾸지 않는다**(시작하면 그 안에 끝낸다), **목표가 분명하다**(스프린트 목표), **끝날 때마다 평가하고 다음에 반영한다**.

**Kanban(칸반)** - 할 일 / 하는 중 / 완료 같은 칸이 있는 보드에 카드를 옮기며 일합니다. 장점은 넷입니다.
업무 흐름이 눈에 보인다 · **진행 중인 일의 수를 제한한다**(동시에 너무 많이 벌이지 않게) · 일하는 규칙을 명시한다 · 흐름을 재고 관리한다.

**읽는 법**
- 둘 중 하나가 정답은 아닙니다. 요구가 거의 안 바뀌고 문서가 중요한 일(예: 규제가 있는 설비 납품)은 폭포수가, 데이터를 보면서 방향이 바뀌는 분석 프로젝트는 애자일이 잘 맞습니다.
- 22 파일의 정비 판단 리포트를 팀으로 만든다면 - "이상탐지 결과 정리", "RUL 등급표", "리포트 문장" 이 백로그의 카드가 되고, 2주 스프린트로 한 바퀴 돌린 뒤 정비팀 피드백(리뷰)을 받는 식입니다.
- git 의 브랜치 · Pull Request 는 이런 작은 단위의 일을 각자 하고 합치는 도구입니다. 아래부터가 그 도구입니다.

**스스로 답해 보세요** (답은 위 표에 있습니다)
1. 스프린트 중간에 "기간을 1주 늘리자" 는 의견이 나왔습니다. 스크럼의 어느 특징과 부딪히나요?
2. 칸반 보드의 '하는 중' 칸에 카드가 12장 쌓였습니다. 칸반의 네 장점 중 무엇이 지켜지지 않고 있나요?

---

## 1. 연습장 만들기 - GitHub 저장소 대신 bare 저장소

GitHub 에서 "New repository" 를 누르면 빈 원격 저장소가 생깁니다. 여기서는 그 역할을 `git init --bare` 로 만듭니다.
**bare 저장소** = 작업 파일 없이 git 기록만 담은 저장소. 사람이 그 안에서 파일을 고치지 않고, push 와 pull 만 받는 '창고' 입니다. GitHub 의 원격 저장소가 바로 이런 모양입니다.
`-b main` 은 첫 브랜치 이름을 main 으로 정합니다(GitHub 기본값과 맞춤).

연습할 위치(예: 바탕화면)에서 Git Bash 를 열고 시작합니다. **이미 git 저장소인 폴더 안에서는 하지 마세요.** 연습 커밋이 그 저장소와 섞입니다.

**치는 명령**

```bash
mkdir git-lab
cd git-lab
mkdir remote
git init --bare -b main remote/project.git
```

**이렇게 나오면 맞습니다**

```text
$ mkdir git-lab
$ cd git-lab
$ mkdir remote
$ git init --bare -b main remote/project.git
Initialized empty Git repository in <연습폴더>/remote/project.git/
```

**읽는 법**
- `Initialized empty Git repository in .../remote/project.git/` - 빈 저장소가 생겼습니다. 폴더 이름 끝에 `.git` 을 붙이는 것이 bare 저장소의 관례입니다.
- 실제 GitHub 이라면 이 단계 대신 웹에서 저장소를 만들고, 주소 `https://github.com/<내아이디>/<저장소이름>.git` 를 받습니다.

---

## 2. 팀장이 clone 하고 첫 커밋을 올린다

원격 저장소를 내 컴퓨터로 가져오는 것이 `git clone` 입니다. 저장소 주인(owner)이 README 를 하나 만들어 올립니다.

**치는 명령**

```bash
git clone remote/project.git owner
cd owner
git config --local user.name owner
git config --local user.email owner@example.com
echo "# 설비 고장 예측 팀 프로젝트" > README.md
git add README.md
git commit -m "README 추가"
git push origin main
cd ..
```

**이렇게 나오면 맞습니다**

```text
$ git clone remote/project.git owner
Cloning into 'owner'...
warning: You appear to have cloned an empty repository.
done.
$ cd owner
$ git config --local user.name owner
$ git config --local user.email owner@example.com
$ echo "# 설비 고장 예측 팀 프로젝트" > README.md
$ git add README.md
$ git commit -m "README 추가"
[main (root-commit) 34476a4] README 추가
 1 file changed, 1 insertion(+)
 create mode 100644 README.md
$ git push origin main
To <연습폴더>/remote/project.git
 * [new branch]      main -> main
$ cd ..
```

**읽는 법**
- `warning: You appear to have cloned an empty repository.` - 빈 저장소를 가져왔다는 안내입니다. 에러가 아닙니다.
- `[main (root-commit) ...] README 추가` - main 브랜치의 첫 커밋(root-commit)입니다.
- `* [new branch]      main -> main` - 원격에 main 브랜치가 처음 생겼습니다. 왼쪽이 내 브랜치, 오른쪽이 원격 브랜치입니다.
- 실제 GitHub 이라면 clone 주소만 다릅니다. **(아래는 명령만 보여 줍니다. 이 문서에서는 실행하지 않았습니다)**

```bash
git clone https://github.com/<내아이디>/<저장소이름>.git
git push origin main      # 처음 push 할 때 GitHub 로그인 창이 뜹니다
```

---

## 3. Collaborator 등록과 팀원의 clone

**GitHub 화면에서 하는 일 (교재 실습1 앞부분)**
GitHub 원격 저장소에 직접 push 할 수 있는 사람은 기본적으로 **소유자뿐**입니다. 다른 사람이 push 하게 하려면 협력자(Collaborator)로 등록합니다.

1. 저장소 주인: 원격 저장소의 **Settings → Collaborators → Add people** 에서 상대의 GitHub 아이디를 넣습니다.
2. 초대받은 사람의 메일함에 초대 메일이 옵니다. **Accept invitation** 을 누릅니다.
3. 이제 그 사람도 이 저장소에 push 할 수 있습니다. 초대받은 저장소는 내 프로필의 **Settings → Repositories** 에서 확인합니다.

Collaborator 방식은 소규모 팀에 맞습니다. 여러 명이 **같은 origin 에 push** 하므로 충돌을 늘 조심해야 합니다.

여기서는 studentA · studentB 가 이미 초대를 수락했다고 보고, 두 사람이 각자 clone 합니다.

**치는 명령** (`git -C 폴더` = 그 폴더 안에서 명령을 실행. cd 를 안 해도 됩니다)

```bash
git clone remote/project.git studentA
git -C studentA config --local user.name studentA
git -C studentA config --local user.email studentA@example.com
git clone remote/project.git studentB
git -C studentB config --local user.name studentB
git -C studentB config --local user.email studentB@example.com
git -C studentA log --oneline
```

**이렇게 나오면 맞습니다**

```text
$ git clone remote/project.git studentA
Cloning into 'studentA'...
done.
$ git -C studentA config --local user.name studentA
$ git -C studentA config --local user.email studentA@example.com
$ git clone remote/project.git studentB
Cloning into 'studentB'...
done.
$ git -C studentB config --local user.name studentB
$ git -C studentB config --local user.email studentB@example.com
$ git -C studentA log --oneline
34476a4 README 추가
```

**읽는 법**
- 두 사람 모두 owner 가 올린 README 커밋 하나를 받았습니다. 지금은 세 폴더(owner · studentA · studentB)가 같은 상태입니다.
- `config --local` 은 아무것도 찍지 않습니다. 확인하려면 `git -C studentA config user.name` 을 쳐 보세요. `studentA` 가 나옵니다.

---

## 4. 같은 main 에 두 사람이 push - 늦은 사람은 거절당한다

교재 21쪽 그림의 장면입니다. studentA 가 먼저 커밋을 올리고, studentB 는 그 사실을 모른 채 자기 커밋을 올립니다.

**치는 명령 - 먼저 studentA**

```bash
cd studentA
echo "A 가 쓴 줄" > a_note.txt
git add a_note.txt
git commit -m "A 메모 추가"
git push origin main
cd ..
```

```text
$ cd studentA
$ echo "A 가 쓴 줄" > a_note.txt
$ git add a_note.txt
$ git commit -m "A 메모 추가"
[main 0ebacb9] A 메모 추가
 1 file changed, 1 insertion(+)
 create mode 100644 a_note.txt
$ git push origin main
To <연습폴더>/remote/project.git
   34476a4..0ebacb9  main -> main
$ cd ..
```

**치는 명령 - 이어서 studentB**

```bash
cd studentB
echo "B 가 쓴 줄" > b_note.txt
git add b_note.txt
git commit -m "B 메모 추가"
git push origin main
```

**이렇게 나오면 맞습니다**

```text
$ cd studentB
$ echo "B 가 쓴 줄" > b_note.txt
$ git add b_note.txt
$ git commit -m "B 메모 추가"
[main 86d8bcf] B 메모 추가
 1 file changed, 1 insertion(+)
 create mode 100644 b_note.txt
$ git push origin main
To <연습폴더>/remote/project.git
 ! [rejected]        main -> main (fetch first)
error: failed to push some refs to '<연습폴더>/remote/project.git'
hint: Updates were rejected because the remote contains work that you do not
hint: have locally. This is usually caused by another repository pushing to
hint: the same ref. If you want to integrate the remote changes, use
hint: 'git pull' before pushing again.
hint: See the 'Note about fast-forwards' in 'git push --help' for details.
```

**읽는 법**
- studentA 의 push 는 `34476a4..0ebacb9  main -> main` 으로 성공했습니다. 원격 main 이 한 칸 앞으로 갔습니다.
- studentB 의 push 는 `! [rejected]        main -> main (fetch first)` 로 거절됐습니다.
  `(fetch first)` = "원격에 네가 모르는 커밋이 있다. 먼저 받아 와라."
- hint 줄을 끊어 읽으면: 원격에 내 컴퓨터에 없는 작업이 있다 → 보통 다른 사람이 같은 브랜치에 push 했을 때 생긴다 → 다시 push 하기 전에 `git pull` 로 합쳐라.
- 거절은 git 이 남의 커밋을 지켜 준 것입니다. 거절하지 않고 덮어썼다면 studentA 의 커밋이 사라졌을 것입니다.

---

## 5. 함정: pull 했더니 fatal - 합치는 방식을 정해 줘야 한다

hint 가 시킨 대로 `git pull` 을 칩니다. 그런데 요즘 git 은 바로 합치지 않고 멈춥니다.

**치는 명령** (studentB 폴더에서 이어서)

```bash
git pull origin main
```

**이렇게 나오면 맞습니다**

```text
$ git pull origin main
From <연습폴더>/remote/project
 * branch            main       -> FETCH_HEAD
   34476a4..0ebacb9  main       -> origin/main
hint: You have divergent branches and need to specify how to reconcile them.
hint: You can do so by running one of the following commands sometime before
hint: your next pull:
hint:
hint:   git config pull.rebase false  # merge
hint:   git config pull.rebase true   # rebase
hint:   git config pull.ff only       # fast-forward only
hint:
hint: You can replace "git config" with "git config --global" to set a default
hint: preference for all repositories. You can also pass --rebase, --no-rebase,
hint: or --ff-only on the command line to override the configured default per
hint: invocation.
fatal: Need to specify how to reconcile divergent branches.
```

**읽는 법**
- `You have divergent branches` = 내 main 과 원격 main 이 **갈라졌다**. 둘 다 서로 모르는 커밋을 하나씩 가졌습니다(A 메모 · B 메모).
- 갈라진 두 줄기를 합치는 방법이 셋이라, git 이 "어느 것으로 할지 정해 달라" 며 멈췄습니다(`fatal`). 아무것도 바뀌지 않았으니 안심하세요.
  - `pull.rebase false` - 합치는 커밋(merge commit)을 하나 만들어 두 줄기를 잇는다. **이 문서는 이 방법을 씁니다.**
  - `pull.rebase true` - 내 커밋을 원격 커밋 뒤로 옮겨 붙여 한 줄로 만든다
  - `pull.ff only` - 갈라지지 않았을 때만 받는다(갈라졌으면 거절)
- 위쪽 두 줄에서 `0ebacb9 ... -> origin/main` 을 보세요. **받아 오기(fetch)는 이미 됐습니다.** 합치기 단계에서 멈춘 것입니다.

이제 방식을 정하고 다시 pull 합니다.

**치는 명령**

```bash
git config --local pull.rebase false
git pull origin main
git log --oneline --graph
git push origin main
cd ..
```

**이렇게 나오면 맞습니다**

```text
$ git config --local pull.rebase false
$ git pull origin main
From <연습폴더>/remote/project
 * branch            main       -> FETCH_HEAD
Merge made by the 'ort' strategy.
 a_note.txt | 1 +
 1 file changed, 1 insertion(+)
 create mode 100644 a_note.txt
$ git log --oneline --graph
*   e98f8d4 Merge branch 'main' of <연습폴더>/remote/project
|\  
| * 0ebacb9 A 메모 추가
* | 86d8bcf B 메모 추가
|/  
* 34476a4 README 추가
$ git push origin main
To <연습폴더>/remote/project.git
   0ebacb9..e98f8d4  main -> main
$ cd ..
```

**읽는 법**
- `Merge made by the 'ort' strategy.` - 합치는 커밋이 생겼습니다('ort' 는 git 이 쓰는 합치기 방법의 이름입니다).
- `git log --oneline --graph` 의 그림을 아래에서 위로 읽습니다. README 에서 두 줄기(A 메모 · B 메모)로 갈라졌다가 맨 위 `Merge branch 'main' of ...` 에서 다시 만났습니다.
- 이번 push 는 성공했습니다(`0ebacb9..e98f8d4  main -> main`). 원격 main 이 A 의 커밋 위에 합치는 커밋을 얹은 모양이 됐습니다.
- `--local` 로 정했으므로 이 폴더에서만 적용됩니다. 모든 저장소에 같은 방식을 쓰려면 `git config --global pull.rebase false` 를 한 번 칩니다(이 문서에서는 실행하지 않았습니다).

---

## 6. commit 하기 전에 fetch · pull - 거절당하지 않는 습관

교재: "commit 을 하기 전에 **항상** fetch 및 pull 을 수행하여 local 저장소의 commit 상태를 origin 과 똑같이 만들 것!"
studentA 는 아직 B 의 커밋을 모릅니다. 이번에는 무언가 고치기 전에 먼저 원격을 확인합니다.

**치는 명령**

```bash
cd studentA
git fetch origin
git status
git pull origin main
git log --oneline
```

**이렇게 나오면 맞습니다**

```text
$ cd studentA
$ git fetch origin
From <연습폴더>/remote/project
   0ebacb9..e98f8d4  main       -> origin/main
$ git status
On branch main
Your branch is behind 'origin/main' by 2 commits, and can be fast-forwarded.
  (use "git pull" to update your local branch)

nothing to commit, working tree clean
$ git pull origin main
From <연습폴더>/remote/project
 * branch            main       -> FETCH_HEAD
Updating 0ebacb9..e98f8d4
Fast-forward
 b_note.txt | 1 +
 1 file changed, 1 insertion(+)
 create mode 100644 b_note.txt
$ git log --oneline
e98f8d4 Merge branch 'main' of <연습폴더>/remote/project
86d8bcf B 메모 추가
0ebacb9 A 메모 추가
34476a4 README 추가
```

**읽는 법**
- `git fetch` 는 원격의 새 커밋을 받아 `origin/main` 만 앞으로 옮깁니다. 내 파일은 그대로입니다.
- 그래서 바로 `git status` 가 `Your branch is behind 'origin/main' by 2 commits, and can be fast-forwarded.` 라고 알려 줍니다.
  = 원격보다 커밋 2개 뒤처졌다(B 메모 + 합치는 커밋). 내 쪽에 새 커밋이 없으니 **앞으로 감기(fast-forward)** 만 하면 된다.
- 주의: fetch 없이 `git status` 만 치면 "up to date" 라고 나올 수 있습니다. status 는 마지막으로 받아 온 `origin/main` 과 비교할 뿐, 원격에 직접 물어보지 않습니다.
- `Fast-forward` 로 받았습니다. 합치는 커밋이 새로 생기지 않았습니다. 고치기 전에 받으면 줄기가 갈라지지 않습니다. 이것이 습관의 효과입니다.
- 교재의 또 다른 규칙: **같은 파일을 여러 명이 동시에 고치지 않는다.** 꼭 나눠야 하면 함수 · 클래스 단위로 맡고, 충돌을 예상하며 작업합니다.

---

## 7. 내 이름 브랜치로 올리기 (교재 실습1)

main 에 직접 올리면 [4]처럼 부딪힙니다. 그래서 각자 **브랜치**를 만들어 그 위에서 일하고, 다 되면 main 에 합쳐 달라고 요청합니다(Pull Request, [8]).
교재 실습1: 본인 이름으로 브랜치와 텍스트 파일을 만들고, 자기소개를 적어 push 하기.

**치는 명령** (studentA 폴더에서 이어서)

```bash
git switch -c studentA
echo "안녕하세요, studentA 입니다. 설비 데이터 분석을 공부합니다." > studentA.txt
git add studentA.txt
git commit -m "studentA 자기소개"
git push -u origin studentA
git branch -a
cd ..
```

**이렇게 나오면 맞습니다**

```text
$ git switch -c studentA
Switched to a new branch 'studentA'
$ echo "안녕하세요, studentA 입니다. 설비 데이터 분석을 공부합니다." > studentA.txt
$ git add studentA.txt
$ git commit -m "studentA 자기소개"
[studentA fea8a54] studentA 자기소개
 1 file changed, 1 insertion(+)
 create mode 100644 studentA.txt
$ git push -u origin studentA
To <연습폴더>/remote/project.git
 * [new branch]      studentA -> studentA
branch 'studentA' set up to track 'origin/studentA'.
$ git branch -a
  main
* studentA
  remotes/origin/HEAD -> origin/main
  remotes/origin/main
  remotes/origin/studentA
$ cd ..
```

**읽는 법**
- `git switch -c studentA` = 새 브랜치를 만들고(-c, create) 그리로 옮겨 간다. 옛 명령 `git checkout -b studentA` 와 같습니다.
- `git push -u origin studentA` 의 `-u` 는 "이 브랜치를 원격의 studentA 와 짝지어 기억해라" 입니다. `branch 'studentA' set up to track 'origin/studentA'.` 가 그 확인입니다. 다음부터는 이 브랜치에서 `git push` 만 쳐도 됩니다.
- `git branch -a` (all) 는 내 브랜치와 원격 브랜치를 모두 보여 줍니다. `*` 가 지금 있는 브랜치이고, `remotes/origin/...` 은 원격에 있는 브랜치를 내 컴퓨터가 기억하는 것입니다.
- 원격에 studentA 브랜치가 생겼지만 **main 에는 아직 studentA.txt 가 없습니다.** 합치는 일은 다음 섹션입니다.

---

## 8. Pull Request - 합치기 전에 허락을 받는다

**Pull Request(PR)** = 내 브랜치를 main 에 합치기(merge) 전에, 바뀐 내용을 보여 주고 허락을 받는 절차입니다.
보통 Fork 한 저장소 → 원본 저장소로 합칠 때 쓰지만, Collaborator 끼리 같은 저장소에서 "내 브랜치 → main" 으로도 씁니다.

**(1) 원격 저장소 브랜치 규칙 - 아무나 main 에 합치지 못하게**
저장소 **Settings → Branches(또는 Rules)** 에서 main 에 규칙을 만들면, 검토 없는 병합으로 코드가 깨지는 일을 막습니다. 교재가 짚는 항목:
- 규칙 이름 · 사용 여부 · 이 규칙에서 뺄 팀/권한/앱 · 규칙을 걸 브랜치(main)
- **병합 전에 Pull Request 를 쓸 것** · 지정된 리뷰어가 **승인(Approve)** 해야 병합 가능
- 승인 뒤에 코드가 또 바뀌면 다시 승인 요청 · 작성자 말고 다른 사람이 승인 · 모든 리뷰 대화가 해결돼야 병합
- 코드 소유자(Code owner)가 정해진 파일은 그 사람의 승인 필요

**(2) PR 만들기 (요청하는 사람)**
1. 브랜치를 막 push 하면 GitHub 저장소 화면 위에 **Compare & pull request** 버튼이 뜹니다. 아니면 **Pull requests → New pull request**.
2. 위쪽 `base: main ← compare: studentA` = **compare 쪽 브랜치를 base 쪽 브랜치로 합친다**는 뜻입니다. 방향을 거꾸로 고르면 main 을 내 브랜치에 합치는 요청이 됩니다.
3. GitHub 이 두 브랜치를 미리 비교해 알려 줍니다.
   - **Able to merge** - 바로 합칠 수 있다
   - **Can't automatically merge** - 충돌이 있다. 충돌을 풀어야 합칠 수 있다([10]~[12])
4. 제목과 설명(무엇을 왜 바꿨는지)을 적습니다. 오른쪽 칸은 모두 선택 사항입니다.
   - **Reviewers** 검토를 부탁할 동료 · **Assignees** 이 PR 담당자(보통 본인) · **Labels** 분류 표시
5. **Create pull request** (보통) 또는 **Create draft pull request** (아직 작업 중이라는 표시. 병합되지 않음. 코드를 두고 토론할 때)

**(3) 리뷰 (검토하는 사람)** - Files changed 탭에서 바뀐 줄을 보고 **Review changes** 를 누릅니다.
- **Comment** 의견만 남긴다 · **Approve** 승인한다 · **Request changes** 고쳐 달라고 돌려보낸다(거부)

**(4) 병합** - 승인이 나면 **Merge pull request → Confirm merge**. 그다음 **Delete branch** 로 다 쓴 브랜치를 지웁니다.

**GitHub 의 병합이 실제로 하는 일을 로컬에서 보기**
GitHub 의 "Merge pull request" 버튼은 `git merge --no-ff` 와 같은 일을 원격에서 합니다(합치는 커밋을 늘 하나 만듭니다). "Delete branch" 는 원격 브랜치 삭제입니다.
owner 폴더에서 같은 일을 명령으로 해 봅니다. (실제 협업에서는 이 단계를 GitHub 버튼이 대신합니다)

**치는 명령**

```bash
cd owner
git fetch origin
git branch -a
git pull origin main
git merge --no-ff origin/studentA -m "Merge pull request #1 from studentA"
git log --oneline --graph -3
git push origin main
git push origin --delete studentA
cd ..
```

**이렇게 나오면 맞습니다**

```text
$ cd owner
$ git fetch origin
From <연습폴더>/remote/project
   34476a4..e98f8d4  main       -> origin/main
 * [new branch]      studentA   -> origin/studentA
$ git branch -a
* main
  remotes/origin/HEAD -> origin/main
  remotes/origin/main
  remotes/origin/studentA
$ git pull origin main
From <연습폴더>/remote/project
 * branch            main       -> FETCH_HEAD
Updating 34476a4..e98f8d4
Fast-forward
 a_note.txt | 1 +
 b_note.txt | 1 +
 2 files changed, 2 insertions(+)
 create mode 100644 a_note.txt
 create mode 100644 b_note.txt
$ git merge --no-ff origin/studentA -m "Merge pull request #1 from studentA"
Merge made by the 'ort' strategy.
 studentA.txt | 1 +
 1 file changed, 1 insertion(+)
 create mode 100644 studentA.txt
$ git log --oneline --graph -3
*   7f6f600 Merge pull request #1 from studentA
|\  
| * fea8a54 studentA 자기소개
|/  
*   e98f8d4 Merge branch 'main' of <연습폴더>/remote/project
|\  
$ git push origin main
To <연습폴더>/remote/project.git
   e98f8d4..7f6f600  main -> main
$ git push origin --delete studentA
To <연습폴더>/remote/project.git
 - [deleted]         studentA
$ cd ..
```

**읽는 법**
- owner 는 `git fetch origin` 으로 `* [new branch]      studentA   -> origin/studentA` 를 받았습니다. fetch 해야 남의 브랜치가 내 쪽에 보입니다.
  (`git pull origin main` 은 main 만 받아 옵니다. 그래서 fetch 를 먼저 쳤습니다)
- `git merge --no-ff origin/studentA` 로 `Merge pull request #1 from studentA` 라는 합치는 커밋이 생겼습니다. GitHub 에서 병합하면 이와 같은 이름의 커밋이 main 에 생깁니다.
- 그래프의 맨 위 세 줄: main 에서 갈라진 studentA 자기소개 커밋이 합치는 커밋으로 다시 들어왔습니다.
- `- [deleted]         studentA` - 원격의 studentA 브랜치가 지워졌습니다(Delete branch 버튼과 같은 일).

---

## 9. 병합 뒤 정리 - 내 main 은 저절로 바뀌지 않는다

교재(매.우.중.요): PR 은 GitHub 에서 처리했으므로 **내 컴퓨터의 main 에는 반영되지 않았습니다.** main 으로 옮겨 가서 pull 해야 최신이 됩니다. 팀원이 여럿이면 병합이 끝난 뒤 **모두** pull 합니다.

**치는 명령** (studentA 폴더에서)

```bash
cd studentA
git switch main
git log --oneline -1
git pull origin main
git log --oneline -1
git branch -d studentA
git branch -a
git push origin -d studentA
git fetch -p origin
git branch -a
cd ..
```

**이렇게 나오면 맞습니다**

```text
$ cd studentA
$ git switch main
Switched to branch 'main'
Your branch is up to date with 'origin/main'.
$ git log --oneline -1
e98f8d4 Merge branch 'main' of <연습폴더>/remote/project
$ git pull origin main
From <연습폴더>/remote/project
 * branch            main       -> FETCH_HEAD
   e98f8d4..7f6f600  main       -> origin/main
Updating e98f8d4..7f6f600
Fast-forward
 studentA.txt | 1 +
 1 file changed, 1 insertion(+)
 create mode 100644 studentA.txt
$ git log --oneline -1
7f6f600 Merge pull request #1 from studentA
$ git branch -d studentA
Deleted branch studentA (was fea8a54).
$ git branch -a
* main
  remotes/origin/HEAD -> origin/main
  remotes/origin/main
  remotes/origin/studentA
$ git push origin -d studentA
error: unable to delete 'studentA': remote ref does not exist
error: failed to push some refs to '<연습폴더>/remote/project.git'
$ git fetch -p origin
From <연습폴더>/remote/project
 - [deleted]         (none)     -> origin/studentA
$ git branch -a
* main
  remotes/origin/HEAD -> origin/main
  remotes/origin/main
$ cd ..
```

**읽는 법**
- main 으로 옮겨 간 직후 `git log --oneline -1` 은 아직 옛 커밋(`Merge branch 'main' of ...`)입니다. 내 PR 이 병합됐는데도 내 main 에는 없습니다.
- `git pull origin main` 뒤에야 `Merge pull request #1 from studentA` 가 맨 위로 왔습니다.
- `git branch -d studentA` 로 **내 컴퓨터의** studentA 브랜치를 지웠습니다. `-d` 는 이미 합쳐진 브랜치만 지웁니다(안전장치).
- 그런데 `git branch -a` 에 `remotes/origin/studentA` 가 아직 남아 있습니다. 원격에서는 지워졌는데 내 컴퓨터의 '기억' 이 남은 것입니다.
- 그걸 지우려고 `git push origin -d studentA` 를 치면 `remote ref does not exist` 에러가 납니다. **원격에는 이미 없는 브랜치**라 지울 게 없습니다.
- 정답은 `git fetch -p origin` (`-p` = prune, 가지치기). `- [deleted]         (none)     -> origin/studentA` 와 함께 기억이 정리되고, 마지막 `git branch -a` 에서 사라졌습니다.

---

## 10. 충돌 만들기 - 같은 파일의 같은 줄을 두 브랜치가 고치면

**충돌(conflict)** 은 두 사람이 **같은 파일의 같은 부분**을 다르게 고쳤을 때 생깁니다. 다른 파일이나 같은 파일의 다른 줄이면 git 이 알아서 합칩니다.
교재 순서 그대로 해 봅니다(owner 폴더에서. 실제로는 두 사람이 나눠 하는 일입니다).

1. main 에서 dog · cat 브랜치를 만든다
2. dog 에서 my.txt 를 고쳐 올린다 → PR 로 main 에 병합(dog 브랜치 삭제)
3. cat 으로 옮겨 가서 my.txt 의 같은 줄을 고친다 → PR 로 main 에 병합 시도

**치는 명령 - 1·2단계**

```bash
cd owner
git pull origin main
printf "강아지는 멍멍\n고양이는 야옹\n" > my.txt
git add my.txt
git commit -m "my.txt 추가"
git branch dog
git branch cat
git switch dog
printf "강아지는 왈왈\n고양이는 야옹\n" > my.txt
git commit -am "dog: 첫 줄 수정"
git switch main
git merge --no-ff dog -m "Merge pull request #2 from dog"
git branch -d dog
```

```text
$ cd owner
$ git pull origin main
From <연습폴더>/remote/project
 * branch            main       -> FETCH_HEAD
Already up to date.
$ printf "강아지는 멍멍\n고양이는 야옹\n" > my.txt
$ git add my.txt
$ git commit -m "my.txt 추가"
[main d76f9c6] my.txt 추가
 1 file changed, 2 insertions(+)
 create mode 100644 my.txt
$ git branch dog
$ git branch cat
$ git switch dog
Switched to branch 'dog'
$ printf "강아지는 왈왈\n고양이는 야옹\n" > my.txt
$ git commit -am "dog: 첫 줄 수정"
[dog 8e550c5] dog: 첫 줄 수정
 1 file changed, 1 insertion(+), 1 deletion(-)
$ git switch main
Switched to branch 'main'
Your branch is ahead of 'origin/main' by 1 commit.
  (use "git push" to publish your local commits)
$ git merge --no-ff dog -m "Merge pull request #2 from dog"
Merge made by the 'ort' strategy.
 my.txt | 2 +-
 1 file changed, 1 insertion(+), 1 deletion(-)
$ git branch -d dog
Deleted branch dog (was 8e550c5).
```

**치는 명령 - 3단계**

```bash
git switch cat
cat my.txt
printf "강아지는 컹컹\n고양이는 야옹\n" > my.txt
git commit -am "cat: 첫 줄 수정"
git switch main
git merge --no-ff cat -m "Merge pull request #3 from cat"
git status
cat my.txt
```

**이렇게 나오면 맞습니다**

```text
$ git switch cat
Switched to branch 'cat'
$ cat my.txt
강아지는 멍멍
고양이는 야옹
$ printf "강아지는 컹컹\n고양이는 야옹\n" > my.txt
$ git commit -am "cat: 첫 줄 수정"
[cat 879d7a1] cat: 첫 줄 수정
 1 file changed, 1 insertion(+), 1 deletion(-)
$ git switch main
Switched to branch 'main'
Your branch is ahead of 'origin/main' by 3 commits.
  (use "git push" to publish your local commits)
$ git merge --no-ff cat -m "Merge pull request #3 from cat"
Auto-merging my.txt
CONFLICT (content): Merge conflict in my.txt
Automatic merge failed; fix conflicts and then commit the result.
$ git status
On branch main
Your branch is ahead of 'origin/main' by 3 commits.
  (use "git push" to publish your local commits)

You have unmerged paths.
  (fix conflicts and run "git commit")
  (use "git merge --abort" to abort the merge)

Unmerged paths:
  (use "git add <file>..." to mark resolution)
	both modified:   my.txt

no changes added to commit (use "git add" and/or "git commit -a")
$ cat my.txt
<<<<<<< HEAD
강아지는 왈왈
=======
강아지는 컹컹
>>>>>>> cat
고양이는 야옹
```

**읽는 법**
- cat 브랜치로 옮겨 간 직후 `cat my.txt` 는 `강아지는 멍멍` 입니다. cat 은 dog 이 병합되기 **전**의 main 에서 갈라졌기 때문에 `왈왈` 을 모릅니다.
- `CONFLICT (content): Merge conflict in my.txt` - 첫 줄을 main(dog 덕분에 `왈왈`)과 cat(`컹컹`)이 다르게 고쳐서 git 이 고르지 못했습니다.
- `git status` 의 `both modified:   my.txt` = 양쪽 모두 이 파일을 고쳤다. `(use "git merge --abort" to abort the merge)` = 겁나면 합치기 전으로 되돌릴 수 있다.
- 파일 안에 **충돌 표시줄** 세 개가 생겼습니다.
  - `<<<<<<< HEAD` 부터 `=======` 까지: 지금 브랜치(main, 기준이 되는 쪽)의 내용 `강아지는 왈왈`
  - `=======` 부터 `>>>>>>> cat` 까지: 합치려는 브랜치(cat)의 내용 `강아지는 컹컹`
  - 둘째 줄 `고양이는 야옹` 은 양쪽이 같아서 표시줄 밖에 있습니다.
- GitHub PR 화면이라면 여기서 **Can't automatically merge** 가 뜹니다.

---

## 11. 함정: 표시줄을 남긴 채 add 해도 git 은 막지 않는다

충돌이 난 파일을 고치지 않고 그냥 `git add` 하면 어떻게 될까요?

**치는 명령**

```bash
git add my.txt
git diff --cached --check
```

**이렇게 나오면 맞습니다**

```text
$ git add my.txt
$ git diff --cached --check
my.txt:1: leftover conflict marker
my.txt:3: leftover conflict marker
my.txt:5: leftover conflict marker
```

**읽는 법**
- `git add my.txt` 는 아무 말 없이 성공했습니다. git 에게 add 는 "이 파일 충돌 해결했음" 이라는 표시일 뿐, 안을 검사하지 않습니다.
  이대로 commit 하면 `<<<<<<<` 줄이 든 파일이 main 에 올라가고, 이 파일을 읽는 코드는 깨집니다.
- `git diff --cached --check` 는 add 해 둔 내용에서 남은 표시줄을 찾아 줍니다. `my.txt:1: leftover conflict marker` = 1번 줄에 충돌 표시가 남았다. 1 · 3 · 5번 줄이 `<<<<<<<` · `=======` · `>>>>>>>` 입니다.
- 습관: 충돌을 푼 뒤 commit 하기 전에 `git diff --cached --check` 를 한 번 칩니다. **아무것도 안 나오면** 통과입니다.

---

## 12. 충돌 풀기 - 표시줄을 지우고 남길 내용을 사람이 정한다

충돌은 git 이 대신 결정할 수 없는 일입니다. 어느 쪽을 남길지, 둘을 섞을지 사람이 정해서 파일을 고칩니다. 여기서는 둘을 섞었습니다.

**치는 명령**

```bash
printf "강아지는 왈왈 (컹컹이라고도 함)\n고양이는 야옹\n" > my.txt
git add my.txt
git diff --cached --check
git commit --no-edit
git log --oneline --graph -5
git branch -d cat
git push origin main
cd ..
```

**이렇게 나오면 맞습니다**

```text
$ printf "강아지는 왈왈 (컹컹이라고도 함)\n고양이는 야옹\n" > my.txt
$ git add my.txt
$ git diff --cached --check
$ git commit --no-edit
[main 6fb3e7a] Merge pull request #3 from cat
$ git log --oneline --graph -5
*   6fb3e7a Merge pull request #3 from cat
|\  
| * 879d7a1 cat: 첫 줄 수정
* |   079b6c8 Merge pull request #2 from dog
|\ \  
| |/  
|/|   
| * 8e550c5 dog: 첫 줄 수정
|/  
* d76f9c6 my.txt 추가
$ git branch -d cat
Deleted branch cat (was 879d7a1).
$ git push origin main
To <연습폴더>/remote/project.git
   7f6f600..6fb3e7a  main -> main
$ cd ..
```

**읽는 법**
- 표시줄을 지운 파일을 다시 add 했더니 `git diff --cached --check` 가 **아무것도 찍지 않았습니다.** 통과입니다.
- `git commit --no-edit` 은 git 이 준비해 둔 메시지(`Merge pull request #3 from cat`)를 그대로 쓰라는 뜻입니다. 편집기가 열리지 않습니다.
- 그래프에서 my.txt 추가 → dog 수정이 #2 로 들어오고 → cat 수정이 #3 으로 들어온 흐름이 보입니다.
- push 까지 성공(`... main -> main`)했습니다. 이제 원격 main 의 my.txt 첫 줄은 `강아지는 왈왈 (컹컹이라고도 함)` 입니다.

**GitHub 화면에서 푸는 법** (간단한 충돌일 때)
1. PR 화면의 **Resolve conflicts** 를 누릅니다. 충돌이 여러 개면 위쪽 화살표로 옮겨 다닙니다.
2. 편집 화면에 위와 같은 `<<<<<<<` · `=======` · `>>>>>>>` 가 보입니다. 위쪽이 병합을 시도한 브랜치, 아래쪽이 기준 브랜치입니다(화면 표시를 확인하세요). 표시줄을 지우고 남길 내용으로 고칩니다.
3. 모두 고쳤으면 **Mark as resolved** → **Commit merge** 가 켜집니다. 그다음은 보통의 PR 병합([8])과 같습니다.

---

## 13. Fork - 저장소를 통째로 내 것으로 복사

Collaborator 는 한 저장소를 같이 씁니다. 사람이 100명이 넘으면 브랜치가 뒤엉킵니다. 그래서 큰 협업에서는 **저장소를 통째로 복제(Fork)** 해 각자 자기 원격 저장소에서 일하고, 다 되면 원본(upstream)에 PR 을 보냅니다.

- 원본의 **모든 커밋 기록**이 복제되어 또 하나의 원격 저장소가 생깁니다.
- 복제본에서 무엇을 해도 원본에는 영향이 없습니다.
- 복제본은 원본(**upstream**)과 연결돼 있습니다. 내 복제본은 **origin** 입니다.
- 소규모라도 협력자로 등록하지 않고 Fork 로 일해도 됩니다.
- **public** 저장소는 누구나 Fork 할 수 있습니다(예: https://github.com/trending 의 저장소들).

**GitHub 화면에서 하는 일**
1. 원본 저장소 주소로 가서 **Fork** 를 누릅니다. "main 브랜치만 가져오기(Copy the main branch only)" 를 고를 수 있습니다.
2. 내 계정에 복제 원격 저장소가 생깁니다. 저장소 이름 아래에 **forked from 원본이름** 이 적혀 있습니다.
3. 원본 주인은 **Insights → Forks** 에서 누가 Fork 했는지 볼 수 있습니다.
4. 이제 **복제본**을 clone 합니다(원본이 아니라!).

여기서는 Fork 버튼 대신 `git clone --bare` 로 원본을 통째로 복사해 `remote/fork.git` 을 만듭니다. 이 복제본은 studentB 의 것이라고 정합니다.

**치는 명령**

```bash
git clone --bare remote/project.git remote/fork.git
git clone remote/fork.git myfork
cd myfork
git config --local user.name studentB
git config --local user.email studentB@example.com
git remote -v
git remote add upstream ../remote/project.git
git remote -v
echo "studentB 다녀감" > studentB.txt
git add studentB.txt
git commit -m "studentB.txt 추가"
git push origin main
cd ..
```

**이렇게 나오면 맞습니다**

```text
$ git clone --bare remote/project.git remote/fork.git
Cloning into bare repository 'remote/fork.git'...
done.
$ git clone remote/fork.git myfork
Cloning into 'myfork'...
done.
$ cd myfork
$ git config --local user.name studentB
$ git config --local user.email studentB@example.com
$ git remote -v
origin	<연습폴더>/remote/fork.git (fetch)
origin	<연습폴더>/remote/fork.git (push)
$ git remote add upstream ../remote/project.git
$ git remote -v
origin	<연습폴더>/remote/fork.git (fetch)
origin	<연습폴더>/remote/fork.git (push)
upstream	../remote/project.git (fetch)
upstream	../remote/project.git (push)
$ echo "studentB 다녀감" > studentB.txt
$ git add studentB.txt
$ git commit -m "studentB.txt 추가"
[main 63556da] studentB.txt 추가
 1 file changed, 1 insertion(+)
 create mode 100644 studentB.txt
$ git push origin main
To <연습폴더>/remote/fork.git
   6fb3e7a..63556da  main -> main
$ cd ..
```

**읽는 법**
- 복제본을 clone 했으니 `origin` 은 **복제본(fork.git)** 입니다. 원본 주소는 어디에도 없습니다.
- 그래서 `git remote add upstream ../remote/project.git` 로 원본을 `upstream` 이라는 이름으로 등록했습니다. 두 번째 `git remote -v` 에 origin 두 줄 + upstream 두 줄이 보입니다. (fetch) 는 받아 올 때, (push) 는 올릴 때 쓰는 주소입니다.
- `git push origin main` 은 **복제본**에 올라갔습니다(`To .../remote/fork.git`). 원본 project.git 은 그대로입니다.
- 실제 GitHub 이라면 **(명령만, 실행하지 않았습니다)**

```bash
git clone https://github.com/<내아이디>/<저장소이름>.git          # 내 복제본을 clone
git remote add upstream https://github.com/<원본주인>/<저장소이름>.git
git push origin main
```

---

## 14. 복제본에서 원본으로 Pull Request - 원본 주인이 받아 준다

**GitHub 화면에서 하는 일**
1. 복제본 저장소의 **Contribute → Open pull request** (또는 Pull requests 메뉴)를 누릅니다.
2. 원본(base repository)과 복제본(head repository)을 비교하는 화면이 나옵니다. 원본에 브랜치 규칙([8])이 있으면 리뷰어 승인이 필요하다고 표시됩니다.
3. 원본 주인은 원본 저장소의 **Pull requests** 탭에서 그 요청을 열어, 보통의 PR 병합과 똑같이 처리합니다.

여기서는 원본 주인(owner)이 복제본의 main 을 받아 합치는 것으로 대신합니다. 병합한 김에 owner 가 공지 파일도 하나 더 올립니다.

**치는 명령**

```bash
cd owner
git remote add fork ../remote/fork.git
git fetch fork
git merge --no-ff fork/main -m "Merge pull request #4 from studentB/main"
echo "공지: 금요일 리뷰" > notice.txt
git add notice.txt
git commit -m "공지 추가"
git push origin main
cd ..
```

**이렇게 나오면 맞습니다**

```text
$ cd owner
$ git remote add fork ../remote/fork.git
$ git fetch fork
From ../remote/fork
 * [new branch]      main       -> fork/main
$ git merge --no-ff fork/main -m "Merge pull request #4 from studentB/main"
Merge made by the 'ort' strategy.
 studentB.txt | 1 +
 1 file changed, 1 insertion(+)
 create mode 100644 studentB.txt
$ echo "공지: 금요일 리뷰" > notice.txt
$ git add notice.txt
$ git commit -m "공지 추가"
[main 82c1577] 공지 추가
 1 file changed, 1 insertion(+)
 create mode 100644 notice.txt
$ git push origin main
To <연습폴더>/remote/project.git
   6fb3e7a..82c1577  main -> main
$ cd ..
```

**읽는 법**
- owner 는 복제본을 `fork` 라는 이름으로 등록하고 fetch 해서 `fork/main` 을 받았습니다. GitHub 은 PR 을 열면 이 일을 알아서 합니다.
- `Merge pull request #4 from studentB/main` 으로 studentB.txt 가 원본 main 에 들어왔습니다.
- 그 뒤 owner 가 `공지 추가` 를 원본에 올렸습니다. 이제 **원본이 복제본보다 앞서 있습니다.** 다음 섹션의 출발점입니다.

---

## 15. 복제본 동기화 (Sync fork) - 원본의 새 커밋을 내 복제본으로

원본에서 병합이 끝나면 GitHub 의 복제 저장소 화면에 **Sync fork → Update branch** 가 켜집니다. 누르면 원본의 새 커밋이 복제본으로 옵니다.
명령으로는 upstream 에서 받아 와 합치고, 내 복제본(origin)에 올립니다.

**치는 명령** (myfork 폴더에서)

```bash
cd myfork
git fetch upstream
git status
git log --oneline -1 upstream/main
git merge upstream/main
git log --oneline -3
git push origin main
cd ..
```

**이렇게 나오면 맞습니다**

```text
$ cd myfork
$ git fetch upstream
From ../remote/project
 * [new branch]      main       -> upstream/main
$ git status
On branch main
Your branch is up to date with 'origin/main'.

nothing to commit, working tree clean
$ git log --oneline -1 upstream/main
82c1577 공지 추가
$ git merge upstream/main
Updating 63556da..82c1577
Fast-forward
 notice.txt | 1 +
 1 file changed, 1 insertion(+)
 create mode 100644 notice.txt
$ git log --oneline -3
82c1577 공지 추가
2ffd147 Merge pull request #4 from studentB/main
6fb3e7a Merge pull request #3 from cat
$ git push origin main
To <연습폴더>/remote/fork.git
   63556da..82c1577  main -> main
$ cd ..
```

**읽는 법**
- `git fetch upstream` 뒤에 친 `git status` 가 `Your branch is up to date with 'origin/main'.` 이라고 합니다. 그런데 바로 아래 `git log -1 upstream/main` 은 `공지 추가` 로, 내 main 에 없는 커밋입니다.
  **status 는 origin(내 복제본)하고만 비교합니다.** 원본(upstream)이 앞서 있어도 알려 주지 않습니다. 이것이 Fork 의 함정입니다.
- `git merge upstream/main` 은 `Fast-forward` 로 끝났습니다. 내 쪽에 새 커밋이 없었기 때문입니다.
- 마지막 push 로 복제본(fork.git)도 원본과 같아졌습니다. 내 컴퓨터 → 복제본 순서로 맞춰야 GitHub 화면의 복제본도 최신이 됩니다.
- 복제본에서 충돌이 나면 [10]~[12] 와 똑같이 풉니다.

---

## 16. 협력자 삭제와 명령 한눈에

**협력자 삭제** - 저장소 **Settings → Collaborators** 에서 그 사람 옆의 삭제(Remove)를 누릅니다. 이후 그 사람은 push 할 수 없습니다.

| 하고 싶은 일 | 명령 |
|---|---|
| 원격 저장소 가져오기 | `git clone <주소> <폴더>` |
| 이 저장소에서만 쓸 이름 · 메일 | `git config --local user.name <이름>` / `user.email <메일>` |
| 원격 새 커밋 받아만 오기 | `git fetch origin` |
| 받아서 합치기 | `git pull origin main` |
| pull 합치는 방식 정하기 | `git config pull.rebase false` (merge) |
| 원격보다 앞/뒤인지 보기 | `git fetch` 다음에 `git status` |
| 새 브랜치 만들고 옮기기 | `git switch -c <브랜치>` |
| 브랜치 처음 올리기 | `git push -u origin <브랜치>` |
| 브랜치 모두 보기 | `git branch -a` |
| 합쳐진 로컬 브랜치 지우기 | `git branch -d <브랜치>` |
| 원격 브랜치 지우기 | `git push origin --delete <브랜치>` |
| 원격에서 지워진 브랜치 기억 정리 | `git fetch -p origin` |
| 충돌 표시 남았나 검사 | `git diff --cached --check` |
| 합치기 취소 | `git merge --abort` |
| 원본 저장소 등록 (Fork) | `git remote add upstream <원본주소>` |
| 원본 따라잡기 (Fork) | `git fetch upstream` → `git merge upstream/main` → `git push origin main` |

---

## 함정 모음 - 에러가 나는 것과 안 나는 것

| 함정 | 겉으로 보이는 것 | 왜 문제인가 / 어떻게 피하나 | 섹션 |
|---|---|---|---|
| 1. 받지 않고 push | `! [rejected] ... (fetch first)` | 에러가 나서 차라리 낫습니다. **commit 하기 전에 pull** | [4] |
| 2. 갈라진 뒤 pull | `fatal: Need to specify how to reconcile divergent branches.` | 합치는 방식을 안 정했기 때문. `git config pull.rebase false` 후 다시 pull | [5] |
| 3. 표시줄 남긴 채 add | **아무 말 없음** | 깨진 파일이 main 에 올라갑니다. commit 전에 `git diff --cached --check` | [11] |
| 4. PR 병합 후 pull 안 함 | **아무 말 없음** | 내 main 이 옛날 상태. 다음에 고치면 [4]·[5] 가 다시 일어납니다. 병합 뒤 모두 `git switch main` → `git pull` | [9] |
| 5. 이미 지워진 원격 브랜치 삭제 | `remote ref does not exist` | 원격에는 없고 내 기억에만 있습니다. `git fetch -p origin` | [9] |
| 6. Fork 에서 status 만 믿음 | `up to date with 'origin/main'` | origin(내 복제본)하고만 비교합니다. `git fetch upstream` 후 `git log upstream/main` 으로 확인 | [15] |

에러가 나는 1 · 2 · 5 는 git 이 막아 주는 것이고, **아무 말 없는 3 · 4 · 6 이 진짜 위험합니다.**

---

## 실습 ① - 내 이름 브랜치에 자기소개를 올리고 확인하기

**[문제]** `git-lab` 폴더에서 원본 저장소(`remote/project.git`)를 `me` 라는 폴더로 clone 하고, 다음을 하세요.

1. 이 폴더에서만 쓸 이름 `student`, 메일 `student@example.com` 을 정합니다
2. `student` 라는 브랜치를 만들고 옮겨 갑니다
3. `student.txt` 에 자기소개 한 줄을 적고 커밋합니다 (메시지: `student 자기소개`)
4. 원격에 처음 올리면서 짝을 기억시킵니다
5. 내 브랜치와 원격 브랜치를 모두 보여 줍니다

**[예상]**
- push 결과에 `* [new branch]      student -> student` 와 `branch 'student' set up to track 'origin/student'.` 두 줄이 나옵니다.
- 마지막 목록에 `* student` (지금 브랜치)와 `remotes/origin/student` 가 함께 보입니다. `remotes/origin/studentA` 는 **없어야** 합니다([9]에서 지워졌으니까).

**힌트**: [3]의 clone·config, [7]의 브랜치·push 를 이어 붙이면 됩니다. 4번은 `-u` 를 잊지 마세요.

**정답 명령** (git-lab 폴더에서)

```bash
git clone remote/project.git me
cd me
git config --local user.name student
git config --local user.email student@example.com
git switch -c student
echo "안녕하세요, student 입니다." > student.txt
git add student.txt
git commit -m "student 자기소개"
git push -u origin student
git branch -a
```

**실제로 돌린 화면**

```text
$ git clone remote/project.git me
Cloning into 'me'...
done.
$ cd me
$ git config --local user.name student
$ git config --local user.email student@example.com
$ git switch -c student
Switched to a new branch 'student'
$ echo "안녕하세요, student 입니다." > student.txt
$ git add student.txt
$ git commit -m "student 자기소개"
[student c6864f7] student 자기소개
 1 file changed, 1 insertion(+)
 create mode 100644 student.txt
$ git push -u origin student
To <연습폴더>/remote/project.git
 * [new branch]      student -> student
branch 'student' set up to track 'origin/student'.
$ git branch -a
  main
* student
  remotes/origin/HEAD -> origin/main
  remotes/origin/main
  remotes/origin/student
```

**읽는 법**
- clone 은 원본의 지금 모습(공지 · studentB.txt 까지 들어간 main)을 가져옵니다.
- `git branch -a` 에 원격 브랜치가 main 과 student 둘뿐입니다. [8]에서 studentA 브랜치를 원격에서 지웠으니 새로 clone 한 me 폴더에는 처음부터 없습니다.
- 실제 GitHub 이었다면 다음 단계는 GitHub 화면에서 `base: main ← compare: student` 로 Pull Request 를 만드는 것입니다([8]).

---

## 실습 ② - 점검 일정 충돌을 직접 만들고 풀기

**[문제]** 실습 ① 의 me 폴더에서 이어서 합니다.

1. main 으로 돌아가 `plan.txt` 를 만듭니다. 두 줄: `1호기 점검: 월요일` / `2호기 점검: 화요일`. 커밋 메시지 `점검 계획 추가`
2. `fix-day` 브랜치를 만들어 1호기를 **수요일**로 고치고 커밋합니다 (`1호기 수요일로`)
3. main 으로 돌아가 1호기를 **목요일**로 고치고 커밋합니다 (`1호기 목요일로`)
4. main 에서 `fix-day` 를 합칩니다. 충돌이 납니다
5. 정비팀과 상의한 결과 **수요일**로 정했다고 하고 충돌을 풉니다. 표시줄이 남지 않았는지 검사한 뒤 커밋합니다
6. 그래프로 확인하고 `fix-day` 브랜치를 지웁니다

**[예상]**
- 4번에서 `CONFLICT (content): Merge conflict in plan.txt`, 파일 안에 `<<<<<<< HEAD` / `1호기 점검: 목요일` / `=======` / `1호기 점검: 수요일` / `>>>>>>> fix-day` 가 보입니다. `2호기 점검: 화요일` 은 표시줄 밖입니다.
- 5번의 `git diff --cached --check` 는 **아무것도 찍지 않아야** 합니다.
- 6번 그래프 맨 위가 `Merge branch 'fix-day'` 이고, 그 아래로 `1호기 수요일로` 와 `1호기 목요일로` 두 줄기가 `점검 계획 추가` 에서 갈라져 있습니다.

**힌트**: 파일 두 줄을 한 번에 쓰려면 `printf "첫 줄\n둘째 줄\n" > plan.txt`. 이미 추적 중인 파일을 고친 뒤에는 `git commit -am "메시지"` 로 add 와 commit 을 한 번에 할 수 있습니다. 충돌 해결 순서는 [12] 그대로입니다.

**정답 명령**

```bash
git switch main
printf "1호기 점검: 월요일\n2호기 점검: 화요일\n" > plan.txt
git add plan.txt
git commit -m "점검 계획 추가"
git switch -c fix-day
printf "1호기 점검: 수요일\n2호기 점검: 화요일\n" > plan.txt
git commit -am "1호기 수요일로"
git switch main
printf "1호기 점검: 목요일\n2호기 점검: 화요일\n" > plan.txt
git commit -am "1호기 목요일로"
git merge fix-day
cat plan.txt
printf "1호기 점검: 수요일\n2호기 점검: 화요일\n" > plan.txt
git add plan.txt
git diff --cached --check
git commit --no-edit
git log --oneline --graph -4
git branch -d fix-day
cd ..
```

**실제로 돌린 화면**

```text
$ git switch main
Switched to branch 'main'
Your branch is up to date with 'origin/main'.
$ printf "1호기 점검: 월요일\n2호기 점검: 화요일\n" > plan.txt
$ git add plan.txt
$ git commit -m "점검 계획 추가"
[main e6f0d69] 점검 계획 추가
 1 file changed, 2 insertions(+)
 create mode 100644 plan.txt
$ git switch -c fix-day
Switched to a new branch 'fix-day'
$ printf "1호기 점검: 수요일\n2호기 점검: 화요일\n" > plan.txt
$ git commit -am "1호기 수요일로"
[fix-day e5fe1ac] 1호기 수요일로
 1 file changed, 1 insertion(+), 1 deletion(-)
$ git switch main
Switched to branch 'main'
Your branch is ahead of 'origin/main' by 1 commit.
  (use "git push" to publish your local commits)
$ printf "1호기 점검: 목요일\n2호기 점검: 화요일\n" > plan.txt
$ git commit -am "1호기 목요일로"
[main 23a7058] 1호기 목요일로
 1 file changed, 1 insertion(+), 1 deletion(-)
$ git merge fix-day
Auto-merging plan.txt
CONFLICT (content): Merge conflict in plan.txt
Automatic merge failed; fix conflicts and then commit the result.
$ cat plan.txt
<<<<<<< HEAD
1호기 점검: 목요일
=======
1호기 점검: 수요일
>>>>>>> fix-day
2호기 점검: 화요일
$ printf "1호기 점검: 수요일\n2호기 점검: 화요일\n" > plan.txt
$ git add plan.txt
$ git diff --cached --check
$ git commit --no-edit
[main 569016b] Merge branch 'fix-day'
$ git log --oneline --graph -4
*   569016b Merge branch 'fix-day'
|\  
| * e5fe1ac 1호기 수요일로
* | 23a7058 1호기 목요일로
|/  
* e6f0d69 점검 계획 추가
$ git branch -d fix-day
Deleted branch fix-day (was e5fe1ac).
$ cd ..
```

**읽는 법**
- 1호기 줄을 양쪽이 다르게 고쳐 충돌했고, 2호기 줄은 아무도 안 고쳐 그대로 남았습니다. 충돌은 **줄 단위**로 납니다.
- 이번 merge 에는 `-m` 을 주지 않아서 git 이 `Merge branch 'fix-day'` 라는 기본 메시지를 붙였습니다.
- `git branch -d fix-day` 가 성공(`Deleted branch fix-day`)한 것은 fix-day 가 main 에 다 합쳐졌다는 확인이기도 합니다. 덜 합쳐진 브랜치였다면 `-d` 가 거절합니다.
- 실제 팀이라면 5번의 "수요일로 정했다" 가 가장 중요한 단계입니다. 충돌은 git 이 아니라 **사람끼리 정할 일**이 생겼다는 신호입니다.

---

## 정리 - 다음 시간에 물어볼 것

- commit 하기 전에 pull 해야 하는 이유를 [4]의 거절 메시지로 설명할 수 있나요?
- fetch 와 pull 의 차이를 `git status` 의 "behind ... can be fast-forwarded" 로 설명할 수 있나요?
- PR 을 병합한 뒤 내 컴퓨터에서 해야 할 명령 세 가지는? (`git switch main` · `git pull` · `git branch -d` + 필요하면 `git fetch -p`)
- 충돌 표시줄 세 개가 각각 무엇을 가르는지, 그리고 add 전에 무엇으로 검사하는지?
- Fork 에서 origin 과 upstream 은 각각 무엇인가요?

> 이 문서의 모든 "이렇게 나오면 맞습니다" 는 git 2.56 에서 `git-lab` 연습 폴더를 만들어 실제로 돌린 출력입니다(경로만 `<연습폴더>` 로 줄임).
> GitHub 웹 화면 단계와 `https://github.com/...` 주소가 들어간 명령은 실행하지 않았습니다. 화면 이름(버튼 글자)은 GitHub 이 바꾸면 달라질 수 있습니다.
