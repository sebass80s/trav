"""Single-request public JSON probe. Check provider terms before live use.
No polling, authentication, retries, or betting actions.
"""
import argparse
import json
from urllib.request import urlopen, Request
from urllib.parse import urlparse
from datetime import datetime, timezone

URL = "https://www.atg.se/services/racinginfo/v1/api/products/V75"

def summarize(data):
    if not isinstance(data, dict):
        raise ValueError("Expected JSON object")
    return {"keys": sorted(data), "types": {k: type(v).__name__ for k,v in data.items()},
            "list_lengths": {k: len(v) for k,v in data.items() if isinstance(v,list)}}

def fetch():
    with urlopen(Request(URL, headers={"Accept":"application/json","User-Agent":"Miljontrav-research/0.2"}), timeout=20) as response:
        if urlparse(response.geturl()).hostname != "www.atg.se":
            raise ValueError("Unexpected redirect")
        if "json" not in response.headers.get("Content-Type","").lower():
            raise ValueError("Expected JSON content type")
        raw = response.read(5000001)
        if len(raw)>5000000:
            raise ValueError("Response exceeds limit")
    return json.loads(raw)

if __name__ == "__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--live",action="store_true",help="Only after verifying provider terms")
    args=p.parse_args()
    if args.live:
        print(json.dumps({"retrieved":datetime.now(timezone.utc).isoformat(),"schema":summarize(fetch())},indent=2))
    else:
        assert summarize({"races":[{}]})["list_lengths"] == {"races":1}
        print("Offline schema smoke test passed")
