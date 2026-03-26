from abc import ABC, abstractmethod
from typing import Any

class ValidationStrategy(ABC):
    """
    Interfaz abstracta para el patrón Strategy.
    Define el método que todas las estrategias de validación concretas deben implementar.
    Esto permite intercambiar algoritmos de validación dinámicamente.
    """
    
    @abstractmethod
    def validate(self, data: Any, context: dict = None) -> bool:
        """
        Ejecuta la lógica de validación.
        
        Args:
            data: La información a validar (ej. payload, dirección IP).
            context: Un diccionario con información de contexto adicional.
        
        Returns:
            bool: True si la validación es exitosa, False en caso contrario.
            
        Raises:
            ValueError: Si la validación falla, para proporcionar un motivo.
        """
        pass
