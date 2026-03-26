from factories.qr_factory import QrCodeFactory


def test_create_qr_code_returns_base64_image_and_payload() -> None:
    image_b64, payload = QrCodeFactory.create_qr_code("IS024", "G1", "http://localhost:5000/")
    assert isinstance(image_b64, str)
    assert payload.materia_id == "IS024"
    assert payload.grupo == "G1"
    assert payload.token
