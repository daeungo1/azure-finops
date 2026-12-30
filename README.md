# Azure FinOps 사전 기술 검증 가이드

EA(Enterprise Agreement) 고객이 FinOps를 구성하기 전에 자주 묻는 질문을 공식 문서와 실제 호출로 확인한 자료입니다.

> [!IMPORTANT]
> **TL;DR (기준일 2026-12-30)**
> - **MCP**: 비용 조회용 MCP가 있습니다. Microsoft가 호스팅하는 ARM MCP Server에 비용 도구가 들어 있어 서버를 새로 만들지 않고 연결합니다. 현재 Public Preview입니다.
> - **Private storage export**: 공식 지원합니다. 2021~2023년에는 방화벽이 있는 스토리지를 쓸 수 없었고, 2023년 9월에 문서의 preview 표시가 빠졌습니다. **신뢰할 수 있는 Azure 서비스 허용**이 핵심 조건입니다.
> - **EA export 권한**: Billing 역할과 스토리지 권한이 **둘 다** 필요합니다. 예약·Marketplace 구매까지 보려면 Enrollment 범위에서 만듭니다.
> - **Hourly export**: 지원하지 않습니다. 비용 데이터의 최소 단위는 일(Daily)입니다.
> - **아직 확인하지 못한 것**: private storage export 실제 실행, export 결과 파일, Portal 화면, EA 범위 시험. [시험 결과](docs/test-results.md)에 구분해 두었습니다.

## 질문별 답변

| 질문 | 답 | 확인 방법 | 문서 |
|---|---|---|---|
| 기존 Agent에 붙일 Billing MCP가 있나? | 있음. ARM MCP Server의 비용 도구(Preview) | 실측 + 문서 | [01](docs/01-mcp.md) |
| Private 스토리지로 export가 되나? | 됨. 조건 있음 | 문서만. 실행은 미검증 | [02](docs/02-private-storage-export.md) |
| EA에서 export 권한과 방법은? | Billing 역할 + 스토리지 권한 | 문서만. EA 범위는 미검증 | [03](docs/03-export-ea-guide.md) |
| EA 관리자는 어떻게 추가하나? | 기존 EA 관리자만 추가 가능. 조회·export는 읽기 전용 역할로 충분 | 문서만. 시험 구독이 EA가 아님 | [06](docs/06-ea-roles.md) |
| Export 데이터 샘플은? | 유형별 CSV 7개 | 공식 공개 샘플에서 발췌 | [samples](samples/README.md) |
| Hourly export가 되나? | 안 됨. 대안 2가지 | 실측(조회 API·MCP) + 문서 | [04](docs/04-hourly.md) |
| FinOps에 쓸 기능과 SRE Agent 활용은? | 단계별 구성안과 보고서 초안 | 일부 실측 + 문서 | [05](docs/05-finops-tools-and-sre-agent.md) |

## 표기

- **실측**: 시험 구독에서 직접 호출해 결과를 확인했습니다. 시험 구독은 EA가 아니라 MCA 계약이므로 EA 항목은 문서로만 정리했습니다.
- **문서**: Microsoft 공식 문서에서 확인했고 직접 실행하지는 않았습니다.
- **미검증**: 아직 확인하지 못했습니다. 고객 환경에 적용하기 전에 시험이 필요합니다.

## 스크립트

| 파일 | 용도 | 상태 |
|---|---|---|
| [mcp_cost_check.py](scripts/mcp_cost_check.py) | MCP 비용 도구 연결 점검(읽기만) | 실행 확인 |
| [hourly_compute_cost.py](scripts/hourly_compute_cost.py) | 컴퓨트 시간별 비용을 CSV로 저장(읽기만) | 실행 확인 |
| [private_export_matrix.py](scripts/private_export_matrix.py) | 스토리지 네트워크 설정 5종으로 export 시험. **Azure 리소스를 만듦** | 미실행(계획 출력만 확인) |
