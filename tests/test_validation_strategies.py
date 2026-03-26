import time

import pytest

from models.qr_payload import QrPayload
from strategies.network_validation_strategy import NetworkValidationStrategy
from strategies.token_validation_strategy import TokenValidationStrategy


def test_token_validation_valid(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("config.config.QR_TOKEN_TTL_SECONDS", 70)
    payload = QrPayload("IS024", "G1", int(time.time()) - 10, "abc")
    assert TokenValidationStrategy().validate(payload) is True


def test_token_validation_expired(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("config.config.QR_TOKEN_TTL_SECONDS", 5)
    payload = QrPayload("IS024", "G1", int(time.time()) - 20, "abc")
    with pytest.raises(ValueError, match="Token expirado"):
        TokenValidationStrategy().validate(payload)


def test_network_validation_allows_local(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("config.config.VALID_IP_RANGES", ["127.0.0.1", "192.168.1.0/24"])
    assert NetworkValidationStrategy().validate("127.0.0.1") is True


def test_network_validation_denies_outside_range(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("config.config.VALID_IP_RANGES", ["192.168.1.0/24"])
    with pytest.raises(ValueError, match="Acceso denegado"):
        NetworkValidationStrategy().validate("8.8.8.8")
