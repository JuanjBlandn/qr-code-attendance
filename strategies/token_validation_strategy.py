from .validation_strategy import ValidationStrategy
from models.qr_payload import QrPayload
from config import config
import time
import logging


logger = logging.getLogger(__name__)

class TokenValidationStrategy(ValidationStrategy):
    """
    Estrategia para validar la VIGENCIA del QR (sesión).
    Ya no se encarga de invalidar el token, solo de verificar su tiempo de vida.
    """
    def validate(self, payload: QrPayload, context: dict = None) -> bool:
        """
        Verifica que el timestamp del payload no haya expirado.
        """
        logger.debug("Validando vigencia de la sesión (token): %s", payload.token)
        
        current_time = int(time.time())
        age = current_time - payload.timestamp
        
        if age > config.QR_TOKEN_TTL_SECONDS:
            raise ValueError(f"Token expirado. El código QR ya no es válido (expiró hace {age - config.QR_TOKEN_TTL_SECONDS} seg).")
            
        logger.debug("La sesión del QR todavía es válida")
        return True