# 4. 시간별(Hourly) 비용 데이터

> [!IMPORTANT]
> **TL;DR (기준일 2026-12-30)**
> - **Hourly export는 되지 않습니다.** 비용 export의 날짜 단위는 일(Daily)입니다.
> - Export 실행 주기를 자주 돌려도 데이터가 시간별로 나뉘지는 않습니다.
> - 컴퓨트에 한해 절감 플랜 추천 API로 **시간별 온디맨드 비용**을 볼 수 있습니다.
> - 리소스별 시간 비용은 사용량 지표에 단가를 곱해 **추정**해야 합니다.

## 근거

| 확인한 곳 | 결과 | 구분 |
|---|---|---|
| Export 스키마 | `granularity`에 `Daily`, `Monthly`만 정의 | 문서 |
| Cost Query API에 `Hourly` 요청 | HTTP 400. `Invalid dataset granularity: 'Hourly'; valid values: 'Daily'` | 실측 |
| MCP `query_costs`에 `Hourly` 요청 | 거부. `Allowed: None, Daily, Monthly` | 실측 |
| 실제 Actual 비용 파일 7만여 행 | 날짜 열에 시각 정보 없음 | 실측 |
| FOCUS `ChargePeriodStart` | 시각 형식이지만 값은 하루 단위 | 문서 + 공개 샘플 |

Export API 자체에 `Hourly`를 넣는 시험은 리소스 공급자 미등록 오류가 먼저 나서 완료하지 못했습니다.

## 대안

### A. 컴퓨트 시간별 비용

절감 플랜 추천 API는 추천 근거로 시간별 비용을 돌려줍니다. 7일 조회에서 152시간의 값을 받았습니다(실측).

```powershell
python scripts/hourly_compute_cost.py --scope /subscriptions/<구독 ID> --days 7 --out hourly.csv
```

- 절감 플랜을 적용할 수 있는 **컴퓨트 온디맨드 사용량만** 나옵니다. 스토리지, 네트워크, DB 비용은 없습니다.
- 범위 전체의 합계이며 리소스별로 나뉘지 않습니다.
- 조회 기간은 7, 30, 60일입니다.

피크 시간대를 찾거나 약정 금액을 정할 때 맞습니다.

### B. 지표로 추정

Azure Monitor의 시간별 지표나 VM 실행 시간에 단가표의 단가를 곱합니다. 리소스별로 볼 수 있지만 청구 금액과 정확히 맞지는 않습니다. 일 합계를 export의 일 비용과 비교해 보정하세요.

## 시사점

시간별 데이터로 **무엇을 결정하려는지** 먼저 정하는 것이 좋습니다.

| 목적 | 권장 |
|---|---|
| 약정 금액 결정 | 대안 A |
| 야간·주말 중지 대상 찾기 | Azure Monitor 지표 |
| 비용 급증 감지 | Cost Management 이상 탐지(일 단위) |
| 부서별 정산 | Daily export로 충분 |

## 근거 링크

- [Exports REST API](https://learn.microsoft.com/rest/api/cost-management/exports/create-or-update)
- [Benefit Recommendations API](https://learn.microsoft.com/rest/api/cost-management/benefit-recommendations/list)
- [실측 기록](test-results.md#hourly)
