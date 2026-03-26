import base64
import logging

from flask import Blueprint, Response, g, jsonify, render_template, request, send_file

from factories.qr_factory import QrCodeFactory
from strategies.network_validation_strategy import NetworkValidationStrategy
from strategies.token_validation_strategy import TokenValidationStrategy
from repositories.attendance_repository import AttendanceRepository
from services.export_service import ExportService
from database import SessionLocal
from utils.encryption import decrypt_data
from models.qr_payload import QrPayload
from services.notification_service import notification_service
from config import config
from utils.text_utils import normalize_name

attendance_api = Blueprint('attendance_api', __name__)
logger = logging.getLogger(__name__)

@attendance_api.before_request
def before_request():
    g.db = SessionLocal()

@attendance_api.teardown_request
def teardown_request(exception=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()

# ... (Rutas de /materias y /qr/generate se mantienen igual) ...
@attendance_api.route('/materias', methods=['GET'])
def get_materias():
    repo = AttendanceRepository(g.db)
    materias_docente = repo.get_materias()
    return jsonify(materias_docente)

@attendance_api.route('/qr/generate', methods=['POST'])
def generate_qr():
    try:
        data = request.get_json()
        if not data or 'materia_id' not in data or not data['materia_id']:
            return jsonify({"error": "Falta el campo 'materia_id'"}), 400
        
        materia_full_id = data['materia_id']
        parts = materia_full_id.split(' - ')
        if len(parts) != 2:
            return jsonify({"error": "Formato de materia inválido. Use 'codigo - grupo'."}), 400
        materia_codigo, grupo = parts[0], parts[1]

        qr_image_b64, _payload = QrCodeFactory.create_qr_code(
            materia_codigo.strip(),
            grupo.strip(),
            base_url=config.PUBLIC_BASE_URL or request.url_root,
        )

        return jsonify({
            "message": "QR generado exitosamente",
            "qr_image": f"data:image/png;base64,{qr_image_b64}",
            "expires_in_seconds": config.QR_TOKEN_TTL_SECONDS,
            "session_id": _payload.token
        }), 201

    except Exception as e:
        logger.exception("Error interno al generar QR")
        return jsonify({"error": f"Error interno al generar el QR: {str(e)}"}), 500


@attendance_api.route('/asistencia/validar/<encoded_payload>', methods=['GET'])
def validate_attendance(encoded_payload):
    try:
        encrypted_payload = base64.urlsafe_b64decode(encoded_payload)
        decrypted_payload_json = decrypt_data(encrypted_payload)
        payload = QrPayload.from_json_string(decrypted_payload_json)
        
        token_validator = TokenValidationStrategy()
        token_validator.validate(payload)

        return render_template('estudiante/verificacion.html', payload=encoded_payload)

    except Exception as e:
        error_message = str(e)
        return render_template('estudiante/error.html', error_message=error_message), 400

@attendance_api.route('/asistencia/verificar', methods=['POST'])
def process_verification():
    """
    Paso 2 del Flujo: Recibe el nombre del estudiante y realiza la validación
    completa, AHORA CON NORMALIZACIÓN DE NOMBRES.
    """
    request_ip = request.remote_addr or "0.0.0.0"
    repo = AttendanceRepository(g.db)

    try:
        # 1. Obtiene los datos del formulario (nombre y payload oculto)
        student_name_input = request.form.get('student_name', '').strip()
        encoded_payload = request.form.get('payload')

        if not student_name_input or not encoded_payload:
            raise ValueError("Faltan datos en el formulario (nombre o payload).")

        # 2. Descifra el payload y obtiene datos de la sesión y materia
        encrypted_payload = base64.urlsafe_b64decode(encoded_payload)
        decrypted_payload_json = decrypt_data(encrypted_payload)
        payload = QrPayload.from_json_string(decrypted_payload_json)
        session_id = payload.token

        # 3. Obtener el ID de la materia desde la BD
        materia_data = repo.find_materia_by_code_and_group(payload.materia_id, payload.grupo)
        if not materia_data:
            raise ValueError("La materia o grupo del QR no es válido.")
        materia_id_db = materia_data["id"]

        # --- ¡NUEVA LÓGICA DE COMPARACIÓN! ---
        
        # 4. Normalizar el nombre ingresado por el usuario
        normalized_input = normalize_name(student_name_input)
        if not normalized_input:
            raise ValueError("El nombre ingresado no es válido.")

        # 5. Obtener la lista de clase COMPLETA de la BD
        class_list = repo.get_students_for_class(materia_id_db)

        # 6. Buscar al estudiante en la lista usando la normalización
        found_student = None
        for student in class_list:
            normalized_db_name = normalize_name(student["nombre_completo"])
            
            if normalized_db_name == normalized_input:
                found_student = student
                break
        
        # 7. Validar si se encontró al estudiante
        if not found_student:
            raise ValueError(f"El nombre '{student_name_input}' no coincide con ningún estudiante inscrito en esta materia.")

        student_id = found_student["id"]
        student_name_db = found_student["nombre_completo"] # Nombre oficial
        
        # --- FIN DE LA NUEVA LÓGICA ---

        # 8. Validar si este estudiante ya se registró en esta sesión
        if repo.has_student_registered_for_session(session_id, student_id):
            raise ValueError("Ya has registrado tu asistencia para esta sesión.")

        # 8b. ⚠️ VALIDACIÓN CRÍTICA DE SEGURIDAD: Una IP solo puede registrar UN estudiante por sesión QR
        # Esto previene fraude donde una persona registra múltiples estudiantes desde el mismo dispositivo
        if repo.has_ip_registered_for_session(session_id, request_ip):
            other_student = repo.get_student_registered_by_ip_for_session(session_id, request_ip)
            other_name = other_student["nombre_completo"] if other_student else "otro estudiante"
            raise ValueError(
                f"El dispositivo desde tu IP ({request_ip}) ya registró la asistencia de {other_name} "
                f"en esta sesión QR. Un dispositivo solo puede registrar UN estudiante por código QR. "
                f"Por favor, pide a otro dispositivo que escanee el código o espera a un nuevo QR."
            )

        # 9. Validar la red institucional
        network_validator = NetworkValidationStrategy()
        network_validator.validate(request_ip)

        # 10. ¡ÉXITO! Registrar asistencia en la BD
        repo.record_attendance(session_id, student_id, materia_id_db, request_ip)
        
        # 11. Notificar a la vista del docente en tiempo real
        notification_service.publish_attendance(student_name_db) # Notificamos con el nombre oficial
        
        return render_template(
            'estudiante/exito.html',
            materia_id=payload.materia_id,
            grupo=payload.grupo,
            student_id=student_name_db # Mostramos el nombre oficial
        )

    except Exception as e:
        error_message = str(e)
        logger.warning("Verificación fallida: %s", error_message)
        return render_template('estudiante/error.html', error_message=error_message), 400

@attendance_api.route('/asistencia/exportar/<session_id>', methods=['GET'])
def export_attendance(session_id):
    """
    Exporta los datos de asistencia de una sesión QR a un archivo Excel.
    
    Parámetros:
        session_id: ID único de la sesión QR (formato: UUID)
    
    Retorna:
        Archivo .xlsx descargable con:
        - Nombre de materia, código y grupo
        - Lista de estudiantes que registraron asistencia
        - Fecha y hora de cada registro
    """
    repo = AttendanceRepository(g.db)
    
    try:
        # Obtener datos de asistencia para esta sesión
        attendance_data = repo.get_session_attendance(session_id)
        
        if not attendance_data:
            return jsonify({"error": f"No se encontró asistencia para la sesión {session_id}"}), 404
        
        # Agregar fecha de sesión (usamos la fecha del primer registro)
        if attendance_data.get("students"):
            session_date = attendance_data["students"][0].get("fecha_hora", "")
        else:
            session_date = "Sin registros"
        
        attendance_data["session_date"] = session_date
        
        # Generar archivo Excel
        excel_file = ExportService.export_attendance_to_excel(attendance_data)
        filename = ExportService.get_filename_from_data(attendance_data)
        
        logger.info(
            "Asistencia exportada: %s (sesión %s, %d estudiantes)",
            filename,
            session_id,
            attendance_data.get("total_students", 0)
        )
        
        return send_file(
            excel_file,
            mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            as_attachment=True,
            download_name=filename
        )
    
    except Exception as e:
        logger.exception("Error al exportar asistencia: %s", str(e))
        return jsonify({"error": f"Error al exportar: {str(e)}"}), 500

@attendance_api.route('/stream')
def stream():
    return Response(notification_service.subscribe(), mimetype='text/event-stream')
