from .validation_strategy import ValidationStrategy
from config import config
import ipaddress
import logging


logger = logging.getLogger(__name__)

class NetworkValidationStrategy(ValidationStrategy):
    """
    Estrategia concreta para validar si la IP del solicitante
    pertenece a la red institucional.
    """
    def validate(self, request_ip: str, context: dict = None) -> bool:
        """
        Valida que la IP esté dentro de los rangos definidos en la configuración.
        """
        logger.debug("Validando IP: %s", request_ip)
        client_ip = ipaddress.ip_address(request_ip)
        
        for cidr in config.VALID_IP_RANGES:
            if client_ip in ipaddress.ip_network(cidr):
                logger.debug("IP %s está en el rango permitido %s", client_ip, cidr)
                return True
        
        raise ValueError(f"Acceso denegado. La IP {request_ip} no pertenece a la red institucional.")
