def test_ui_page_is_served(client):
    response = client.get("/ui/")
    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/html")
    assert "Otaq rezervasiyası" in response.text


def test_ui_mount_does_not_hide_api_routes(client):
    # /ui qoşulsa da API yolları əvvəlki kimi işləməlidir.
    assert client.get("/health").json() == {"status": "ok"}
    assert client.get("/rooms").status_code == 200
