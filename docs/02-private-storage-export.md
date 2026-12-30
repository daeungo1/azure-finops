# 2. Private 스토리지로 export

> [!IMPORTANT]
> **TL;DR (기준일 2026-12-30)**
> - 방화벽이 켜진 스토리지로 비용 export를 보내는 것은 **공식 지원 기능**입니다.
> - 예전에 안 됐던 기억도 맞습니다. 2021년 11월부터 2023년 7월까지 문서에 "방화벽이 없어야 한다"고 적혀 있었습니다.
> - 핵심 조건은 **신뢰할 수 있는 Azure 서비스 허용**(`bypass=AzureServices`)과 **관리 ID 권한**입니다.
> - `Public network access = Disabled`에서도 이 예외는 유지된다고 문서에 나옵니다. **직접 실행해 보지는 못했습니다.**
> - 예외가 있습니다. **Network Security Perimeter 강제 모드**에서는 신뢰 서비스 예외가 적용되지 않습니다.

![Private storage export 구조](assets/private-export.svg)

## 결론

Export 서비스는 공용 인터넷 IP로 들어오는 일반 접속이 아닙니다. 관리 ID로 인증하는 "신뢰할 수 있는 Azure 서비스"로 스토리지에 씁니다. 그래서 공용 접근을 막아도 신뢰 서비스 예외가 켜져 있으면 쓸 수 있습니다.

## 무엇이 바뀌었나

공식 문서의 변경 이력에서 확인했습니다.

| 시점 | 문서 내용 | 변경 |
|---|---|---|
| 2021-11-03 | "스토리지에 방화벽이 구성되어 있으면 안 된다"는 조건 추가 | [448adbb](https://github.com/MicrosoftDocs/azure-docs/commit/448adbbd5d) |
| 2023-07-14 | 위 조건 삭제. 방화벽 지원을 Preview로 소개 | [778231d](https://github.com/MicrosoftDocs/azure-docs/commit/778231d5ce) |
| 2023-08-03 | Cost Management Labs에서 따로 켜는 절차 삭제 | [5e69861](https://github.com/MicrosoftDocs/azure-docs/commit/5e69861a2e) |
| 2023-09-12 | Preview 표시 삭제 | [3ebf331](https://github.com/MicrosoftDocs/azure-docs/commit/3ebf33136c) |

문서 변경일이므로 실제 기능 배포일과는 다를 수 있습니다.

## 예전 설정 그대로인데 되는 이유(추정)

Portal에서 기존 스토리지를 골라 export를 만들면 Portal이 신뢰 서비스 허용을 자동으로 켭니다. 사용자는 설정을 바꾼 기억이 없는데 조건이 맞춰졌을 수 있습니다. 해당 스토리지의 `bypass` 값과 Activity Log를 보면 확인할 수 있습니다.

```powershell
az storage account show -n <스토리지> -g <리소스 그룹> --query "{publicAccess:publicNetworkAccess, default:networkRuleSet.defaultAction, bypass:networkRuleSet.bypass}"
```

## 조건

| 항목 | 필요한 설정 |
|---|---|
| 네트워크 예외 | **Allow trusted Azure services** 켜기 |
| 테넌트 | Export와 스토리지가 같은 Entra 테넌트. 테넌트가 다르면 방화벽 스토리지 불가 |
| 만드는 사람 | 스토리지의 Owner, 또는 `Microsoft.Authorization/roleAssignments/write`와 `permissions/read`가 있는 사용자 지정 역할 |
| 관리 ID | 시스템 할당 ID에 컨테이너 범위 `Storage Blob Data Contributor`. Portal이 자동 부여 |
| 복사 범위 | **Permitted scope for copy operations = From any storage account** |
| 리소스 공급자 | 스토리지 구독에 `Microsoft.CostManagementExports` 등록 |
| REST API | `2023-08-01` 이상, `identity` 포함 |

Owner 수준 권한은 export를 만들거나 수정할 때만 필요합니다. 만든 뒤 매일 실행될 때는 관리 ID가 씁니다.

## 설정별 예상 결과

| 경우 | Public access | 기본 동작 | bypass | 예상 | 상태 |
|---|---|---|---|---|---|
| A | Enabled | Allow | AzureServices | 성공 | 미검증 |
| B | Enabled | Deny | AzureServices | 성공 | 미검증 |
| C | Enabled | Deny | None | 실패 | 미검증 |
| D | **Disabled** | Deny | AzureServices | 성공 | 미검증 |
| E | **Disabled** | Deny | None | 실패 | 미검증 |

A, B, D는 문서에 근거한 예상이고 C, E는 문서에서 추론한 예상입니다. [시험 스크립트](../scripts/private_export_matrix.py)로 다섯 경우를 한 번에 확인할 수 있습니다.

## 만드는 순서

1. 스토리지 구독에 리소스 공급자를 등록합니다.
   ```powershell
   az provider register --namespace Microsoft.CostManagementExports --subscription <스토리지 구독 ID>
   ```
2. 스토리지 **Networking**에서 신뢰할 수 있는 Azure 서비스 허용을 켭니다.
3. 스토리지 **Configuration**에서 Permitted scope for copy operations를 확인합니다.
4. [EA 가이드](03-export-ea-guide.md#만드는-방법)대로 export를 만들고 **Run now**를 실행합니다.
5. **Run history**에서 성공 여부를 봅니다.
6. 컨테이너 **Access Control (IAM)**에서 export 관리 ID의 역할을 확인합니다.

## 자주 막히는 지점

- **네트워크 설정을 나중에 바꿨다면** export를 열어 다시 저장합니다. 그래야 관리 ID와 역할이 구성됩니다.
- **쓰기는 되는데 파일이 안 열린다면** 사람이나 분석 도구의 읽기 경로 문제입니다. 신뢰 서비스 예외는 읽는 쪽에 적용되지 않으므로 Private Endpoint나 허용된 네트워크가 필요합니다.
- **Public network access가 `SecuredByPerimeter`라면** 스토리지가 Network Security Perimeter(NSP)로 보호됩니다. NSP 강제(Enforced) 모드에서는 신뢰 서비스 예외가 적용되지 않으므로 export가 막힐 것으로 예상합니다. 전환(Transition) 모드는 기존 예외를 따릅니다. 강제 모드라면 NSP 접근 규칙이 필요하며, 비용 export에 맞는 규칙은 확인하지 못했습니다.
- **Azure Policy**가 `bypass=None`을 강제하면 막힐 것으로 예상합니다.
- 개체 복제의 대상 컨테이너는 쓸 수 없습니다.

## 근거

- [Export 자습서](https://learn.microsoft.com/azure/cost-management-billing/costs/tutorial-improved-exports)
- [스토리지 네트워크 보안의 제한과 신뢰 서비스](https://learn.microsoft.com/azure/storage/common/storage-network-security-limitations)
- [스토리지의 Network Security Perimeter](https://learn.microsoft.com/azure/storage/common/storage-network-security-perimeter#access-modes)
- [신뢰할 수 있는 Azure 서비스 목록](https://learn.microsoft.com/azure/storage/common/storage-network-security-trusted-azure-services)
