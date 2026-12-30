"""절감 플랜 추천 API의 시간별 비용(hourly)을 CSV로 저장합니다.

주의: 전체 청구 데이터가 아니라 '컴퓨트 절감 플랜 대상 온디맨드 사용량'의 시간별 비용입니다.
사용: python hourly_compute_cost.py --scope /subscriptions/<ID> --days 7 --out hourly.csv
권한: 대상 범위의 Cost Management Reader. 사전에 az login 필요.
"""
import argparse, csv, json, shutil, subprocess, sys, urllib.parse, urllib.request
from datetime import datetime, timedelta

sys.stdout.reconfigure(encoding="utf-8")
sys.stderr.reconfigure(encoding="utf-8")
p = argparse.ArgumentParser()
p.add_argument("--scope", required=True)
p.add_argument("--days", type=int, choices=[7, 30, 60], default=7)
p.add_argument("--out", default="hourly.csv")
a = p.parse_args()

token = subprocess.run([shutil.which("az"), "account", "get-access-token", "--resource", "https://management.azure.com",
                        "--query", "accessToken", "-o", "tsv"], capture_output=True, text=True, check=True).stdout.strip()
query = urllib.parse.urlencode({
    "api-version": "2024-08-01",
    "$filter": f"properties/lookBackPeriod eq 'Last{a.days}Days' and properties/term eq 'P3Y' and properties/scope eq 'Single'",
    "$expand": "properties/usage",
}, quote_via=urllib.parse.quote)
url = f"https://management.azure.com{a.scope}/providers/Microsoft.CostManagement/benefitRecommendations?{query}"
req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}"})
with urllib.request.urlopen(req, timeout=60) as r:
    items = json.load(r).get("value", [])

with open(a.out, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["benefit", "hourUtc", "onDemandCost", "currency"])
    n = 0
    for it in items:
        q = it["properties"]
        start = datetime.fromisoformat(q["firstConsumptionDate"].replace("Z", "+00:00"))
        for i, c in enumerate(q["usage"]["charges"]):
            w.writerow([q["armSkuName"], (start + timedelta(hours=i)).strftime("%Y-%m-%dT%H:00Z"), c, q["currencyCode"]])
            n += 1
print(f"{n} hourly rows -> {a.out}")
