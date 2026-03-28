from sqlalchemy.orm import Session
from sqlalchemy import text

class AttendanceRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_students_for_class(self, materia_id: int) -> list:
        """
        Obtiene la lista de TODOS los estudiantes inscritos en una materia específica.
        """
        query = text("""
            SELECT e.id, e.nombre_completo AS nombre_completo
            FROM estudiantes e
            JOIN inscripciones i ON e.id = i.estudiante_id
            WHERE i.materia_id = :mid
        """)
        results = self.db.execute(query, {"mid": materia_id}).fetchall()
        return [{"id": row[0], "nombre_completo": row[1]} for row in results]

    def has_student_registered_for_session(self, session_id: str, student_id: int) -> bool:
        """
        Verifica si un estudiante ya tiene una asistencia registrada para una sesión.
        """
        query = text("SELECT 1 FROM asistencias WHERE session_id = :sid AND estudiante_id = :eid")
        result = self.db.execute(query, {"sid": session_id, "eid": student_id}).fetchone()
        return result is not None

    def has_ip_registered_for_session(self, session_id: str, ip_address: str) -> bool:
        """
        Verifica si una IP ya ha registrado ALGÚN estudiante en una sesión.
        Esto previene que una persona registre múltiples estudiantes desde el mismo dispositivo.
        """
        query = text("SELECT 1 FROM asistencias WHERE session_id = :sid AND ip_address = :ip")
        result = self.db.execute(query, {"sid": session_id, "ip": ip_address}).fetchone()
        return result is not None

    def get_student_registered_by_ip_for_session(self, session_id: str, ip_address: str) -> dict | None:
        """
        Obtiene qué estudiante ya registró una IP en una sesión.
        Útil para mostrar mensaje de error con contexto.
        """
        query = text("""
            SELECT e.nombre_completo
            FROM asistencias a
            JOIN estudiantes e ON a.estudiante_id = e.id
            WHERE a.session_id = :sid AND a.ip_address = :ip
            LIMIT 1
        """)
        result = self.db.execute(query, {"sid": session_id, "ip": ip_address}).fetchone()
        if result:
            return {"nombre_completo": result[0]}
        return None

    def record_attendance(self, session_id: str, student_id: int, materia_id: int, ip_address: str):
        """
        Registra una asistencia exitosa en la base de datos.
        Cada estudiante queda registrado con la hora en que presiona el botón (no la hora del QR).
        La conversión a hora de Colombia (UTC-5) se realiza al mostrar en el Excel.
        """
        query = text("""
            INSERT INTO asistencias (session_id, estudiante_id, materia_id, timestamp, ip_address)
            VALUES (:sid, :eid, :mid, datetime('now'), :ip)
        """)
        self.db.execute(query, {"sid": session_id, "eid": student_id, "mid": materia_id, "ip": ip_address})
        self.db.commit()

    def get_materias(self) -> list:
        """
        Obtiene la lista de todas las materias desde la base de datos.
        """
        query = text("SELECT id, codigo_materia, nombre_materia, grupo FROM materias ORDER BY nombre_materia")
        results = self.db.execute(query).fetchall()
        return [
            {
                "id": row[0],
                "nombre": f"{row[2]} - {row[3]}",
                "valor_select": f"{row[1]} - {row[3]}"
            } for row in results
        ]
        
    def find_materia_by_code_and_group(self, codigo_materia: str, grupo: str) -> dict | None:
        """
        Busca una materia por su código y grupo en la base de datos.
        """
        query = text("""
            SELECT id, nombre_materia, codigo_materia, grupo
            FROM materias
            WHERE codigo_materia = :code AND grupo = :group
        """)
        result = self.db.execute(query, {"code": codigo_materia, "group": grupo}).fetchone()
        if result:
            return {
                "id": result[0],
                "nombre_materia": result[1],
                "codigo_materia": result[2],
                "grupo": result[3]
            }
        return None

    def get_session_attendance(self, session_id: str) -> dict | None:
        """
        Obtiene todos los datos de asistencia para una sesión QR específica.
        Incluye: materia, estudiantes registrados, fechas y horas.
        """
        # Obtener información de la materia de esta sesión
        query = text("""
            SELECT DISTINCT m.nombre_materia, m.codigo_materia, m.grupo
            FROM asistencias a
            JOIN materias m ON a.materia_id = m.id
            WHERE a.session_id = :sid
            LIMIT 1
        """)
        materia_result = self.db.execute(query, {"sid": session_id}).fetchone()
        
        if not materia_result:
            return None  # Session does not exist
        
        materia_nombre, codigo_materia, grupo = materia_result
        
        # Obtener lista de estudiantes y sus horarios de registro
        students_query = text("""
            SELECT e.nombre_completo, a.timestamp
            FROM asistencias a
            JOIN estudiantes e ON a.estudiante_id = e.id
            WHERE a.session_id = :sid
            ORDER BY a.timestamp ASC
        """)
        students_results = self.db.execute(students_query, {"sid": session_id}).fetchall()
        
        students = [
            {
                "nombre": row[0],
                "fecha_hora": str(row[1]) if row[1] else None
            }
            for row in students_results
        ]
        
        return {
            "session_id": session_id,
            "materia_nombre": materia_nombre,
            "materia_codigo": codigo_materia,
            "grupo": grupo,
            "students": students,
            "total_students": len(students)
        }