# erd.md, ddl.sql 견본

## erd.md

````markdown
# <기능 이름>: ERD

```mermaid
erDiagram
  orders ||--o{ order_items : has
  orders {
    bigint id PK "내부 ID"
    varchar order_no "주문 번호: 고객에게 보이는 식별 문자열"
    varchar status "주문 상태: PAID, SHIPPED, CANCELED"
    bigint member_id "회원 ID: 회원 서비스가 정본, 조회로만 쓴다"
  }
  order_items {
    bigint id PK "내부 ID"
    bigint order_id "주문 ID"
    int quantity "수량"
  }
```

## 컬럼별 필요성

| 컬럼 | 쓰는 곳 | 읽는 곳 | 없으면 생기는 일 | null 가능 · 언제 null | 판정 |
|---|---|---|---|---|---|
| `orders.order_no` | 주문 생성 | `GET /orders` 의 `items[].orderNo` | 화면의 주문 번호를 채울 수 없다 | 아니오 | 흐름 필수 |
| `orders.shipped_at` | 발송 처리 | `GET /orders` 의 `items[].shippedAt` | 발송 시각을 보일 수 없다 | 예 · 발송 전 | 흐름 필수 |
| `orders.member_name` | 주문 생성 | `GET /orders` 의 `items[].memberName` | 회원 서비스를 조회하면 된다 | 아니오 | 외부가 정본 (설계가 복사로 정했어도) |
| `orders.item_count` | 주문 생성 | (없음) | `order_items` 로 센다 | 아니오 | 계산 가능 |

요약: 컬럼 N개 중 흐름 필수 N, 화면용 복사 N, 계산 가능 N, 외부가 정본 N.

| 흐름 필수가 아닌 컬럼 | 안 A: 지움 / ID만 두고 조회 | 안 B: 남김 | 권장 | 근거 |
|---|---|---|---|---|
| `orders.member_name` | `member_id` 로 회원 서비스 조회 | 남김 | A | 회원 서비스가 정본. 설계에서 복사로 정함(`decisions.md:14`) |
| `orders.item_count` | 지우고 `order_items` 로 셈 | 남김 | A | 계산 가능. 설계 결정 없음 |

- 판정 기준, 권장 기준, 근거 칸에 쓸 것은 `SKILL.md` 4절의 "판정 기준"이다. 근거 칸의 위치는 흐름 안이면 `decisions.md:<줄>`, 단독 점검이면 사용자가 준 설계 문서의 위치다.

## 규칙 점검

지침 파일에서 찾은 DB 설계 규칙을 한 줄씩 대조한다. 규칙 내용은 지침 파일에서 읽어 이 표에 쓴다.

읽은 지침 파일: `<사용자 전역 지침 파일 경로>`, `<저장소 지침 파일 경로>`, `<그 파일이 가리키는 파일 경로>`
찾은 DB 규칙 수: N (0이면 질문이나 보고에 "DB 규칙 0개, 읽은 파일: ..."을 쓴다)

| 규칙 (출처 파일:줄) | DDL의 해당 부분 | 판정 |
|---|---|---|
| <지침 파일의 규칙 문장> (`AGENTS.md:12`) | `ddl.sql` 12~20줄 | 지킴 / 어김(고침) / 어김(대상 DDL, 고칠 안) / 애매함(질문 번호, 금지로 읽은 안) / 해당 없음 |

지침끼리 다른 점:

| 사용자 지침 (파일:줄) | 저장소 지침 (파일:줄) | 무엇이 다른가 | 이 DDL이 따른 쪽 | 질문 |
|---|---|---|---|---|
| (없으면 "없음") | | | | 어느 쪽을 따를지 |

## 구조 점검

- NULL 허용 컬럼: N개 중 M개 (비율 %)
- 한 행에 섞인 단계·수명 주기: <없음 | 단계 이름 목록과 각 단계에서만 채워지는 컬럼>
- 나누는 안: <단계별 행(상태 컬럼 + 단계별 행) 또는 단계별 테이블, 바뀌는 조회와 마이그레이션>, 질문 번호. 섞이지 않았으면 "해당 없음"

## 제약 대조

대조 기준과 정상 입력을 읽는 곳은 `SKILL.md` 4절 점검 묶음의 "제약 대조"다. 출처에는 정상 입력이 적힌 위치를 쓴다.

| 제약 (`ddl.sql` 줄) | 설계가 허용하는 입력 (출처) | 막히는 정상 입력 | 판정 |
|---|---|---|---|
| `coupons.discount_amount NOT NULL` (`ddl.sql:8`) | 할인 종류는 정액과 정률. 정률 쿠폰은 금액 없이 비율만 있다 (`openapi.yaml:88` 의 `discountType` enum, `discountAmount` 는 required 아님) | 정률 쿠폰 만들기 | 위험 |
| `orders.memo NOT NULL` (`ddl.sql:15`) | 메모는 고르지 않아도 된다 (`openapi.yaml:120` 의 `memo` 는 nullable) | 메모 없는 주문 | 위험 |
| `UNIQUE (member_id, coupon_id)` (`ddl.sql:20`) | 같은 쿠폰을 다시 받을 수 있다 (`decisions.md:18`) | 두 번째 받기 | 위험 |
| `CHECK (status IN ('PAID', 'SHIPPED', 'CANCELED'))` (`ddl.sql:12`) | 상태는 세 가지 (`openapi.yaml:95` 의 `status` enum) | 없음 | 통과 |

## 인덱스

| 조회 조건 | 쓰는 API | 인덱스 | EXPLAIN |
|---|---|---|---|
| `member_id = ? ORDER BY id DESC` | `GET /orders` | `idx_orders_member_id_id` | Index Scan 확인함 / 확인하지 않음 |

## 마이그레이션

- 방식: <저장소의 마이그레이션 도구>
- 다음 번호: <번호>. 다른 브랜치와 겹칠 가능성: <있음/없음>
- 적용된 마이그레이션은 고치지 않는다. 변경은 새 파일로 낸다.

## 새 테이블과 이유

| 테이블 | 기존 테이블로 못 하는 이유 |
|---|---|
| (없음) | |
````

## ddl.sql

- 마이그레이션 파일 하나가 될 모양으로 쓴다. 전문을 쓴다. 생략 표시(`...`)를 쓰지 않는다.
- 컬럼 코멘트는 용어집의 정의와 같게 쓴다. 저장소의 DB 규칙이 코멘트를 요구하는지 지침 파일에서 확인한다.
- DB 종류와 문법은 저장소의 기존 마이그레이션을 따른다.
