from gevent.queue import Queue
import json
import logging


logger = logging.getLogger(__name__)

class NotificationService:
    """
    Implementa el Sujeto (Subject) del patrón Observer de forma autónoma,
    sin dependencias externas como Redis.
    """
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(NotificationService, cls).__new__(cls)
            cls._listeners = []
        return cls._instance

    def subscribe(self):
        """
        Suscribe a un nuevo observador (cliente) y le entrega mensajes.
        """
        q = Queue()
        self._listeners.append(q)
        logger.info("Nuevo observador suscrito. Total: %s", len(self._listeners))
        try:
            while True:
                message = q.get()
                yield f"data: {json.dumps(message['data'])}\nevent: {message['type']}\n\n"
        finally:
            self._listeners.remove(q)
            logger.info("Observador desuscrito. Total: %s", len(self._listeners))

    def publish_attendance(self, student_name: str):
        """
        Publica un evento a todos los observadores suscritos.
        """
        message = {
            "type": "new_attendance",
            "data": {"studentName": student_name}
        }
        logger.info("Publicando a %s observadores", len(self._listeners))
        for q in self._listeners:
            q.put(message)

notification_service = NotificationService()