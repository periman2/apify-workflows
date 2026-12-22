"""Generate Apify requests offline. Only --live sends a single paid request."""
import argparse
import json
import os
from pathlib import Path
import sys
import urllib.error
import urllib.request

ACTORS = {
    "screenshots": "website-screenshot-monitor",
    "jobs": "career-site-jobs-feed",
    "domains": "domain-authority-checker",
}
ROOT = Path(__file__).resolve().parent


def request_for(name, payload):
    actor = ACTORS[name]
    return urllib.request.Request(
        f"https://api.apify.com/v2/actors/mr_script~{actor}/run-sync-get-dataset-items"
        "?maxTotalChargeUsd=0.05&format=json",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("example", choices=ACTORS)
    parser.add_argument("--input", type=Path, help="Override the example with your JSON file")
    parser.add_argument("--live", action="store_true", help="Run once on Apify using your credits")
    args = parser.parse_args()
    file = args.input or ROOT / "examples" / (args.example + ".json")
    payload = json.loads(file.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        parser.error("Expected a JSON object")
    req = request_for(args.example, payload)
    if not args.live:
        print("Offline preview • no request sent", file=sys.stderr)
        print(req.full_url, file=sys.stderr)
        print(json.dumps(payload, indent=2))
        return
    token = os.environ.get("APIFY_TOKEN")
    if not token:
        parser.error("Set APIFY_TOKEN in your environment to use --live")
    req.add_header("Authorization", "Bearer " + token)
    try:
        with urllib.request.urlopen(req, timeout=315) as response:
            rows = json.load(response)
    except (OSError, ValueError) as error:
        status = getattr(error, "code", "unknown")
        sys.exit(f"Request failed ({status}). Check Apify Runs before retrying. The run may still be active.")
    if not isinstance(rows, list):
        sys.exit("Unexpected response. Check Apify Runs before retrying.")
    print(json.dumps(rows, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
