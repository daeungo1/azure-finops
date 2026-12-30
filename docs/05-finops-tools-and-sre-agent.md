# 5. FinOps 기능과 SRE Agent 활용안

> [!IMPORTANT]
> **TL;DR (기준일 2026-12-30)**
> - 먼저 Cost Management와 Advisor로 시작하세요. 추가 구축이 없습니다.
> - 최적화 순서는 **미사용 정리 → 크기 조정 → 예약 → 절감 플랜**입니다. 먼저 약정하면 줄일 수 있는 자원까지 약정하게 됩니다.
> - 여러 구독의 원본을 모아 분석하려면 FinOps hubs를 검토합니다.
> - SRE Agent에 비용 MCP를 붙이면 리소스 그룹을 조사해 주간 보고서를 만드는 구성이 가능합니다. **아래는 설계안이며 실행해 보지 않았습니다.**

## 기능 지도

| 단계 | 기능 | 하는 일 | 추가 비용 |
|---|---|---|---|
| 보기 | Cost Analysis | 서비스·리소스·태그별 비용 | 없음 |
| 보기 | [Exports](03-export-ea-guide.md) | 원본 데이터를 스토리지로 전송 | 스토리지 |
| 나누기 | 태그 상속, 비용 할당 | 공통 비용을 부서로 배분 | 없음 |
| 지키기 | 예산, 이상 탐지, 예약 사용률 알림 | 초과와 급증 통지 | 없음 |
| 줄이기 | Azure Advisor | 미사용·과대 자원, 예약 추천 | 없음 |
| 줄이기 | Cost Optimization 통합 문서(Preview) | Advisor보다 넓은 낭비 점검 | 없음 |
| 줄이기 | Azure Copilot Optimization Agent(Preview) | VM·VMSS 최적화 대화 | 확인 필요 |
| 넓히기 | FinOps hubs, Power BI 보고서 | 여러 구독 통합 분석 | 월 약 $120부터 |
| 자동화 | SRE Agent + ARM MCP | 조사와 보고서 작성 | SRE Agent 요금 |

## Advisor에서 볼 수 있는 것

시험 구독에서 API로 받은 비용 추천 유형입니다(실측).

- VM, Cosmos DB, Redis 예약 구매
- 절감 플랜 구매
- 연결되지 않은 디스크
- 비어 있는 App Service 플랜

크기 조정 추천의 절감액은 소매가 기준이며 이미 가진 예약·절감 플랜을 반영하지 않습니다. 예약이 있는 VM은 실제 절감액이 더 작을 수 있습니다.

## 예약과 절감 플랜

| 항목 | 예약(RI) | 절감 플랜 |
|---|---|---|
| 약정 대상 | 특정 지역·제품 | 시간당 금액 |
| 유연성 | 낮음 | 높음 |
| 할인 폭 | 대체로 더 큼 | 대체로 더 작음 |
| 맞는 경우 | 오래 고정된 워크로드 | 크기·지역이 바뀌는 컴퓨트 |

## SRE Agent 주간 FinOps 보고서

![SRE Agent 보고서 구성](assets/sre-agent.svg)

### 역할 분담

- **ARM MCP**: 비용 조회, 예측, 리소스 구성 조회
- **SRE Agent**: 비용이 는 리소스의 지표와 변경 이력을 조사
- **Export**: MCP의 92일·100행 제한을 넘는 분석에 사용. Agent가 읽으려면 별도 조회 경로가 필요하므로 2단계로 둠

### 연결

1. `sre.azure.com`에서 Agent를 엽니다.
2. **Connectors**에서 MCP server를 추가합니다.
3. 아래 값을 넣습니다.

   | 항목 | 값 |
   |---|---|
   | URL | `https://mcp.management.azure.com/` |
   | 인증 | Managed Identity |
   | Token scope | `https://mcp.management.azure.com/.default` |
   | 헤더 | `x-mcp-toolset: CostManagement` |

4. 비용 **조회** 도구만 켭니다. `create_budget`과 배포·생성 도구는 끕니다.
5. Agent의 관리 ID에 대상 범위의 `Cost Management Reader`와 `Reader`를 줍니다.
6. 채팅으로 한 번 실행해 결과를 확인한 뒤 scheduled task로 등록합니다.

EA Enrollment 전체를 보려면 관리 ID에 [EnrollmentReader](03-export-ea-guide.md#자동화-계정)를 줍니다. 처음에는 리소스 그룹 하나로 시작하는 것을 권합니다.

### 예약 작업 프롬프트

```text
대상 리소스 그룹: <리소스 그룹 리소스 ID>

지난 7일과 그 전 7일의 비용을 비교해 주간 FinOps 보고서를 작성한다.

1. 서비스별, 리소스별 비용을 조회하고 증가액이 큰 5개를 고른다.
2. 각 리소스의 구성, 사용률 지표, 같은 기간의 변경 이력을 조사한다.
3. 증가 원인을 확인된 사실과 추정으로 나눠 적는다.
4. 미사용 자원, 크기 조정, 약정 순으로 절감 후보를 제시한다.

규칙
- 조회만 한다. 리소스를 만들거나 바꾸거나 삭제하지 않는다.
- 조회하지 못한 값은 "확인 못 함"으로 적고 추정값으로 채우지 않는다.
- 비용 데이터는 8~24시간 늦으므로 조회 기준 시각을 적는다.
- 절감액에는 단가 기준(소매가 또는 계약가)을 적는다.
```

### 보고서 형식

```text
[주간 FinOps 보고서] <리소스 그룹> / <기간> / 기준 시각 <UTC>

요약: 총비용, 전주 대비 증감, 월말 예상
증가 상위 5개: 리소스 | 증감액 | 확인된 원인 | 근거
절감 후보: 대상 | 조치 | 월 예상 절감액 | 단가 기준 | 위험
담당자 결정 필요: 항목과 기한
확인 못 한 항목
```

### 시연 전에 정할 것

- 대상 리소스 그룹과 담당자
- 보고서를 받을 채널(Teams 또는 메일)
- 성공 기준. 예: 상위 5개 중 원인을 설명한 비율, Portal 금액과의 일치 여부

## 근거

- [Advisor 비용 추천](https://learn.microsoft.com/azure/advisor/advisor-reference-cost-recommendations)
- [Cost Optimization 통합 문서](https://learn.microsoft.com/azure/advisor/advisor-workbook-cost-optimization)
- [예약과 절감 플랜 선택](https://learn.microsoft.com/azure/cost-management-billing/savings-plan/decide-between-savings-plan-reservation)
- [FinOps hubs](https://learn.microsoft.com/cloud-computing/finops/toolkit/hubs/finops-hubs-overview)
- [SRE Agent MCP connectors](https://learn.microsoft.com/azure/sre-agent/mcp-connectors)
- [SRE Agent scheduled tasks](https://learn.microsoft.com/azure/sre-agent/scheduled-tasks)
