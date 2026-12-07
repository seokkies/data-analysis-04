# 22단원 git 협업: 브랜치·Pull Request·충돌·Fork

원본: source/학생배포_12-22단원/22_git_협업.md ([번호]는 원본 섹션 번호)

## 1. 이 단원에서 하는 일

- 혼자 쓰던 저장소를 짝과 둘이 쓴다. 같은 파일을 둘이 고치면 무엇이 겹치는지, 겹치면 어떻게 푸는지를 명령으로 직접 겪는다.
- 두 가지 협업 방식을 배운다. Collaborator는 저장소 하나에 짝을 등록해 같이 push하는 방식(소규모), Fork는 남의 저장소를 내 계정으로 통째 복사해 고친 뒤 Pull Request로 합쳐 달라고 요청하는 방식이다.
- [1][2]의 Waterfall·Agile·Scrum·Kanban은 명령 없이 읽는 부분이다. Waterfall은 단계를 순서대로 끝내며 가고, Agile은 짧은 주기로 만들고 고치기를 반복한다. Scrum은 2~4주 스프린트로, Kanban은 To Do -> In Progress -> Done 칸으로 일을 굴린다. 둘 다 "작게 나눠 자주 합친다"라서 브랜치와 PR이 필요해진다.
- 윈도우는 Git Bash에서 친다. 원본의 "혼자 연습" 무대([4])는 맥 bash에서 돌려 본 것이고 윈도우 Git Bash에서는 돌려 보지 않았다고 적혀 있다.

## 2. 핵심 명령 표

이 단원은 타입이 아니라 "명령을 치면 화면에 무엇이 나오고 저장소가 어떻게 바뀌나"를 읽는 것이 핵심이다.

| 명령 | 화면에 나오는 것 / 바뀌는 것 | 언제 쓰나 |
|---|---|---|
| `git init` | 첫 브랜치가 master로 만들어질 수 있음(hint는 에러가 아님) | 저장소 시작 |
| `git branch -M main` | 브랜치 이름을 main으로. 이미 main이어도 에러 없음 | 첫 commit 뒤 |
| `git remote add origin 주소` | 아무것도 안 찍힘. GitHub 주소에 origin이라는 별명 | 원격 연결 |
| `git push -u origin main` | `branch 'main' set up to track 'origin/main'` | 첫 push. 다음부터 `git push`만 |
| `git clone 주소 [새이름]` | 폴더를 만들고 origin 자동 등록 | 저장소 받기. 같은 이름 폴더가 있으면 새이름 |
| `git push` 거절 | `! [rejected] ... (fetch first)`, 내 커밋은 그대로 | 남이 먼저 push했을 때 |
| `git config --global pull.rebase false` | 아무것도 안 찍힘. pull은 merge로 합치겠다고 정해 둠 | pull이 `Need to specify how to reconcile`로 멈췄을 때 |
| `git pull --no-edit origin main` | `Merge made by the 'ort' strategy.` | 합친 커밋 만들고 편집 창 없이 |
| `git checkout -b 이름` (= `git switch -c`) | `Switched to a new branch` | 브랜치 만들고 바로 이동 |
| `git branch 이름` | 아무것도 안 찍힘. 만들기만 하고 이동 안 함 | 브랜치 미리 만들기 |
| `git push -u origin 이름` | `[new branch]` | 내 브랜치 올리기. main에는 PR로 합침 |
| `git merge 이름` | `Fast-forward` 또는 `CONFLICT` | 브랜치 합치기 |
| `git merge --abort` | 합치다 멈춘 상태를 되돌림 | 충돌을 풀다 처음으로 |
| `git branch -d 이름` / `git push origin -d 이름` / `git fetch -p origin` | 내 브랜치 삭제 / GitHub 브랜치 삭제 / 옛 원격 기록 정리 | PR 끝난 뒤 정리. 직접 칠 것 |
| `git branch -a` | `*`가 현재 브랜치, `remotes/origin/...`이 원격 기록 | 브랜치 확인 |
| `git remote -v` | origin과 upstream 주소 | 어디로 push·pull하는지 확인 |
| `git log --oneline --graph -4` | 커밋을 한 줄씩 갈래 그림과 함께 | 합쳐진 모양 확인 |
| `git status --short` | `??`는 git이 아직 모르는 새 파일 | 짧게 상태 보기 |

## 3. 흐름 (원본 순서)

### A. 공유 저장소 만들기 ([5])

```bash
cd ~/pc-a && mkdir team && cd team
git init                                  # hint: master로 시작한다는 안내(에러 아님)
echo "# team" > README.md
git add README.md
git commit -m "first commit"              # [master (root-commit) ...]
git branch -M main                        # 이름을 main으로
git branch                                # * main
git remote add origin https://github.com/partner-a/team.git
git push -u origin main
```

### B. 협력자 등록과 clone, push 거절 ([6] [7])

웹 단계: 주인이 Settings -> Collaborators -> Add people, 짝이 초대 메일에서 Accept invitation.

```bash
cd ~/pc-b && git clone https://github.com/partner-a/team.git && cd team   # B
# A가 먼저 README에 한 줄 commit·push한 뒤, B는 모른 채 자기 파일을 commit
git push origin main                       # [rejected] (fetch first)
git config --global pull.rebase false
git pull --no-edit origin main             # Merge made by the 'ort' strategy.
git push origin main                       # 성공
```

push가 거절돼도 내 커밋은 사라지지 않는다. pull로 합친 뒤 다시 push하면 된다. commit 전에 pull을 해 두면 그사이 아무도 push하지 않은 한 거절되지 않는다.

### C. 내 이름 브랜치 -> PR -> 정리 ([8] [11] [12])

```bash
git checkout -b partner-b                  # 브랜치 만들고 이동
echo "안녕하세요. 저는 partner-b 입니다." > partner-b.txt
git add partner-b.txt
git commit -m "partner-b 자기소개"
git push -u origin partner-b               # 올린 것은 main이 아니라 partner-b 브랜치
# 웹: Compare & pull request (base: main <- compare: partner-b) -> 짝이 Approve -> Merge pull request -> Delete branch
git checkout main                          # 이제 내 컴퓨터 main으로
git pull origin main                       # Fast-forward. partner-b.txt이 들어옴
git branch -d partner-b                    # 내 브랜치 삭제
git fetch -p origin                        # GitHub에서 지운 브랜치의 옛 기록 정리
```

PR을 낸 사람은 자기 PR을 Approve할 수 없다. 승인 1명 규칙이면 짝이 승인해야 한다. 규칙(Ruleset)을 켜면 main에 바로 push하는 것이 막히므로 [7]의 push 실습은 규칙을 켜기 전에 한다. 무료 계정은 public 저장소에서만 규칙이 걸린다.

### D. 충돌 만들기와 풀기 ([14] [15])

```bash
git branch dog && git branch cat           # my.txt가 main에 있는 상태에서 두 브랜치 만들기
git checkout dog
echo "저는 강아지를 좋아합니다." >> my.txt
git add my.txt && git commit -m "dog: 강아지 한 줄"
git checkout main && git merge dog         # Fast-forward (충돌 불가)
git checkout cat                           # cat은 dog를 합치기 전에 만든 브랜치라 강아지 줄이 없음
echo "저는 고양이를 좋아합니다." >> my.txt
git add my.txt && git commit -m "cat: 고양이 한 줄"
git checkout main
git merge cat                              # CONFLICT (content): Merge conflict in my.txt
git status                                 # both modified: my.txt
cat my.txt                                 # <<<<<<< HEAD / ======= / >>>>>>> cat
```

해결은 세 단계다. 남길 내용을 정해 파일을 고치고, 표시 줄 세 개(`<<<<<<<` `=======` `>>>>>>>`)를 지우고, `git add`하고 commit한다. 원본은 둘 다 남겼다.

```bash
git add my.txt
git commit -m "dog 와 cat 충돌 해결: 둘 다 남김"
git push origin main
git log --oneline --graph -4               # 두 갈래가 맨 위 커밋에서 다시 만남
```

로컬에서는 위가 지금 서 있는 브랜치(main), 아래가 들어오는 브랜치(cat)다. GitHub 웹에서는 cat이 위, main이 아래다. 웹에서 풀 때는 PR 아래 Resolve conflicts -> 표시 지우고 내용 고침 -> Mark as resolved -> Commit merge다.

### E. Fork와 upstream 동기화 ([9] [17] [18])

웹: 원본 저장소에서 Fork -> Create fork. 이름의 뜻은 다음과 같다.

| 이름 | 무엇 | 어디 |
|---|---|---|
| upstream | 원본 저장소 | 남의 GitHub (partner-a/team) |
| origin | 내 복사본(Fork한 것) | 내 GitHub (partner-b/team) |
| 로컬 | origin을 clone한 것 | 내 컴퓨터 |

```bash
git clone https://github.com/partner-b/team.git my-fork    # 내 복사본을 clone (주소의 아이디는 내 아이디)
cd my-fork && git remote -v                # origin이 내 복사본인지 확인
git add 인사.txt && git commit -m "fork: 인사 파일 추가"
git push origin main                       # 내 복사본에 올림 -> 웹에서 Contribute -> Open pull request로 원본에 PR
# 원본에 새 커밋이 생긴 뒤 따라잡기
git remote add upstream https://github.com/partner-a/team.git
git fetch upstream
git checkout main
git merge upstream/main                    # Fast-forward
git push origin main                       # 내 복사본(GitHub)에 올림
```

Fork는 저절로 원본을 따라가지 않는다. 웹의 Sync fork 버튼과 위 네 줄이 같은 결과를 낸다.

## 4. 오류 없이 틀린 일이 벌어지는 함정

- 교재 PDF에서 명령을 복사해 붙이기: `git branch -d`, `git push origin -d`, `git fetch -p origin`의 `-` 자리에 하이픈이 아니라 en dash(–)가 인쇄돼 있다. fetch는 에러(`fatal: '–p' does not appear to be a git repository`)가 나지만, branch는 partner-b를 지우지 않고 이상한 이름의 새 브랜치를 만들고, push는 그 브랜치를 올리면서 지운 partner-b를 GitHub에 되살린다. 둘 다 에러가 없다. 직접 친다.
- `>`와 `>>`: `>>`는 파일 끝에 덧붙이고, `>` 하나는 파일을 새로 써서 있던 내용을 지운다. 충돌 실습에서 `>>`를 써야 한 줄이 추가된다.
- `Your branch is up to date with 'origin/main'`은 "GitHub와 같다"가 아니라 "마지막으로 받아 온 기록과 같다"다. GitHub에서 합친 것은 모르고, 바로 다음 pull에서 들어온다.
- PR을 GitHub에서 합쳐도 내 컴퓨터 main에는 아직 안 들어와 있다. main으로 가서 pull해야 한다(교재가 매우 중요하다고 한 단계). 브랜치를 지워도 `remotes/origin/partner-b`처럼 옛 기록은 내 컴퓨터에 남는다. `git fetch -p origin`으로 정리한다.
- master와 main: 내 컴퓨터는 master, GitHub은 main이라 그대로 push하면 이름이 갈린다. 첫 commit 뒤 `git branch -M main`을 친다. 윈도우 Git 기본 설치는 master, 맥 Xcode git은 main으로 시작하기도 해서 화면이 사람마다 다르다.
- 충돌 표시를 지우지 않고 add·commit하면 `<<<<<<<` 줄이 그대로 파일에 들어간다. 표시 기호는 교재(5개)와 달리 실제로 7개씩이다.
- origin과 upstream: Fork에서는 내 복사본이 origin이고 원본이 upstream이다. 교재 설명 몇 곳은 원본을 origin이라 불러 반대로 읽힌다.
- 한글 파일 이름은 기본 설정에서 `"\354\235\270..."`처럼 숫자로 나온다. 깨진 것이 아니고 `git config --global core.quotepath false`로 한글로 보인다. 브랜치·파일 이름은 영어 아이디로 짓는 편이 덜 막힌다.
- VS Code 터미널이 윈도우 기본 PowerShell 5.1이면 `>`·`>>`가 UTF-16으로 써서 한글이 깨질 수 있다. Git Bash를 쓰거나 파일은 편집기에서 만든다.
- `git pull`이 `fatal: Need to specify how to reconcile divergent branches`로 멈추는 것은 윈도우 Git에서는 안 생긴다(설치 기본값에 pull.rebase false). 대신 합친 커밋의 메시지 편집 창(Vim)이 열리므로 `Esc`, `:wq`, Enter로 닫는다.
- 맥 zsh는 줄 끝 `# 설명`까지 명령으로 읽어 이상한 이름의 폴더가 생길 수 있다. 한 줄씩, `#` 앞까지만 붙여 넣는다.
- GitHub은 git 명령에 계정 비밀번호를 받지 않는다. 윈도우는 첫 push에서 브라우저 로그인 창이 뜨고, 터미널이 `Password`를 물으면(맥) 토큰(personal access token)을 넣는다.
- 같은 이름 폴더(`team`)가 이미 있는 곳에서 내 복사본을 `git clone 주소`하면 거절된다(`destination path 'team' already exists`). 주소 뒤에 새 폴더 이름(`my-fork`)을 붙인다. 이 경우는 에러가 나서 바로 알 수 있다.

## 5. 한 줄 정리

push가 거절되면 pull로 합쳐 다시 push하고, 충돌은 표시 세 줄을 지우고 add·commit하며, Fork에서는 origin이 내 복사본·upstream이 원본이고, 명령은 교재에서 복사하지 말고 직접 친다.
