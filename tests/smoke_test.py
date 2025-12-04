from app import create_app


def main():
    app = create_app()
    client = app.test_client()
    r = client.get("/")
    assert r.status_code == 200
    lr = client.post("/auth/login", data={"username": "admin", "password": "admin123"}, follow_redirects=True)
    assert lr.status_code == 200
    ar = client.get("/admin/")
    assert ar.status_code == 200
    print("Smoke test passed: index, login, admin dashboard")


if __name__ == "__main__":
    main()
