#!/usr/bin/env python3
"""Generate requests through Nginx and verify both log streams in Elasticsearch."""
import json
import sys
import time
import urllib.error
import urllib.request

OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def request(url, body=None):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
    with OPENER.open(req, timeout=10) as response:
        return json.load(response)


def main():
    for path in ["/api/orders"] * 4 + ["/api/fail"] * 2:
        try:
            request("http://127.0.0.1:8080" + path)
        except urllib.error.HTTPError as error:
            if path != "/api/fail" or error.code != 500:
                raise
    for _ in range(30):
        try:
            results = request("http://127.0.0.1:9200/logstash-*/_search", {
                "size": 0,
                "aggs": {
                    "nginx_5xx": {"filter": {"bool": {"filter": [
                        {"term": {"service_name.keyword": "nginx"}},
                        {"range": {"status": {"gte": 500, "lt": 600}}},
                    ]}}},
                    "backend_errors": {"filter": {"bool": {"filter": [
                        {"term": {"service_name.keyword": "backend"}},
                        {"term": {"level.keyword": "ERROR"}},
                    ]}}},
                },
            })["aggregations"]
            if all(results[key]["doc_count"] > 0 for key in ("nginx_5xx", "backend_errors")):
                print(json.dumps(results, ensure_ascii=False, indent=2))
                return
        except (OSError, KeyError):
            pass
        time.sleep(2)
    raise RuntimeError("Chưa thấy đủ log. Kiểm tra docker compose logs fluentd backend nginx.")


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError) as error:
        print(error, file=sys.stderr)
        sys.exit(1)
