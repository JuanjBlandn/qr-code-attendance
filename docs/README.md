# Sistema de Asistencia QR

Backend Flask para registro de asistencia por QR con arquitectura por capas y patrones Strategy, Factory, Repository y Observer.

## 🚀 Inicio Rápido

**El proyecto ya está configurado y funcionando.** Ve a [QUICKSTART.md](QUICKSTART.md) para instrucciones de acceso desde laptop y celular.

```bash
# Iniciar el servidor (las primeras vez se crea la BD automáticamente)
python main.py

# O usa el script automatizado (Windows)
run.bat
```

**URLs de acceso:**
- Panel Docente: http://localhost:5000/docente  (desde laptop)
- API: http://192.168.0.20:5000/api
- Celular: http://192.168.0.20:5000 (escanea el QR)

## Arquitectura

- `controllers/`: endpoints HTTP y orquestación de flujo.
- `services/`: lógica de dominio transversal.
- `repositories/`: acceso a datos SQL.
- `strategies/`: validaciones intercambiables.
- `factories/`: creación de QR/payloads.
- `models/`: modelos de dominio.
- `utils/`: utilidades de cifrado y normalización.

## Seguridad y operación

- Secretos por variables de entorno (`SECRET_KEY`, `DATABASE_URL`).
- Rate limiting global con Flask-Limiter.
- CORS restringido por configuración (`CORS_ALLOWED_ORIGINS`).
- Headers de seguridad HTTP.
- Validación de red institucional por CIDR.
- Cifrado de payload QR con Fernet.
- Observabilidad: logs estructurados, `X-Request-ID`, health checks y métricas Prometheus.

## Funcionalidades Principales

### 1. Generación de Códigos QR
- Genera códigos QR cifrados con validez temporal (70 segundos)
- Payload contiene: materia, grupo, timestamp y token único

### 2. Validación de Asistencia
- Verificación en 2 pasos: Token validation → Student name matching
- Normalización de nombres para tolerancia a tildes y mayúsculas
- Validación de red institucional por rangos CIDR
- Prevención de fraude: Una IP solo puede registrar UN estudiante por sesión QR
- Registro timestamp de cada asistencia

### 3. **Exportación a Excel** ✨ NUEVO
- Endpoint: `GET /api/asistencia/exportar/<session_id>`
- Genera archivo .xlsx con:
  - Información de la materia (nombre, código, grupo)
  - Lista de estudiantes registrados
  - Fecha y hora de cada registro
  - Formato profesional con tablas y colores
- Descarga automática del archivo
- Ver [EXPORT_FEATURE.md](EXPORT_FEATURE.md) para detalles completos

### 4. Notificaciones en Tiempo Real
- Server-Sent Events (SSE) para actualizar panel docente sin polling
- Publica nombre del estudiante en tiempo real

## Variables de entorno

Copie `.env.example` a `.env` y ajuste valores:

- `APP_ENV`: `development|staging|production`
- `SECRET_KEY`: clave secreta fuerte
- `DATABASE_URL`: URL de base de datos
- `PUBLIC_BASE_URL`: URL pública para links QR
- `CORS_ALLOWED_ORIGINS`: lista de orígenes separados por coma
- `VALID_IP_RANGES`: rangos CIDR permitidos
- `LOG_LEVEL`: `DEBUG|INFO|WARNING|ERROR`

## Requisitos

- Python 3.11+
- PostgreSQL (recomendado en producción)

## Instalación

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Ejecución local

```bash
python main.py
```

Endpoints de operación:

- `GET /health/live`
- `GET /health/ready`
- `GET /metrics`

## Calidad de código

```bash
ruff check .
mypy .
bandit -r . -x tests,venv,.venv
pytest
```

## CI/CD

El pipeline está en `.github/workflows/ci.yml` y ejecuta:

- lint con Ruff
- type checking con mypy
- análisis de seguridad con Bandit
- pruebas con pytest

## Pruebas

Pruebas incluidas en `tests/` para:

- normalización de nombres
- validación de token
- validación de red
- generación de QR

## Base de Datos y Datos de Prueba

La base de datos SQLite (`asistencia_dev.db`) está inicializada con datos de prueba:

### Estudiantes (3 registrados)
- Juan José Blandón Castrillón (código: EST001)
- Miguel Ángel Rodríguez Isaza (código: EST002)
- Valentina Herrera Pérez (código: EST003)

### Materias (4 registradas)
- **Arquitectura de Sistemas** (IS024 - Grupo G1)
- **Arquitectura de Sistemas** (IS024 - Grupo G2)
- **Arquitectura de Sistemas G2** (ARQS02 - Grupo G2)
- **Metodologías Ágiles** (ISLPE06 - Grupo G1)

### Gestión de datos

Para agregar/eliminar estudiantes o materias, usa el script `manage_db.py`:

```bash
python manage_db.py
```

Este script muestra los datos actuales, permite modificaciones y valida cambios en cascada (elimina inscripciones y asistencias asociadas).

## Licencia

Este proyecto usa licencia MIT. Ver archivo `LICENSE`.
