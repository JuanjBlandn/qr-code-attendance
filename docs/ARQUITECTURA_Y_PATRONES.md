# Arquitectura y Patrones del Sistema de Asistencia QR

## 1. Patrones de Diseño Utilizados

### 1.1 **Patrón Strategy**
Define una familia de algoritmos intercambiables de validación.

**Ubicación:** [`strategies/`](../strategies/)
- [`validation_strategy.py`](../strategies/validation_strategy.py) - Interfaz abstracta
- [`network_validation_strategy.py`](../strategies/network_validation_strategy.py) - Valida si la IP pertenece a la red institucional
- [`token_validation_strategy.py`](../strategies/token_validation_strategy.py) - Valida si el QR no ha expirado

**Uso en código:**
```python
# En attendance_controller.py línea ~160
network_validator = NetworkValidationStrategy()
network_validator.validate(request_ip)
```

### 1.2 **Patrón Factory Method**
Abstrae la creación compleja de códigos QR con encriptación y payload.

**Ubicación:** [`factories/qr_factory.py`](../factories/qr_factory.py)
- Encapsula el proceso: crear payload → cifrar → codificar → generar imagen QR → retornar base64

**Uso en código:**
```python
# En attendance_controller.py línea ~50
qr_image_b64, _payload = QrCodeFactory.create_qr_code(...)
```

### 1.3 **Patrón Repository**
Centraliza el acceso a datos, separando la lógica de persistencia del controlador.

**Ubicación:** [`repositories/attendance_repository.py`](../repositories/attendance_repository.py)
- Métodos: `get_materias()`, `get_students_for_class()`, `record_attendance()`, `get_session_attendance()`
- Todas las consultas SQL se concentran aquí

**Uso en código:**
```python
# En attendance_controller.py línea ~25
repo = AttendanceRepository(g.db)
class_list = repo.get_students_for_class(materia_id_db)
```

### 1.4 **Patrón Singleton**
La configuración se instancia una sola vez en toda la aplicación.

**Ubicación:** [`config.py`](../config.py) línea 9-14
```python
class AppConfig:
    _instance = None
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(AppConfig, cls).__new__(cls)
            cls._initialize()
        return cls._instance
```

---

## 2. Arquitectura: Capas Hexagonales (Ports & Adapters)

El proyecto sigue una arquitectura de **capas independientes** similar a hexagonal:

```
┌─────────────────────────────────────────────┐
│     CONTROLADORES (Adapters)                │
│   attendance_controller.py                  │
│   ↓ Orquesta el flujo                       │
├─────────────────────────────────────────────┤
│     SERVICIOS (Use Cases / Business Logic)  │
│   services/export_service.py                │
│   services/notification_service.py          │
│   ↓ Lógica de negocio                       │
├─────────────────────────────────────────────┤
│     ESTRATEGIAS (Pol. de Validación)        │
│   strategies/network_validation_*.py        │
│   strategies/token_validation_*.py          │
│   ↓ Validaciones intercambiables            │
├─────────────────────────────────────────────┤
│     FACTORIES (Creación de Objetos)         │
│   factories/qr_factory.py                   │
│   ↓ Encapsulación de creación compleja      │
├─────────────────────────────────────────────┤
│     REPOSITORIOS (Puertos de Persistencia)  │
│   repositories/attendance_repository.py     │
│   ↓ Acceso a datos                          │
├─────────────────────────────────────────────┤
│     BASE DE DATOS (SQLite)                  │
│   asistencia_dev.db                         │
└─────────────────────────────────────────────┘
```

**Ventaja:** Cada capa es independiente. Cambiar la BD o agregar nuevas validaciones NO afecta otras capas.

---

## 3. Validación de Red Institucional

**Propósito:** Asegurar que solo dispositivos dentro de la red institucional registren asistencia.

### Flujo:
```
Solicitud HTTP
    ↓
Controlador obtiene IP del cliente: request.remote_addr
    ↓
NetworkValidationStrategy.validate(request_ip)
    ↓
Compara IP contra rangos CIDR permitidos (config.VALID_IP_RANGES)
    ↓
✓ Si está en rango → Continúa flujo
✗ Si NO está en rango → Lanza ValueError
```

### Archivos Involucrados:

| Archivo | Función |
|---------|---------|
| [`main.py`](../main.py) | Maneja request/response, prepara contexto de BD |
| [`controllers/attendance_controller.py`](../controllers/attendance_controller.py) línea 160 | Invoca validación de red antes de registrar |
| [`strategies/network_validation_strategy.py`](../strategies/network_validation_strategy.py) | Lógica de validación contra CIDRs |
| [`config.py`](../config.py) línea 28-45 | Define `VALID_IP_RANGES` (12 rangos CIDR) |
| [`database.py`](../database.py) | Gestiona sesión SQLAlchemy con BD |

### Código Clave:
```python
# network_validation_strategy.py
client_ip = ipaddress.ip_address(request_ip)
for cidr in config.VALID_IP_RANGES:
    if client_ip in ipaddress.ip_network(cidr):
        return True
raise ValueError(f"IP {request_ip} no permitida")
```

---

## 4. Registro Único (Prevención de Fraude)

**Propósito:** Un dispositivo (IP) solo puede registrar UN estudiante por sesión QR. RaíCes de fraude:
- Evitar que una persona registre múltiples estudiantes desde el mismo teléfono
- Evitar que un dispositivo "apadrine" a otro estudiante

### Flujo de Verificación:
```
1. Usuario escanea QR → Obtiene session_id (UUID único)
2. Ingresa nombre del estudiante
    ↓
3. repo.has_student_registered_for_session(session_id, student_id) 
   ¿Ya se registró ESTE estudiante en ESTA sesión?
   → Sí: "Ya registraste asistencia"
    ↓
4. repo.has_ip_registered_for_session(session_id, request_ip)
   ¿Ya registró ALGÚN estudiante desde ESTA IP en ESTA sesión?
   → Sí: "Tu dispositivo ya registró otro estudiante, espera a nuevo QR"
    ↓
5. Validar red institucional
    ↓
6. ✓ ÉXITO: repo.record_attendance(...)
```

### Archivos Involucrados:

| Archivo | Función |
|---------|---------|
| [`repositories/attendance_repository.py`](../repositories/attendance_repository.py) línea 12-35 | Métodos: `has_student_registered_for_session()`, `has_ip_registered_for_session()`, `get_student_registered_by_ip_for_session()` |
| [`controllers/attendance_controller.py`](../controllers/attendance_controller.py) línea 125-145 | Orquesta las validaciones en orden |
| [`database.py`](../database.py) | Sesión de BD con transacciones |

### Código Clave:
```python
# repositories/attendance_repository.py
def has_ip_registered_for_session(self, session_id: str, ip_address: str) -> bool:
    query = text("SELECT 1 FROM asistencias WHERE session_id = :sid AND ip_address = :ip")
    result = self.db.execute(query, {"sid": session_id, "ip": ip_address}).fetchone()
    return result is not None
```

---

## 5. Generación y Exportación de .xlsx

**Propósito:** Docente descarga reporte de asistencia de una sesión QR en Excel.

### Flujo Completo:
```
1. Docente clickea "Descargar Asistencia (en frontend)
    ↓
2. GET /api/asistencia/exportar/<session_id>
    ↓
3. AttendanceRepository.get_session_attendance(session_id)
   ├─ SELECT materias: nombre, código, grupo
   └─ SELECT estudiantes y timestamps para esa sesión
    ↓
4. ExportService.export_attendance_to_excel(attendance_data)
   ├─ Crear Workbook con openpyxl
   ├─ Encabezados con estilos (colores, bordes, fuentes)
   ├─ Convertir timestamps a zona horaria Colombia (UTC-5)
   ├─ Agregar datos de estudiantes con fecha/hora separadas
   └─ Guardar en BytesIO
    ↓
5. ExportService.get_filename_from_data(...)
   Genera: Asistencia_IS024_G2_20260326_145930.xlsx
    ↓
6. send_file() devuelve archivo .xlsx descargable al navegador
```

### Archivos Involucrados:

| Archivo | Función |
|---------|---------|
| [`controllers/attendance_controller.py`](../controllers/attendance_controller.py) línea 164-195 | Ruta `/asistencia/exportar/<session_id>` que orquesta todo |
| [`repositories/attendance_repository.py`](../repositories/attendance_repository.py) línea 90-123 | `get_session_attendance()` obtiene datos de BD |
| [`services/export_service.py`](../services/export_service.py) | Clase completa con 3 métodos clave |

### Métodos de ExportService:

1. **`export_attendance_to_excel(attendance_data: dict)`** (línea 23-85)
   - Crea estructura y estilos del Excel
   - Convierte timestamps a UTC-5
   - Formatea datos en tabla

2. **`_to_colombia_datetime(dt_value)`** (línea 12-21)
   - Convierte cualquier timestamp a zona horaria Colombia
   - Maneja formatos ISO8601 y UTC

3. **`get_filename_from_data(attendance_data)`** (línea 87-90)
   - Genera nombre descriptivo: `Asistencia_<código>_G<grupo>_<timestamp>.xlsx`

### Código Clave (Conversión de Timestamps):
```python
# services/export_service.py
COLOMBIA_TZ = timezone(timedelta(hours=-5))

parsed_dt = datetime.fromisoformat(dt_value)  # Parsear ISO
if parsed_dt.tzinfo is None:
    parsed_dt = parsed_dt.replace(tzinfo=timezone.utc)  # Asumir UTC
return parsed_dt.astimezone(COLOMBIA_TZ)  # Convertir a UTC-5
```

---

## 6. APIs REST del Proyecto

Todas las APIs se registran bajo el prefijo `/api` y retornan JSON o HTML según sea.

### 6.1 **GET `/api/materias`**
Obtiene lista de materias disponibles para QR.

| Parámetro | Ubicación | Respuesta |
|-----------|-----------|-----------|
| Ninguno | Query | Lista de materias con formato `nombre - grupo` |
| | [`controllers/attendance_controller.py`](../controllers/attendance_controller.py) línea 34-40 | JSON array |

### 6.2 **POST `/api/qr/generate`**
Docente genera código QR para tomar asistencia.

| Parámetro | Ubicación | Respuesta |
|-----------|-----------|-----------|
| `materia_id` | Body JSON | QR en base64 + session_id (UUID) |
| | [`controllers/attendance_controller.py`](../controllers/attendance_controller.py) línea 42-73 | JSON con `qr_image`, `session_id`, `expires_in_seconds` |
| | [`factories/qr_factory.py`](../factories/qr_factory.py) | Encapsula toda la creación |

**Payload cifrado en QR:**
```json
{
  "materia_id": "IS024",
  "grupo": "2",
  "timestamp": 1711464593,
  "token": "a4b5c3d2-e1f4-..."  // UUID único = session_id
}
```

### 6.3 **GET `/api/asistencia/validar/<encoded_payload>`**
Paso 1: Estudiante escanea QR, valida que no haya expirado.

| Parámetro | Ubicación | Respuesta |
|-----------|-----------|-----------|
| `encoded_payload` | URL | HTML con formulario para ingresar nombre |
| | [`controllers/attendance_controller.py`](../controllers/attendance_controller.py) línea 75-88 | Template `estudiante/verificacion.html` |
| | [`strategies/token_validation_strategy.py`](../strategies/token_validation_strategy.py) | Valida expiridad (default 70 seg) |

### 6.4 **POST `/api/asistencia/verificar`**
Paso 2: Estudiante ingresa nombre, se valida y registra asistencia.

| Parámetro | Ubicación | Respuesta |
|-----------|-----------|-----------|
| `student_name` (form) | Formulario | Éxito o error HTML |
| `payload` (form) | Formulario | Redirige a `exito.html` o `error.html` |
| | [`controllers/attendance_controller.py`](../controllers/attendance_controller.py) línea 90-162 | Template renderizado |

**Validaciones ejecutadas (en orden):**
1. ✓ Nombre no vacío
2. ✓ Descifra payload
3. ✓ Materia válida
4. ✓ Nombre normalizado contra BD
5. ✓ Estudiante no se registró antes en esta sesión
6. ✓ IP no registró otro estudiante en esta sesión
7. ✓ IP está en red institucional
8. ✓ Registra en BD y notifica al docente en tiempo real

### 6.5 **GET `/api/asistencia/exportar/<session_id>`**
Descarga reporte de asistencia en .xlsx.

| Parámetro | Ubicación | Respuesta |
|-----------|-----------|-----------|
| `session_id` | URL | Archivo Excel descargable |
| | [`controllers/attendance_controller.py`](../controllers/attendance_controller.py) línea 164-195 | `send_file()` con MIME type |

### 6.6 **GET `/api/stream`**
WebSocket para notificaciones en tiempo real (docente recibe asistencias).

| Parámetro | Ubicación | Respuesta |
|-----------|-----------|-----------|
| Ninguno | Query | Server-Sent Events (flux continuo) |
| | [`controllers/attendance_controller.py`](../controllers/attendance_controller.py) línea 197-198 | `notification_service.subscribe()` |
| | [`services/notification_service.py`](../services/notification_service.py) | Pub/Sub con threading |

### 6.7 **Endpoints de Salud y Métricas** (main.py)

| Ruta | Propósito | Ubicación |
|------|-----------|-----------|
| `GET /health/live` | Kubernetes liveness probe | [`main.py`](../main.py) línea 67 |
| `GET /health/ready` | Kubernetes readiness probe | [`main.py`](../main.py) línea 71 |
| `GET /metrics` | Prometheus metrics (Grafana) | [`main.py`](../main.py) línea 75 |

### Seguridad en Respuestas HTTP (main.py línea 56-63):
Todos los endpoints incluyen headers automáticos:
```python
X-Content-Type-Options: nosniff          # Previene MIME sniffing
X-Frame-Options: DENY                    # Previene clickjacking
Referrer-Policy: strict-origin-when-cross-origin
Permissions-Policy: geolocation=(), ...
Content-Security-Policy: default-src 'self' ...
X-Request-ID: <uuid>                     # Traceability
```

---

## Resumen Visual de Flujo Completo

```
┌──────────────────────────────────────────────────────────────────┐
│ 1. DOCENTE: Genera QR                                             │
│    POST /api/qr/generate {materia_id}                             │
│    → QrCodeFactory.create_qr_code()                               │
│    → Retorna QR base64 + session_id                               │
└──────────────┬───────────────────────────────────────────────────┘
               │
┌──────────────▼───────────────────────────────────────────────────┐
│ 2. ESTUDIANTE: Escanea QR                                         │
│    GET /api/asistencia/validar/<payload>                          │
│    → TokenValidationStrategy.validate() ¿Expirado?                │
│    → Muestra formulario (verificacion.html)                       │
└──────────────┬───────────────────────────────────────────────────┘
               │
┌──────────────▼───────────────────────────────────────────────────┐
│ 3. ESTUDIANTE: Ingresa nombre                                     │
│    POST /api/asistencia/verificar {name, payload}                 │
│    → normalize_name() (quita acentos)                             │
│    → repo.get_students_for_class() (obtiene clase)                │
│    → Compara nombre normalizado                                   │
│    → repo.has_student_registered_for_session() ¿Duplicado?        │
│    → repo.has_ip_registered_for_session() ¿Fraude de IP?          │
│    → NetworkValidationStrategy.validate() ¿Red institucional?     │
│    → repo.record_attendance() ✓ REGISTRA                          │
│    → notification_service.publish_attendance() (TIEMPO REAL)      │
│    → Muestra exito.html                                           │
└──────────────┬───────────────────────────────────────────────────┘
               │
┌──────────────▼───────────────────────────────────────────────────┐
│ 4. DOCENTE: Descarga Excel                                        │
│    GET /api/asistencia/exportar/<session_id>                      │
│    → repo.get_session_attendance()                                │
│    → ExportService.export_attendance_to_excel()                   │
│    → Convierte timestamps → Colombia (UTC-5)                      │
│    → Genera archivo .xlsx con estilos                             │
│    → send_file() (descarga automática)                            │
└──────────────────────────────────────────────────────────────────┘
```

---

## Conclusión

**Este proyecto es una arquitectura bien pensada** que separa responsabilidades:
- **Controladores** orquestan flujos
- **Servicios** contienen lógica de negocio
- **Estrategias** (Strategy pattern) validan de forma intercambiable
- **Factories** encapsulan creación compleja
- **Repositorios** concentran acceso a datos
- **Utils** manejan transformaciones (nombres, encriptación)

Esto hace el código **testeable**, **mantenible** y **escalable**.
