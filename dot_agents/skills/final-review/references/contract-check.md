# YAML·구현 대조

정본 `openapi.yaml` 과 구현이 같은 계약인지 확인한다. 다르면 구현이 계약을 어긴 것이다.

## 구현이 OpenAPI 문서를 내보낼 수 있을 때

1. 구현의 OpenAPI 문서를 내보낸다. 방법은 저장소를 읽고 찾는다(서버가 노출하는 문서 주소, 빌드 도구의 내보내기 작업).
2. `oasdiff` 로 비교한다. 설치는 저장소와 환경의 방식(패키지 관리자, 저장소의 도구 설정)을 먼저 찾는다. 없으면 macOS는 `brew install oasdiff`, 그 밖에는 `go install github.com/oasdiff/oasdiff@latest` 나 컨테이너 이미지(`tufin/oasdiff`)로 실행한다. 어느 방법도 안 되면 "내보낼 수 없을 때" 절로 간다.
   ```bash
   oasdiff diff <폴더>/openapi.yaml <내보낸 파일> --exclude-elements examples,description,title,summary
   ```
   - 인자 순서는 기준(계약), 변경(구현)이다.
   - 출력이 비어 있으면 같다. 경로·메서드·파라미터·스키마·상태 코드의 차이만 남기려고 예시와 설명류는 뺀다.
   - 차이를 CI처럼 실패로 다루려면 `--fail-on-diff` 를 붙인다.
3. 차이마다 어느 쪽이 맞는지 `openapi.yaml` 로 판단한다.
   - 구현이 계약과 다르면 계약 위반이다. 구현을 고친다.
   - 계약이 틀렸다면 구현을 고치지 않고 `api-spec` 의 확정 뒤 변경 절차로 간다.
4. 결과를 `reviews/final-contract.md` 에 쓴다: 비교한 두 파일, 명령, 차이 목록, 처리.

## 내보낼 수 없거나 oasdiff를 쓸 수 없을 때

- YAML 예시 기반 API 테스트(`tdd` 의 첫 테스트)가 통과했는지만 확인한다.
- `reviews/final-contract.md` 에 "내보낼 수 없거나 oasdiff를 쓸 수 없어 대조는 하지 않았고, YAML 예시 기반 API 테스트로만 확인했다"라고 적는다.
- 예시 기반 테스트가 어떤 경로와 응답을 덮는지 목록으로 쓴다. 덮지 않은 경로는 "확인하지 않음"이다.

## `openapi.yaml` 이 없을 때

- `plan.md` 에 "계약 변경" 표가 있으면 그 표가 계약이다. 표의 줄마다 구현(경로, 요청·응답 타입, 오류 처리)과 API 테스트가 표와 같은지 대조하고, 줄별 결과(일치 / 불일치와 위치)를 `reviews/final-contract.md` 에 쓴다. 구현이 표와 다르면 구현을 고친다. 표가 틀렸다면 `impl-plan` 2절로 가서 표를 고쳐 다시 승인받는다.
- 표도 없으면 대조를 건너뛰고 "계약 문서 없음"을 `reviews/final-contract.md` 에 적는다.

## 확정 뒤 변경에서 깨지는 변경 목록 만들기

`api-spec` 의 확정 뒤 변경 절차가 이 도구를 쓴다. 이전 확정본과 새 `openapi.yaml` 을 비교한다.

```bash
oasdiff breaking <폴더>/confirmed/openapi-<이전 확정일>.yaml <폴더>/openapi.yaml
```

- 출력이 비어 있으면 호환이 깨지는 변경이 없다.
- 출력의 항목을 변경 알림에 그대로 붙인다.
