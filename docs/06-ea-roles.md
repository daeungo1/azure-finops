# 6. EA 역할과 관리자 추가

> [!IMPORTANT]
> **TL;DR (기준일 2026-12-30)**
> - Enterprise Administrator는 **기존 Enterprise Administrator만** 추가할 수 있습니다.
> - 비용 조회와 export만 필요한 사람에게는 **읽기 전용 Enterprise Administrator**가 맞습니다. 구매와 관리자 변경은 할 수 없습니다.
> - Department Administrator와 Account Owner는 관리자가 **DA/AO view charges**를 켜야 비용이 보입니다.
> - EA 역할은 **개인 계정에만** 줄 수 있습니다. 보안 그룹과 배포 그룹은 안 됩니다.
> - 시험 구독이 EA 계약이 아니어서 이 문서는 공식 문서만으로 정리했습니다. 화면은 각 공식 문서 링크에서 볼 수 있습니다.

![EA 계층과 역할](assets/ea-roles.svg)

## 누구에게 어떤 역할을 줄까

| 하려는 일 | 권장 역할 |
|---|---|
| EA 전체 관리, 관리자 추가 | Enterprise Administrator |
| 전사 비용 조회와 export | Enterprise Administrator(읽기 전용) |
| 한 부서의 비용 조회와 export | Department Administrator(읽기 전용) + DA view charges |
| 구독 생성과 관리 | Account Owner |
| 자동화로 예약·절감 플랜 구매 | EA purchaser. 서비스 주체에만 부여 |
| 자동화로 비용 조회 | EnrollmentReader. [서비스 주체에 API로 부여](03-export-ea-guide.md#자동화-계정) |

FinOps 담당자를 모두 전체 관리자로 만들 필요는 없습니다. 전체 관리자는 소수로 두고 담당자는 읽기 전용으로 시작하세요.

## 역할별로 할 수 있는 일

| 작업 | EA 관리자 | EA 관리자 (읽기) | DA | DA (읽기) | Account Owner |
|---|---|---|---|---|---|
| EA 관리자 추가·삭제 | O | X | X | X | X |
| DA 추가·삭제 | O | X | O | X | X |
| 계정 추가, Account Owner 변경 | O | X | O (자기 부서) | X | X |
| 구독 생성·관리 | O | X | X | X | O |
| 예약·절감 플랜 구매 | O | X (1) | X | X | X (1) |
| 선불금(Prepayment) 잔액 조회 | O | O | X | X | X |
| EA 단가표 조회 | O | O | X | X | X |
| 사용량·비용 조회 | O | O | 정책 필요 (2) | 정책 필요 (2) | 정책 필요 (3) |

1. 구독 Owner나 예약 구매자 같은 Azure 역할이 따로 있으면 구독 안에서 구매할 수 있습니다.
2. **DA view charges**를 켜야 합니다.
3. **AO view charges**를 켜야 합니다.

EA 역할만으로는 Azure 리소스를 관리할 수 없습니다. 스토리지 권한은 별도로 필요합니다.

## Enterprise Administrator 추가

### 내가 이미 Enterprise Administrator일 때

1. [Azure Portal](https://portal.azure.com/#blade/Microsoft_Azure_GTM/ModernBillingMenuBlade/AllBillingScopes)에 로그인합니다.
2. **Cost Management + Billing**으로 갑니다.
3. 왼쪽 메뉴 **Billing scopes**에서 Billing account(Enrollment)를 고릅니다.
4. 왼쪽 메뉴 **Access Control (IAM)**을 엽니다.
5. 위쪽 **+ Add** > **Enterprise administrator**를 선택합니다.
6. **Add role assignment** 양식을 채우고 **Add**를 누릅니다.

추가할 사람의 계정과 인증 방식(회사·학교 계정 또는 Microsoft 계정)을 미리 확인하세요. 기존 관리자의 수정과 삭제는 사용자 오른쪽 **…** 메뉴에서 합니다.

### 내가 Enterprise Administrator가 아닐 때

회사의 EA 관리자에게 추가를 요청합니다. 추가되면 활성화 메일이 옵니다. 아래 문구를 쓸 수 있습니다.

```text
Azure FinOps 구성을 위해 EA Enrollment 비용 조회와 export 권한이 필요합니다.
- 요청 역할: Enterprise Administrator (읽기 전용)
- 대상 Enrollment: <번호>
- 계정: <회사 이메일>
- 인증 방식: 회사·학교 계정
```

### 기존 관리자가 도와줄 수 없을 때

[Azure 지원 요청](https://portal.azure.com/#blade/Microsoft_Azure_Support/HelpAndSupportBlade/newsupportrequest)을 만들고 아래를 적습니다.

- Enrollment 번호
- 계정 정보와 인증 방식
- 기존 Enterprise Administrator의 승인

활성 관리자가 한 명도 없으면 파트너가 계약 연락처 변경(CICR)을 진행해야 합니다. 이렇게 만든 관리자는 처음에 읽기 전용이고, 권한을 올리려면 지원 요청이 또 필요합니다. 그래서 활성 관리자를 항상 1명 이상 유지하라고 공식 문서가 권합니다. 퇴사나 휴가에 대비해 2명 이상 두는 편이 안전합니다.

## Department Administrator 추가

1. **Cost Management + Billing** > **Billing scopes**에서 Enrollment를 고릅니다.
2. **Departments**에서 부서를 선택합니다.
3. **Access Control (IAM)** > **+ Add** > **Department administrator**를 선택합니다.
4. 계정 정보를 넣고, 조회만 필요하면 **Read-Only**를 **Yes**로 둡니다.
5. **Add**를 누릅니다.

## 비용 보기 정책 켜기

1. **Cost Management + Billing** > **Billing scopes**에서 Enrollment를 고릅니다.
2. 왼쪽 메뉴 **Policies**를 엽니다.
3. 필요한 정책을 **On**으로 바꿉니다.

| 정책 | 켜면 |
|---|---|
| DA view charges | Department Administrator가 자기 부서 비용을 봄 |
| AO view charges | Account Owner가 자기 계정 비용을 봄 |

Account Owner나 Department Administrator가 Azure Portal에서 **EA 단가**까지 보려면 정책과 함께 구독의 Azure 역할(문서 예시는 Owner)도 있어야 합니다.

## 추가가 안 될 때 확인할 것

| 증상 | 확인할 것 |
|---|---|
| 다른 테넌트의 계정을 Account Owner로 추가할 수 없음 | **Policies**의 Authorization level. `Work or School Account Cross Tenant` 또는 `Mixed Mode` 필요 |
| 그룹을 추가할 수 없음 | 지원하지 않음. 개인 계정으로 추가 |
| 추가했는데 권한이 바로 안 보임 | 반영에 30분 넘게 걸릴 수 있음 |
| Account Owner가 `Pending` 상태 | 본인이 로그인해 활성화해야 함. 확인에 최대 24시간 |
| 비용이 비어 있음 | view charges 정책과 선택한 Billing scope |

## 고객에게 확인할 것

- [ ] 활성 Enterprise Administrator가 누구이며 2명 이상인가
- [ ] FinOps 담당자에게 줄 역할이 전체 관리인가 읽기 전용인가
- [ ] DA/AO view charges가 켜져 있는가
- [ ] 직접 EA인가 간접 EA인가. 간접이면 파트너의 가격 공개 설정이 필요
- [ ] export를 저장할 스토리지에 역할을 할당할 수 있는 사람이 있는가

## 근거

- [EA Billing administration: Add another enterprise administrator](https://learn.microsoft.com/en-us/azure/cost-management-billing/manage/direct-ea-administration#add-another-enterprise-administrator)
- [EA Billing administration: Add a department administrator](https://learn.microsoft.com/en-us/azure/cost-management-billing/manage/direct-ea-administration#add-a-department-administrator)
- [Manage Azure Enterprise Agreement roles](https://learn.microsoft.com/en-us/azure/cost-management-billing/manage/understand-ea-roles)
- [서비스 주체에 EA 역할 부여](https://learn.microsoft.com/en-us/azure/cost-management-billing/manage/assign-roles-azure-service-principals)
