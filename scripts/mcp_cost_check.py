"""ARM MCP Server의 비용 도구 연결을 확인합니다. 읽기 도구만 호출합니다.

사용: python mcp_cost_check.py --scope /subscriptions/<ID>
권한: 대상 범위의 Cost Management Reader. 사전에 az login 필요.
"""
import argparse, json, shutil, subprocess, sys, urllib.error, urllib.request

URL = "https://mcp.management.azure.com"
# https://mcp.management.azure.com/.well-known/oauth-protected-resource/ 에서 공개되는 scope
SCOPE = "api://22bfbae3-f4e7-485f-be43-8cee15065084/MCP.Access"

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")
p = argparse.ArgumentParser()
p.add_argument("--scope", required=True)
a = p.parse_args()
token = subprocess.run([shutil.which("az"), "account", "get-access-token", "--scope", SCOPE, "--query", "accessToken", "-o", "tsv"],
                       capture_output=True, text=True, check=True).stdout.strip()


def rpc(method, params, toolset=True):
    h = {"Authorization": f"Bearer {token}", "Content-Type": "application/json",
         "Accept": "application/json, text/event-stream", "MCP-Protocol-Version": "2025-06-18"}
    if toolset:
        h["x-mcp-toolset"] = "CostManagement"
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    with urllib.request.urlopen(urllib.request.Request(URL, body, h), timeout=60) as r:
        text = r.read().decode()
    line = next((x[5:] for x in text.splitlines() if x.startswith("data:")), text)
    return json.loads(line)["result"]


base = {t["name"] for t in rpc("tools/list", {}, toolset=False)["tools"]}
full = {t["name"] for t in rpc("tools/list", {})["tools"]}
print(f"기본 도구 {len(base)}개, CostManagement 헤더 추가 시 {len(full)}개")
print("추가된 도구:", ", ".join(sorted(full - base)))

for name, args in [("query_costs", {"scope": a.scope, "groupBy": "ServiceName"}),
                   ("query_costs", {"scope": a.scope, "granularity": "Hourly"}),
                   ("forecast_costs", {"scope": a.scope}),
                   ("list_budgets", {"scope": a.scope}),
                   ("get_retail_prices", {"serviceName": "Virtual Machines", "armSkuName": "Standard_D4s_v5", "armRegionName": "koreacentral"})]:
    try:
        r = rpc("tools/call", {"name": name, "arguments": args})
        note = r["content"][0]["text"][:110].replace("\n", " ") if r.get("isError") else "OK"
    except urllib.error.HTTPError as e:
        note = f"HTTP {e.code}"
    print(f"{name} {args.get('granularity', '')}: {note}")
