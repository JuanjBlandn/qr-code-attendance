from cryptography.fernet import Fernet
from config import config
import base64
import hashlib # <-- Importamos las librerías necesarias
import logging


logger = logging.getLogger(__name__)

# --- LÓGICA CORREGIDA PARA GENERAR LA CLAVE ---
# 1. Usamos un hash (SHA256) para obtener una clave de 32 bytes a partir de nuestro secreto.
#    Esto asegura que la longitud sea siempre la correcta.
hashed_key = hashlib.sha256(config.SECRET_KEY.encode()).digest()

# 2. Codificamos el resultado del hash en base64 url-safe, que es el formato
#    exacto que Fernet requiere.
fernet_key = base64.urlsafe_b64encode(hashed_key)

# 3. Ahora sí, creamos la suite de cifrado con una clave válida.
_cipher_suite = Fernet(fernet_key)
# --- FIN DE LA CORRECCIÓN ---


def encrypt_data(data: str) -> bytes:
    """
    Cifra una cadena de texto utilizando la clave secreta institucional.
    
    Args:
        data (str): El texto a cifrar.
        
    Returns:
        bytes: Los datos cifrados.
    """
    return _cipher_suite.encrypt(data.encode('utf-8'))

def decrypt_data(encrypted_data: bytes) -> str:
    """
    Descifra los datos utilizando la clave secreta institucional.
    
    Args:
        encrypted_data (bytes): Los datos cifrados.
        
    Returns:
        str: El texto original.
        
    Raises:
        Exception: Si el descifrado falla (token inválido, etc.).
    """
    try:
        decrypted_bytes = _cipher_suite.decrypt(encrypted_data)
        return decrypted_bytes.decode('utf-8')
    except Exception as e:
        logger.warning("Error al descifrar payload: %s", e)
        raise ValueError("No se pudo descifrar el payload. El token puede ser inválido o corrupto.")
    