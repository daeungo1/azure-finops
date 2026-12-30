"""스토리지 네트워크 설정 5가지로 Cost Management export를 시험합니다.

기본은 계획만 출력합니다. --run을 붙이면 리소스 그룹, 스토리지 5개, export 5개를 만듭니다.
상태: Azure에서 아직 실행하지 않은 스크립트입니다. 시험용 구독에서만 쓰세요.
권한: 구독 Owner. 사전에 az login 필요.

  python private_export_matrix.py --subscription <ID>            계획 출력
  python private_export_matrix.py --subscription <ID> --run      생성·실행·결과 저장
  python private_export_matrix.py --subscription <ID> --cleanup  이 스크립트가 만든 것만 삭제
"""
import argparse, hashlib, json, shutil, subprocess, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")
CASES = {  # 이름: (publicNetworkAccess, defaultAction, bypass, 예상)
    "a": ("Enabled", "Allow", "AzureServices", "성공"),
    "b": ("Enabled", "Deny", "AzureServices", "성공"),
    "c": ("Enabled", "Deny", "None", "실패"),
    "d": ("Disabled", "Deny", "AzureServices", "성공"),
    "e": ("Disabled", "Deny", "None", "실패"),
}
TAG = "azure-finops-export-matrix"
p = argparse.ArgumentParser()
p.add_argument("--subscription", required=True)
p.add_argument("--location", default="koreacentral")
p.add_argument("--resource-group", default="rg-finops-export-matrix")
p.add_argument("--timeout-minutes", type=int, default=30)
g = p.add_mutually_exclusive_group()
g.add_argument("--run", action="store_true")
g.add_argument("--cleanup", action="store_true")
a = p.parse_args()

SUB = f"/subscriptions/{a.subscription}"
RG = f"{SUB}/resourceGroups/{a.resource_group}"
SUFFIX = hashlib.sha256(RG.lower().encode()).hexdigest()[:10]
token = ""


def account(c): return f"{RG}/providers/Microsoft.Storage/storageAccounts/finopsx{c}{SUFFIX}"
def export(c): return f"{SUB}/providers/Microsoft.CostManagement/exports/finops-matrix-{c}-{SUFFIX}"


def arm(method, path, version, body=None):
    """(HTTP 상태, 본문)을 돌려줍니다. 429는 기다렸다가 다시 시도합니다."""
    sep = "&" if "?" in path else "?"
    data = json.dumps(body).encode() if body is not None else (b"" if method == "POST" else None)
    for attempt in range(6):
        req = urllib.request.Request(f"https://management.azure.com{path}{sep}api-version={version}", data,
                                     {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}, method=method)
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                raw = r.read()
                return r.status, json.loads(raw) if raw else {}
        except urllib.error.HTTPError as e:
            raw = e.read().decode(errors="replace")
            if e.code == 429 and attempt < 5:
                time.sleep(int(e.headers.get("Retry-After") or 20))
                continue
            try:
                return e.code, json.loads(raw)
            except ValueError:
                return e.code, {"error": {"message": raw[:300]}}


def must(result, what):
    if result[0] >= 300:
        raise RuntimeError(f"{what}: HTTP {result[0]} {json.dumps(result[1], ensure_ascii=False)[:400]}")
    return result[1]


def network(c):
    q = must(arm("GET", account(c), "2023-05-01"), "스토리지 조회")["properties"]
    return {"publicNetworkAccess": q.get("publicNetworkAccess"), "defaultAction": q["networkAcls"]["defaultAction"],
            "bypass": q["networkAcls"]["bypass"]}


def run_case(c):
    pna, default, bypass, expected = CASES[c]
    out = {"case": c.upper(), "expected": expected}
    try:
        must(arm("PUT", account(c), "2023-05-01", {
            "location": a.location, "kind": "StorageV2", "sku": {"name": "Standard_LRS"}, "tags": {"createdBy": TAG},
            "properties": {"publicNetworkAccess": pna, "allowBlobPublicAccess": False, "minimumTlsVersion": "TLS1_2",
                           "networkAcls": {"defaultAction": default, "bypass": bypass}}}), "스토리지 생성")
        for _ in range(30):
            if arm("GET", account(c), "2023-05-01")[1].get("properties", {}).get("provisioningState") == "Succeeded":
                break
            time.sleep(5)
        must(arm("PUT", f"{account(c)}/blobServices/default/containers/exports", "2023-05-01", {"properties": {}}), "컨테이너 생성")
        out["before"] = network(c)
        start = datetime.now(timezone.utc) + timedelta(days=1)
        status, body = arm("PUT", export(c), "2025-03-01", {
            "identity": {"type": "SystemAssigned"}, "location": a.location,
            "properties": {
                "format": "Csv", "partitionData": True, "dataOverwriteBehavior": "OverwritePreviousReport",
                "definition": {"type": "ActualCost", "timeframe": "MonthToDate", "dataSet": {"granularity": "Daily"}},
                "deliveryInfo": {"destination": {"type": "AzureBlob", "resourceId": account(c), "container": "exports", "rootFolderPath": "actual"}},
                "schedule": {"status": "Inactive", "recurrence": "Daily", "recurrencePeriod": {
                    "from": start.strftime("%Y-%m-%dT00:00:00Z"), "to": (start + timedelta(days=30)).strftime("%Y-%m-%dT00:00:00Z")}}}})
        out["create"] = status
        out["after"] = network(c)
        if status >= 300:
            return {**out, "result": "생성 실패", "error": body.get("error")}
        pid = body.get("identity", {}).get("principalId")
        roles = arm("GET", f"{account(c)}/blobServices/default/containers/exports/providers/Microsoft.Authorization/roleAssignments", "2022-04-01")[1]
        out["identityHasRole"] = any(r["properties"]["principalId"] == pid for r in roles.get("value", []))
        status, body = arm("POST", f"{export(c)}/run", "2025-03-01")
        out["run"] = status
        if status >= 300:
            return {**out, "result": "실행 요청 실패", "error": body.get("error")}
        deadline = time.time() + a.timeout_minutes * 60
        while time.time() < deadline:
            time.sleep(30)
            runs = arm("GET", f"{export(c)}/runHistory", "2025-03-01")[1].get("value", [])
            state = runs[0]["properties"].get("status") if runs else None
            if state in ("Completed", "DataNotAvailable", "Failed", "Timeout", "NewDataNotAvailable"):
                return {**out, "result": state, "error": runs[0]["properties"].get("error")}
        return {**out, "result": "시간 초과: 판정 불가"}
    except Exception as e:
        return {**out, "result": "시험 오류: 판정 불가", "error": str(e)}


print(f"대상 리소스 그룹: {a.resource_group} ({a.location})")
for name, v in CASES.items():
    print(f"  {name.upper()}: publicNetworkAccess={v[0]}, defaultAction={v[1]}, bypass={v[2]} -> 예상 {v[3]}")
if not (a.run or a.cleanup):
    sys.exit("계획만 출력했습니다. 실제로 만들려면 --run을 붙이세요.")

token = subprocess.run([shutil.which("az"), "account", "get-access-token", "--subscription", a.subscription, "--resource",
                        "https://management.azure.com", "--query", "accessToken", "-o", "tsv"],
                       capture_output=True, text=True, check=True).stdout.strip()
code, group = arm("GET", RG, "2021-04-01")
ours = code == 200 and (group.get("tags") or {}).get("createdBy") == TAG

if a.cleanup:
    if not ours:
        sys.exit("이 스크립트가 만든 리소스 그룹이 아니어서 삭제하지 않았습니다.")
    for name in CASES:
        print(export(name).rsplit("/", 1)[1], "삭제: HTTP", arm("DELETE", export(name), "2025-03-01")[0])
    print("리소스 그룹 삭제 요청: HTTP", arm("DELETE", RG, "2021-04-01")[0])
    sys.exit()

if code == 200 and not ours:
    sys.exit("같은 이름의 리소스 그룹이 이미 있습니다. --resource-group으로 다른 이름을 지정하세요.")
must(arm("PUT", RG, "2021-04-01", {"location": a.location, "tags": {"createdBy": TAG}}), "리소스 그룹 생성")
provider = f"{SUB}/providers/Microsoft.CostManagementExports"
must(arm("POST", f"{provider}/register", "2021-04-01"), "리소스 공급자 등록")
for _ in range(30):
    if arm("GET", provider, "2021-04-01")[1].get("registrationState") == "Registered":
        break
    time.sleep(10)
else:
    sys.exit("리소스 공급자 등록이 끝나지 않았습니다. 잠시 후 다시 실행하세요.")

with ThreadPoolExecutor(5) as pool:
    results = list(pool.map(run_case, CASES))
with open("private_export_results.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
for r in results:
    print(f"{r['case']}: 예상 {r['expected']} / 결과 {r['result']} / bypass {r.get('before', {}).get('bypass')} -> {r.get('after', {}).get('bypass')}")
print("상세: private_export_results.json (공유 전에 리소스 이름과 ID를 확인하세요)")
