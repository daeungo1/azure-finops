# 3. EA 비용 데이터 export 가이드

> [!IMPORTANT]
> **TL;DR (기준일 2026-12-30)**
> - 권한은 두 가지입니다. **비용을 볼 Billing 역할**과 **파일을 쓸 스토리지 권한**. EA 관리자여도 스토리지 권한은 따로 받아야 합니다.
> - 전사 데이터는 **Enrollment 범위**에서 만듭니다. Department·Account 범위에는 예약과 Marketplace 구매가 빠집니다.
> - 처음에는 **FOCUS** 하나로 시작하고, 청구서 대조가 필요하면 Actual, 예약 비용 배분이 필요하면 Amortized를 더합니다.
> - 이 문서는 공식 문서 기준입니다. EA 계정으로 직접 시험하지 못했습니다.

## 필요한 권한

### Billing 역할

| 역할 | Export 생성 | 볼 수 있는 범위 | 추가 조건 |
|---|---|---|---|
| Enterprise Administrator | 가능 | Enrollment 전체 | 없음 |
| Enterprise Administrator(읽기 전용) | 가능 | Enrollment 전체 | 없음 |
| Department Administrator | 가능 | 해당 Department | **DA view charges** 켜기 |
| Department Administrator(읽기 전용) | 가능 | 해당 Department | **DA view charges** 켜기 |
| Account Owner | 가능 | 해당 Account | **AO view charges** 켜기 |

EA 역할은 개인 사용자에게만 줄 수 있고 그룹에는 줄 수 없습니다.

### 구독 범위에서 만들 때

| Azure 역할 | Export 생성 | 조회 |
|---|---|---|
| Owner, Contributor, Cost Management Contributor | 가능 | 가능 |
| Reader, Cost Management Reader | 불가 | 가능 |

EA에서 구독 사용자가 비용을 보려면 **AO view charges**가 켜져 있어야 합니다.

### 스토리지 권한

| 스토리지 | 만드는 사람에게 필요한 권한 |
|---|---|
| 방화벽 없음 | 스토리지에 쓸 수 있는 권한(Contributor 등) |
| 방화벽·private | Owner 또는 역할 할당 권한. [조건 보기](02-private-storage-export.md#조건) |

### 자동화 계정

서비스 주체와 관리 ID에는 Portal이 아니라 [API로 EA 역할을 부여](https://learn.microsoft.com/azure/cost-management-billing/manage/assign-roles-azure-service-principals)합니다.

| EA 역할 | 역할 정의 ID |
|---|---|
| EnrollmentReader | `24f8edb6-1668-4659-b5e2-40bb5f3a7d7e` |
| DepartmentReader | `db609904-a47f-4794-9be8-9bd86fbffd8a` |

## EA 관리자 추가

기존 Enterprise Administrator만 할 수 있습니다.

1. Azure Portal에서 **Cost Management + Billing**을 엽니다.
2. **Billing scopes**에서 Enrollment를 고릅니다.
3. **Access Control (IAM)** > **+ Add** > **Enterprise administrator**를 선택합니다.
4. 사용자 이메일과 인증 유형을 넣습니다. 조회와 export만 필요하면 읽기 전용으로 추가합니다.

Department Administrator는 **Departments** > 부서 선택 > **Access Control (IAM)** > **+ Add**에서 추가합니다. DA·AO view charges는 Enrollment의 **Policies**에서 켭니다. 간접 EA는 파트너가 가격 공개를 켜야 합니다.

[공식 절차: Add another enterprise administrator](https://learn.microsoft.com/azure/cost-management-billing/manage/direct-ea-administration#add-another-enterprise-administrator)

## 만드는 방법

### Portal

1. **Cost Management** > **Exports**로 갑니다.
2. 위쪽 **Scope**가 Enrollment인지 확인합니다. 가장 자주 틀리는 부분입니다.
3. **+ Create**를 누르고 템플릿이나 **Create your own export**를 고릅니다.
4. **Datasets**에서 데이터 유형, 버전, 주기를 정합니다.
5. **Destination**에서 스토리지, 컨테이너, 폴더를 정합니다. CSV 또는 Parquet, 압축 방식도 여기서 고릅니다.
6. 검토 후 만들고 **Run now**로 첫 파일을 확인합니다.
7. 과거 데이터는 **Export selected dates**로 월 단위로 받습니다. Portal은 최근 13개월까지입니다.

### REST API

`PUT https://management.azure.com/{범위}/providers/Microsoft.CostManagement/exports/{이름}?api-version=2025-03-01`

EA 범위는 `providers/Microsoft.Billing/billingAccounts/{Enrollment 번호}`입니다.

```json
{
  "identity": { "type": "SystemAssigned" },
  "location": "koreacentral",
  "properties": {
    "format": "Csv",
    "compressionMode": "gzip",
    "partitionData": true,
    "dataOverwriteBehavior": "OverwritePreviousReport",
    "definition": {
      "type": "FocusCost",
      "timeframe": "MonthToDate",
      "dataSet": { "granularity": "Daily", "configuration": { "dataVersion": "1.2-preview" } }
    },
    "deliveryInfo": {
      "destination": {
        "type": "AzureBlob",
        "resourceId": "/subscriptions/<구독 ID>/resourceGroups/<리소스 그룹>/providers/Microsoft.Storage/storageAccounts/<스토리지>",
        "container": "cost-exports",
        "rootFolderPath": "focus"
      }
    },
    "schedule": {
      "status": "Active",
      "recurrence": "Daily",
      "recurrencePeriod": { "from": "2027-01-02T00:00:00Z", "to": "2028-01-01T00:00:00Z" }
    }
  }
}
```

## 데이터 유형

| 유형 | `type` 값 | 내용 | 쓰는 곳 | 샘플 |
|---|---|---|---|---|
| Actual | `ActualCost` | 청구된 그대로의 비용. 예약 구매는 구매일에 한 번에 표시 | 청구서 대조 | [CSV](../samples/ea-cost-actual.csv) |
| Amortized | `AmortizedCost` | 예약·절감 플랜 구매액을 사용 기간에 나눠 배분 | 부서별 비용 배분 | [CSV](../samples/ea-cost-amortized.csv) |
| FOCUS | `FocusCost` | 업계 표준 형식. 청구 금액과 상각 금액이 한 파일에 있음 | 멀티클라우드 통합 | [CSV](../samples/ea-cost-focus-1.0.csv) |
| Usage | `Usage` | 사용량 비용만. 구매 제외 | 기존 export와 관리 그룹용 | - |
| Price sheet | `PriceSheet` | 계약 단가 | 단가 확인 | [CSV](../samples/ea-price-sheet.csv) |
| Reservation details | `ReservationDetails` | 예약별 일간 사용 시간 | 예약 사용률 | [CSV](../samples/ea-reservation-details.csv) |
| Reservation recommendations | `ReservationRecommendations` | 예약 구매 추천 | 구매 검토 | [CSV](../samples/ea-reservation-recommendations.csv) |
| Reservation transactions | `ReservationTransactions` | 예약 구매·환불 내역 | 거래 확인 | [CSV](../samples/ea-reservation-transactions.csv) |

단가와 예약 데이터는 EA의 Billing account 범위에서 만듭니다.

### Actual과 Amortized의 차이

샘플에서 약정이 적용된 VM 행을 보면 차이가 드러납니다.

| 파일 | PricingModel | EffectivePrice | 비용 |
|---|---|---|---|
| Actual | SavingsPlan | 0 | 0 |
| Amortized | Reservation | 0.061644 | 1.171236 |

Actual에서는 이미 구매액을 냈으므로 사용 행이 0입니다. Amortized에서는 구매액을 나눈 금액이 사용 행에 붙습니다. 두 행은 서로 다른 리소스의 예시입니다. **두 파일의 합계를 더하면 중복됩니다.**

## 결과 파일을 읽을 때

- Daily export는 매일 **그달 1일부터 누적**한 데이터를 다시 만듭니다. 날짜별 파일을 모두 더하면 중복되므로 최신 실행분만 읽습니다.
- 큰 데이터는 여러 파일로 나뉩니다. 같은 폴더의 `manifest.json`에 파일 목록이 있습니다.
- 매월 초 5일은 전월 확정분을 위해 한 번 더 실행됩니다.
- EA 사용 데이터는 보통 8~24시간 늦게 반영됩니다. 첫 export는 최대 24시간 걸릴 수 있습니다.
- 시간 기준은 UTC입니다.

## 관리 그룹 범위의 제한

관리 그룹 export는 EA에서만 되고 Usage 유형과 CSV만 지원합니다. FOCUS와 Amortized는 되지 않으므로 전사 데이터에는 Enrollment 범위가 맞습니다.

## 근거

- [Export 만들기](https://learn.microsoft.com/azure/cost-management-billing/costs/tutorial-improved-exports)
- [비용 데이터 접근 권한](https://learn.microsoft.com/azure/cost-management-billing/costs/assign-access-acm-data)
- [범위 이해](https://learn.microsoft.com/azure/cost-management-billing/costs/understand-work-scopes)
- [Exports REST API](https://learn.microsoft.com/rest/api/cost-management/exports/create-or-update)
- [데이터 유형별 스키마](https://learn.microsoft.com/azure/cost-management-billing/dataset-schema/schema-index)
