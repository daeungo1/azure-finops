# 시험 결과

> [!IMPORTANT]
> **TL;DR (2026-12-30 실행)**
> - 조회 API와 MCP는 실제로 호출해 확인했습니다.
> - 시험 구독이 읽기 전용 상태가 되어 **리소스를 만드는 시험은 하지 못했습니다.**
> - 시험 구독은 MCA 계약입니다. EA 전용 동작은 문서로만 확인했습니다.

## MCP

| 시험 | 결과 |
|---|---|
| 서버 연결(`initialize`) | 성공. 프로토콜 `2025-06-18` |
| 도구 목록 | 기본 20개, CostManagement 헤더 추가 시 29개 |
| `query_costs`, `forecast_costs`, `list_dimensions` | 성공 |
| `list_budgets`, `list_alerts`, `get_benefit_recommendations` | 성공 |
| `get_retail_prices` | 성공 |
| 응답 시간 | 0.8~5.6초 |
| ARM용 토큰으로 호출 | 401. MCP 전용 scope 필요 |
| Billing 범위 도구 | 미검증. Billing account 권한 없음 |

## Hourly

| 시험 | 결과 |
|---|---|
| Cost Query API, Daily | 성공 |
| Cost Query API, Hourly | 400. `valid values: 'Daily'` |
| MCP `query_costs`, Hourly | 거부. `Allowed: None, Daily, Monthly` |
| Export 생성, Hourly | 판정 불가. Daily 요청도 같은 리소스 공급자 미등록 오류 |
| 절감 플랜 추천 API의 시간별 비용 | 성공. 7일 조회에서 152개 값 |

## 비용 데이터

| 시험 | 결과 |
|---|---|
| Actual 비용 보고서 생성 API | 성공. 약 7만 6천 행, 67열(MCA). 날짜 열은 일 단위 |
| Amortized 비용 보고서 생성 API | 성공. 하루치 약 2천 7백 행, 67열(MCA). 약정 구매가 없어 모두 OnDemand |
| 예약 추천 API | 성공. VM 추천 1건 |
| Export 목록 API | 성공. 기존 export 0건 |
| Advisor 비용 추천 API | 성공 |

## 하지 못한 시험

| 시험 | 이유 | 필요한 것 |
|---|---|---|
| Private storage export 5가지 경우 | 구독이 읽기 전용 | 구독 재활성화 |
| 유형별 실제 export 파일 | 위와 같음 | 위와 같음 |
| Portal 화면 캡처 | 로그인 필요 | 사용자 로그인 |
| EA 역할과 Enrollment 범위 | EA 계약 없음. 시험 범위에서 제외하고 [문서로 정리](06-ea-roles.md) | 고객 EA 관리자의 확인 |
| SRE Agent 보고서 실행 | 구독이 읽기 전용 | SRE Agent와 대상 리소스 그룹 |
