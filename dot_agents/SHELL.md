# SHELL

## 파일 구성
- 셸 설정은 chezmoi로 관리함
  - 소스: `~/.local/share/chezmoi`
- 업무 설정은 private 저장소 소스 `~/.local/share/chezmoi-work`에 있음
  - 이 소스는 `chezmoi` 대신 `chezmoi_work`(셸 함수)로 다룸
  - 에이전트는 `chezmoi --source "$CHEZMOI_WORK_SOURCE" --persistent-state "$CHEZMOI_WORK_STATE"`를 쓸 것

| 대상 | 소스 | 용도 |
|---|---|---|
| `~/.zshrc` | `dot_zshrc.tmpl` | 프레임워크·플러그인 로딩, hook |
| `~/Shell/commands.sh` | `Shell/private_executable_commands.sh.tmpl` | 함수 |
| `~/Shell/aliases.sh` | `Shell/aliases.sh` | alias |
| `~/Shell/exports.sh` | `Shell/exports.sh` | PATH, 환경변수 |
| `~/Shell/work.sh` | `Shell/work.sh` (chezmoi-work) | 업무 전용 설정 |
| `~/Shell/local.sh` | `Shell/create_local.sh` | 기기 전용 설정 |
| `~/.secrets.zsh` | `dot_secrets.zsh.tmpl` | 비밀값 |

## alias·함수 추가
- 위 표의 용도에 맞는 파일에 추가할 것
  - 특정 기기에서만 쓰는 설정은 `local.sh`에 둘 것
  - 회사 계정·인프라처럼 공개하면 안 되는 설정은 `work.sh`에 둘 것
- 토큰, 비밀번호 같은 비밀값은 1Password me-sa vault에 두고 `dot_secrets.zsh.tmpl`에 `onepasswordRead`로 추가할 것
  - `~/.secrets.zsh`는 apply 때 덮어써지므로 직접 수정 금지
  - 다른 파일에 하드코딩 금지
- 1Password 서비스 어카운트 토큰(`OP_SERVICE_ACCOUNT_TOKEN`) export 금지
  - export하면 chezmoi의 `onepasswordRead`가 실패함
  - `with_me_sa <명령>`(me-sa 금고), `with_im_sa <명령>`(im-sa 금고, chezmoi-work)으로 명령 하나에만 넣을 것
- 추가하기 전에 `ls_shell`과 `type <name>`으로 이름이 겹치는지 확인할 것
  - OMZ 플러그인(git, docker, kubectl 등)이 정의한 alias와도 겹치면 안 됨
- `ls_shell`은 grep으로 목록을 뽑음
  - 함수는 줄 맨 앞에 `name() {` 형식으로 정의할 것
  - alias는 줄 맨 앞에 `alias name=` 형식으로 정의할 것
  - 이름에는 소문자와 `_`만 쓸 것
- 인자가 필요한 함수는 인자 없이 호출됐을 때 제목, `Usage`, 예시를 출력하고 `return 0` 할 것
- 출력에는 `print_bold`, `print_green`, `print_yellow`, `print_red` 헬퍼를 쓰고, 메시지는 한글로 쓸 것
- 함수 안의 변수는 `local`로 선언할 것
- 삭제, reset, force push처럼 되돌릴 수 없는 작업은 실행 전에 `[y/N]` 확인을 받을 것
- `commands.sh`는 템플릿임
  - 함수 본문에 `{{`가 있으면 `{{ "{{...}}" }}` 형태로 이스케이프할 것

## chezmoi 반영
- 대상 파일이 아니라 소스 파일을 수정할 것
  - 템플릿(`.tmpl`) 파일은 `chezmoi re-add`가 소스를 갱신하지 않음
- 수정하기 전에 `chezmoi diff <대상>`으로 대상 쪽에 반영되지 않은 변경이 있는지 확인할 것
  - 있으면 apply 시 덮어써지므로 사용자에게 먼저 알릴 것
- 소스를 수정한 뒤 다음 순서로 적용할 것
  1. `chezmoi diff <대상>`으로 바뀌는 내용 확인
  2. `chezmoi apply <대상>` 실행
  3. `zsh -n <대상>`으로 문법 검사
  4. `zsh -ic 'type <name>'`으로 로드 확인
- `local.sh`는 `create_` 파일이라 처음 한 번만 만들어짐
  - 기기 전용 설정은 대상 파일 `~/Shell/local.sh`를 직접 수정할 것
  - 소스 `create_local.sh`는 새 기기의 기본값을 바꿀 때만 수정할 것
- 커밋·푸시는 사용자가 요청할 때 `/chezmoi-sync` 스킬 절차로 진행할 것
  - 셸 함수 `chezmoi_sync`는 커밋 메시지를 대화형으로 입력받으므로 에이전트는 쓰지 말 것
