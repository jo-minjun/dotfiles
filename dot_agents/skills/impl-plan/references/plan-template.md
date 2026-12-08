# plan.md 견본

````markdown
# <기능 이름>: 구현 계획

- 입력: `design.md`, `openapi.yaml`, `ddl.sql`, `decisions.md` (없는 것: <목록>)
- 구현 방식: 한 세션에서 TDD (병렬 서브에이전트: <쓸 때만 이유>)
- 배포·PR: 하나 (나눌 때 이유: <한 줄>)

## 테스트 위치

| 위치 | 잡는 것 | 놓치는 것 | 합의 |
|---|---|---|---|
| API 경계 (`openapi.yaml` 예시) | 응답 모양, 오류 코드 | 내부 계산 오류 | 사용자 동의 |
| 주문 상태 규칙 단위 테스트 | 상태 전이 | DB 쿼리 | 사용자 동의 |

## 작업

완료하면 `[ ]` 를 `[x]` 로 바꾼다.

### [ ] 주문 목록 응답 모양 (첫 작업: API 경계 테스트)

- 선행: 없음
- 바꿀 파일: `OrderController`, `OrderControllerTest`
- 인터페이스: `GET /orders` → `OrderPage`
- 테스트: `openapi.yaml` 의 `withNextPage`, `lastPage`, `invalidSize` 예시와 응답이 같다
- 독립 작업: 아니오

### [ ] 주문 조회 쿼리

- 선행: 주문 목록 응답 모양
- 바꿀 파일: `OrderRepository`, `V42__orders_index.sql`
- 인터페이스: `findPage(memberId, cursor, size)`
- 테스트: 주문 5개에서 size 2로 3번 부르면 모든 주문이 한 번씩 나온다
- 독립 작업: 아니오

## 계획이 스스로 정한 것

설계와 `decisions.md` 에 없는데 계획이 정한 것이다. 승인 때 사용자가 확인한다.

| 정한 것 | 이유 | 바꿀 때 영향 |
|---|---|---|
| 커서를 Base64 JSON으로 인코딩 | 불투명 문자열이라 클라이언트가 내용을 해석하지 않는다 | 클라이언트가 바뀌지 않는다 |

## 범위 밖

- <설계에 있지만 이번 계획에 넣지 않은 것과 이유>
````
