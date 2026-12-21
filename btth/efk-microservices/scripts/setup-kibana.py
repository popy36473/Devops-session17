#!/usr/bin/env python3
"""Create the local Kibana data view, visualizations and dashboard."""
import json
import sys
import time
import urllib.error
import urllib.request

KIBANA = "http://127.0.0.1:5601"
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def request(path, payload=None):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        KIBANA + path,
        data=data,
        headers={"Content-Type": "application/json", "kbn-xsrf": "storex-setup"},
    )
    with OPENER.open(req, timeout=15) as response:
        return json.load(response)


def wait_for_kibana():
    for _ in range(90):
        try:
            status = request("/api/status")
            if status.get("status", {}).get("overall", {}).get("level") == "available":
                return
        except (OSError, ValueError):
            pass
        time.sleep(2)
    raise RuntimeError("Kibana chưa sẵn sàng sau 180 giây.")


def save_object(kind, identifier, attributes, references=None):
    return request(
        f"/api/saved_objects/{kind}/{identifier}?overwrite=true",
        {"attributes": attributes, "references": references or []},
    )


def make_spec(title, filters, aggregation, bucket_path, mark, encoding, transforms=None):
    spec = {
        "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
        "title": title,
        "width": "container",
        "height": 220,
        "data": {
            "url": {
                "index": "logstash-*",
                "body": {
                    "size": 0,
                    "query": {"bool": {"filter": [
                        {"range": {"@timestamp": {"gte": "now-15m"}}}, *filters
                    ]}},
                    "aggs": aggregation,
                },
            },
            "format": {"property": bucket_path},
        },
        "mark": mark,
        "encoding": encoding,
    }
    if transforms:
        spec["transform"] = transforms
    return spec


def visualization(title, spec):
    return {
        "title": title,
        "description": "Dữ liệu 15 phút gần nhất từ logstash-*.",
        "version": 1,
        "uiStateJSON": "{}",
        "visState": json.dumps({
            "title": title, "type": "vega", "aggs": [],
            "params": {"spec": json.dumps(spec, ensure_ascii=False)},
        }, ensure_ascii=False),
        "kibanaSavedObjectMeta": {
            "searchSourceJSON": json.dumps({"query": {"language": "kuery", "query": ""}, "filter": []})
        },
    }


def main():
    wait_for_kibana()
    try:
        request("/api/data_views/data_view/storex-logstash")
    except urllib.error.HTTPError as error:
        if error.code != 404:
            raise
        request("/api/data_views/data_view", {
            "data_view": {
                "id": "storex-logstash", "title": "logstash-*",
                "name": "StoreX logs", "timeFieldName": "@timestamp", "allowNoIndex": True,
            }
        })

    nginx_title = "Nginx 5xx rate (%)"
    nginx_spec = make_spec(
        nginx_title,
        [{"term": {"service_name.keyword": "nginx"}}],
        {"by_minute": {
            "date_histogram": {"field": "@timestamp", "fixed_interval": "1m", "min_doc_count": 1},
            "aggs": {"errors": {"filter": {"range": {"status": {"gte": 500, "lt": 600}}}}},
        }},
        "aggregations.by_minute.buckets",
        {"type": "line", "point": True},
        {
            "x": {"field": "key", "type": "temporal", "title": "Time"},
            "y": {"field": "rate", "type": "quantitative", "title": "5xx (%)",
                  "scale": {"domain": [0, 100]}},
            "tooltip": [{"field": "key", "type": "temporal"}, {"field": "rate", "type": "quantitative"}],
        },
        [{"calculate": "datum.doc_count > 0 ? 100 * datum.errors.doc_count / datum.doc_count : 0",
          "as": "rate"}],
    )
    error_title = "Backend ERROR alerts"
    error_spec = make_spec(
        error_title,
        [{"term": {"service_name.keyword": "backend"}}, {"term": {"level.keyword": "ERROR"}}],
        {"messages": {"terms": {"field": "message.keyword", "size": 10}}},
        "aggregations.messages.buckets",
        "bar",
        {
            "y": {"field": "key", "type": "nominal", "title": "Message", "sort": "-x"},
            "x": {"field": "doc_count", "type": "quantitative", "title": "Errors"},
            "tooltip": [{"field": "key", "type": "nominal"}, {"field": "doc_count", "type": "quantitative"}],
        },
    )
    panels = [
        ("storex-nginx-rate", nginx_title, nginx_spec),
        ("storex-backend-errors", error_title, error_spec),
    ]
    references, panel_json = [], []
    for index, (identifier, title, spec) in enumerate(panels):
        save_object("visualization", identifier, visualization(title, spec))
        ref = f"panel_{index}"
        references.append({"name": ref, "type": "visualization", "id": identifier})
        panel_json.append({
            "type": "visualization", "panelIndex": str(index + 1), "panelRefName": ref,
            "gridData": {"x": index * 24, "y": 0, "w": 24, "h": 16, "i": str(index + 1)},
            "embeddableConfig": {}, "version": "8.17.1",
        })
    save_object("dashboard", "storex-efk-dashboard", {
        "title": "StoreX EFK Dashboard",
        "description": "Tỷ lệ 5xx của Nginx và cảnh báo ERROR từ backend trong 15 phút.",
        "panelsJSON": json.dumps(panel_json),
        "optionsJSON": json.dumps({"useMargins": True, "hidePanelTitles": False}),
        "timeRestore": True, "timeFrom": "now-15m", "timeTo": "now",
        "refreshInterval": {"pause": False, "value": 10000},
        "version": 1,
        "kibanaSavedObjectMeta": {
            "searchSourceJSON": json.dumps({"query": {"language": "kuery", "query": ""}, "filter": []})
        },
    }, references)
    print(KIBANA + "/app/dashboards#/view/storex-efk-dashboard")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError) as error:
        if isinstance(error, urllib.error.HTTPError):
            print(error.read().decode("utf-8", errors="replace"), file=sys.stderr)
        print(f"Không thể tạo dashboard: {error}", file=sys.stderr)
        sys.exit(1)
