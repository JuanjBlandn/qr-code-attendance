import uuid
import time
from dataclasses import dataclass

@dataclass
class QrPayload:
    """
    Modelo de datos que representa la información contenida en un código QR.
    Esta estructura se serializa a JSON, se cifra y luego se incluye en el QR.
    """
    materia_id: str
    grupo: str
    timestamp: int  # Momento de la generación (epoch time)
    token: str      # Token único para esta instancia de QR

    def to_json_string(self) -> str:
        """Serializa el objeto a una cadena JSON."""
        import json
        return json.dumps(self.__dict__)

    @staticmethod
    def from_json_string(json_str: str):
        """Deserializa una cadena JSON para crear un objeto QrPayload."""
        import json
        data = json.loads(json_str)
        return QrPayload(**data)
