import os
import json
import sys
import requests

TEMPLATE_FILE = "template.yaml"
RESULTS_FILE = "results.json"
API_URL = "https://conformity.trendmicro.com/api/template-scanner/scan"
API_KEY = os.getenv("CONFORMITY_API_KEY")

if not API_KEY:
    print("❌ ERROR: CONFORMITY_API_KEY environment variable not set.")
    sys.exit(1)

if not os.path.isfile(TEMPLATE_FILE):
    print(f"❌ ERROR: Template file '{TEMPLATE_FILE}' not found.")
    sys.exit(1)

print(f"📄 Reading CloudFormation template: {TEMPLATE_FILE}...")
with open(TEMPLATE_FILE, "r") as f:
    template_content = f.read()

headers = {
    "Authorization": f"ApiKey {API_KEY}",
    "Content-Type": "application/json"
}

payload = {
    "type": "cloudformation",
    "contents": template_content
}

print("🚀 Sending template to Cloud One for scanning...")
try:
    response = requests.post(API_URL, headers=headers, data=json.dumps(payload))
    response.raise_for_status()
except requests.RequestException as e:
    print(f"❌ ERROR: API request failed: {e}")
    sys.exit(1)

scan_results = response.json()

with open(RESULTS_FILE, "w") as f:
    json.dump(scan_results, f, indent=2)

print(f"✅ Scan results saved to {RESULTS_FILE}")

high_risk_findings = [
    r for r in scan_results.get("rules", [])
    if r.get("riskLevel", "").lower() == "high"
]

if high_risk_findings:
    print("❌ High-risk issues found:")
    for finding in high_risk_findings:
        print(f" - {finding.get('ruleTitle')}: {finding.get('description')}")
    sys.exit(1)

print("🎉 No high-risk issues found.")
