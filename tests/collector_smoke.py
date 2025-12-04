from app import create_app


def main():
    app = create_app()
    client = app.test_client()
    r = client.get("/api/collect?keyword=泸州")
    assert r.status_code == 200
    data = r.get_json()
    assert isinstance(data, list)
    assert len(data) >= 1
    d0 = data[0]
    for k in ["标题", "概要", "封面", "原始URL", "来源"]:
        assert k in d0
    print("Collector test passed: fetched", len(data), "items")


if __name__ == "__main__":
    main()

