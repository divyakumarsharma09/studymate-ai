from backend.routes.image_routes import detect_mime


def test_detects_jpeg():
    assert detect_mime(b"\xff\xd8\xff\xe0 rest of file") == "image/jpeg"


def test_detects_png():
    assert detect_mime(b"\x89PNG\r\n\x1a\n rest of file") == "image/png"


def test_detects_webp():
    assert detect_mime(b"RIFF1234WEBPrest") == "image/webp"


def test_plain_text_is_not_an_image():
    assert detect_mime(b"hello") is None