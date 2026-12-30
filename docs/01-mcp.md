# 1. 비용 조회용 MCP

> [!IMPORTANT]
> **TL;DR (기준일 2026-12-30)**
> - "Billing MCP"라는 별도 제품은 찾지 못했습니다. 비용 도구는 **Azure Resource Manager(ARM) MCP Server** 안에 있습니다.
> - 주소는 `https://mcp.management.azure.com`이고 Microsoft가 호스팅합니다. **Public Preview**입니다.
> - 로그인한 사용자의 Azure 권한으로 동작합니다. MCP를 붙인다고 볼 수 있는 비용이 늘지 않습니다.
> - 이 서버에는 배포·생성 같은 **쓰기 도구도** 있습니다. 읽기 역할만 주고 도구 승인을 켜세요.

![MCP 연결 구조](assets/mcp.svg)

## 결론

기존 Agent가 원격 HTTP 방식 MCP와 Microsoft Entra ID 로그인을 지원하면 서버 개발 없이 연결할 수 있습니다. VS Code와 GitHub Copilot CLI는 설정만 추가합니다. 자체 개발 Agent는 Entra 앱 등록이 한 번 필요합니다.

## 쓸 수 있는 비용 도구

실측 결과 기본 도구는 20개였고, `x-mcp-toolset: CostManagement` 헤더를 넣으면 29개로 늘었습니다.

| 도구 | 하는 일 | 헤더 |
|---|---|---|
| `query_costs` | 비용 조회와 그룹화 | 불필요 |
| `query_aks_costs` | AKS 비용 조회(구독 범위만) | 불필요 |
| `get_retail_prices` | 공개 소매 단가 | 불필요 |
| `start_pricesheet_download`, `get_pricesheet_status` | 계약 단가표 내려받기(Billing 범위) | 불필요 |
| `forecast_costs` | 비용 예측 | 필요 |
| `list_dimensions` | 필터·그룹 기준 목록 | 필요 |
| `list_budgets`, `get_budget` | 예산 조회 | 필요 |
| `create_budget` | 예산 생성. **쓰기** | 필요 |
| `list_alerts` | 비용 알림 조회 | 필요 |
| `get_benefit_recommendations` | 절감 플랜 추천. 예약(RI)은 제외 | 필요 |
| `list_benefit_utilization` | 예약·절감 플랜 사용률(Billing 범위) | 필요 |
| `list_reservation_transactions` | 예약 거래 내역(Billing 범위) | 필요 |

## 연결 방법

### VS Code

`.vscode/mcp.json`에 넣고 Azure 계정으로 로그인합니다.

```json
{
  "servers": {
    "azure-resource-manager-mcp": {
      "type": "http",
      "url": "https://mcp.management.azure.com",
      "headers": { "x-mcp-toolset": "CostManagement" }
    }
  }
}
```

### GitHub Copilot CLI

`~/.copilot/mcp-config.json`에 넣습니다. 최상위 이름이 `mcpServers`입니다.

```json
{
  "mcpServers": {
    "azure-resource-manager-mcp": {
      "type": "http",
      "url": "https://mcp.management.azure.com",
      "headers": { "x-mcp-toolset": "CostManagement" },
      "tools": ["*"]
    }
  }
}
```

### 자체 개발 Agent

1. Entra ID에 앱을 등록하고 Agent의 redirect URI를 넣습니다.
2. ARM MCP Server의 위임 권한 `MCP.Access`를 추가합니다. 리소스 앱 ID는 `22bfbae3-f4e7-485f-be43-8cee15065084`입니다.
3. 테넌트에 이 앱이 없으면 관리자가 `az ad sp create --id 22bfbae3-f4e7-485f-be43-8cee15065084`를 실행합니다.
4. Agent에 client ID를 넣고 로그인합니다. PKCE를 권장하며 동적 클라이언트 등록은 지원하지 않습니다.

일반 ARM 토큰(`https://management.azure.com`)으로 호출하면 401이 났습니다. 토큰 scope는 `api://22bfbae3-f4e7-485f-be43-8cee15065084/MCP.Access`여야 합니다.

### 연결 점검

```powershell
python scripts/mcp_cost_check.py --scope /subscriptions/<구독 ID>
```

## 권한

| 보려는 범위 | 권장 역할 |
|---|---|
| 구독·리소스 그룹 비용 | Cost Management Reader |
| 리소스 구성까지 | Cost Management Reader + Reader |
| EA Enrollment 전체 | Enterprise Administrator(읽기 전용) |

`Contributor`나 `Owner`로 로그인하면 Agent가 리소스를 만들거나 바꿀 수 있습니다.

## 질문 예시

- "이번 달 비용을 서비스별로 보여주고 지난달 같은 기간과 비교해줘."
- "이 구독의 월말 예상 비용과 예산을 비교해줘."
- "최근 30일 사용량 기준으로 절감 플랜을 추천해줘."
- "Korea Central의 Standard_D4s_v5 소매 단가를 알려줘."

## 제한

- 조회 단위는 None, Daily, Monthly입니다. `Hourly`는 거부됐습니다(실측).
- 한 번에 최대 92일, 결과는 최대 100행입니다. 태그별 그룹화는 지원하지 않습니다.
- 전체 원본이 필요하면 MCP가 아니라 [export](03-export-ea-guide.md)를 쓰세요. MCP는 대화형 조회에 맞습니다.
- Preview이므로 도구 이름과 동작이 바뀔 수 있습니다.

## 다른 선택지

| 선택지 | 맞는 경우 |
|---|---|
| [Azure MCP Server](https://learn.microsoft.com/azure/developer/azure-mcp-server/overview) | 로컬 실행. Advisor 추천과 단가 조회가 필요할 때 |
| [FinOps hubs](https://learn.microsoft.com/cloud-computing/finops/toolkit/hubs/finops-hubs-overview) | 여러 구독의 export 원본을 모아 직접 질의할 때 |

## 근거

- [ARM MCP Server 개요](https://learn.microsoft.com/azure/azure-resource-manager/management/azure-resource-manager-mcp-overview)
- [비용·단가 도구 설명(GitHub)](https://github.com/Azure/Azure-Resource-Manager-MCP/blob/main/docs/CostManagementAndPricingTools.md)
- [실측 기록](test-results.md#mcp)
