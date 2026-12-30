# EA export 샘플

> [!IMPORTANT]
> **TL;DR**
> - Microsoft FinOps toolkit이 공개한 **가상 회사의 EA 데이터**에서 발췌했습니다. 실제 고객 데이터가 아닙니다.
> - 열 구성을 익히는 용도입니다. 2024년 자료라 최신 스키마보다 열이 적습니다.
> - 행을 골라 뽑았으므로 합계를 내거나 파일끼리 비교하지 마세요.

| 파일 | 데이터 유형 | 행 | 열 | 먼저 볼 열 |
|---|---|---|---|---|
| [ea-cost-actual.csv](ea-cost-actual.csv) | 실제 비용 | 25 | 55 | `Date`, `MeterCategory`, `CostInBillingCurrency`, `PricingModel` |
| [ea-cost-amortized.csv](ea-cost-amortized.csv) | 상각 비용 | 25 | 55 | `EffectivePrice`, `ReservationName` |
| [ea-cost-focus-1.0.csv](ea-cost-focus-1.0.csv) | FOCUS 1.0 | 25 | 96 | `BilledCost`, `EffectiveCost`, `ServiceName` |
| [ea-price-sheet.csv](ea-price-sheet.csv) | 단가표 | 20 | 23 | `MeterName`, `UnitOfMeasure`, `UnitPrice` |
| [ea-reservation-details.csv](ea-reservation-details.csv) | 예약 사용 상세 | 20 | 11 | `ReservedHours`, `UsedHours`, `UsageDate` |
| [ea-reservation-recommendations.csv](ea-reservation-recommendations.csv) | 예약 추천 | 20 | 17 | `RecommendedQuantity`, `NetSavings`, `Term` |
| [ea-reservation-transactions.csv](ea-reservation-transactions.csv) | 예약 거래 | 1 | 23 | `EventType`, `Amount`, `Term` |

현재 문서 기준 EA 비용 스키마 `2024-08-01`은 57열, `2026-10-01`은 59열이며 FOCUS `1.2-preview`는 105열입니다. 실제 export의 열은 선택한 버전을 따릅니다.

## 원본과 수정 내용

- 원본: [microsoft/finops-toolkit dataset-examples](https://github.com/microsoft/finops-toolkit/tree/dev/src/open-data/dataset-examples), [MIT License](LICENSE-finops-toolkit.txt)
- 수정: 일부 행만 발췌, 이메일을 `owner@example.com`으로, 태그와 비용 할당 규칙 이름을 예시 값으로 변경, 긴 부가 정보 삭제
