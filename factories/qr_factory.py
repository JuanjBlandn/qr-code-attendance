import time
import uuid
from typing import Tuple
from urllib.parse import urljoin

from models.qr_payload import QrPayload
from utils.encryption import encrypt_data
import pyqrcode
import io
import base64

class QrCodeFactory:
    """
    Implementa el patrón Factory Method.
    Abstrae el proceso de creación de objetos complejos, en este caso,
    la generación completa de un código QR, desde el payload hasta la imagen.-"""

    @staticmethod
    def create_qr_code(materia_id: str, grupo: str, base_url: str) -> Tuple[str, QrPayload]:
        
        payload = QrPayload(
            materia_id=materia_id,
            grupo=grupo,
            timestamp=int(time.time()),
            token=str(uuid.uuid4())
        )
        
        payload_json = payload.to_json_string()
        encrypted_payload = encrypt_data(payload_json)
        encoded_payload = base64.urlsafe_b64encode(encrypted_payload).decode('utf-8')
        
        normalized_base_url = base_url if base_url.endswith("/") else f"{base_url}/"
        qr_url = urljoin(normalized_base_url, f"api/asistencia/validar/{encoded_payload}")
        qr_code = pyqrcode.create(qr_url)
        
        buffer = io.BytesIO()
        qr_code.png(buffer, scale=6)
        
        qr_image_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
        
        return qr_image_base64, payload
