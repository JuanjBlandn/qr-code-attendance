# Documentación: Exportación de Asistencia a Excel

## Descripción General

Se ha agregado funcionalidad completa para exportar registros de asistencia de una sesión QR a un archivo Excel (.xlsx) con formato profesional.

## Cambios Realizados

### 1. **Nueva Dependencia**
- **Archivo modificado:** `requirements.txt`
- **Cambio:** Agregada librería `openpyxl==3.1.2` para generación de archivos Excel

### 2. **Nuevo Servicio: ExportService**
- **Archivo creado:** `services/export_service.py`
- **Clases:**
  - `ExportService`: Maneja toda la lógica de exportación
  
- **Métodos principales:**
  - `export_attendance_to_excel(attendance_data)`: Genera archivo Excel con formato profesional
  - `get_filename_from_data(attendance_data)`: Genera nombre automático del archivo

**Características del Excel generado:**
- Título y información de la sesión (materia, código, grupo, fecha/hora)
- Tabla formatada con bordes y colores
- Columnas: N°, Nombre Estudiante, Fecha de Registro, Hora de Registro
- Ancho automático de columnas
- Encabezados en azul con texto blanco

### 3. **Nuevo Método en Repositorio**
- **Archivo modificado:** `repositories/attendance_repository.py`
- **Método agregado:** `get_session_attendance(session_id)`

**Funcionalidad:**
- Obtiene todos los datos de asistencia para una sesión QR específica
- Incluye: nombre materia, código, grupo, lista de estudiantes, fechas y horas
- Retorna `None` si la sesión no existe

**Query SQL asociada:**
```sql
SELECT DISTINCT m.nombre_materia, m.codigo_materia, m.grupo
FROM asistencias a
JOIN materias m ON a.materia_id = m.id
WHERE a.session_id = :sid
LIMIT 1
```

### 4. **Nuevo Endpoint en Controlador**
- **Archivo modificado:** `controllers/attendance_controller.py`
- **Ruta:** `GET /api/asistencia/exportar/<session_id>`
- **Parámetro:** `session_id` (UUID de la sesión QR)

**Respuesta exitosa (200):**
- Descarga archivo .xlsx

**Respuestas de error:**
- `404`: Sesión no encontrada o sin registros
- `500`: Error interno en la generación del archivo

**Nombre del archivo generado:** `Asistencia_<CÓDIGO_MATERIA>_G<GRUPO>_<TIMESTAMP>.xlsx`

Ejemplo: `Asistencia_IS024_G1_20260326_143025.xlsx`

## Ejemplo de Uso

### Desde el navegador:
```
GET http://192.168.0.20:5000/api/asistencia/exportar/550e8400-e29b-41d4-a716-446655440000
```

### Desde código Python:
```python
import requests

session_id = "550e8400-e29b-41d4-a716-446655440000"
response = requests.get(f"http://localhost:5000/api/asistencia/exportar/{session_id}")

if response.status_code == 200:
    with open("asistencia.xlsx", "wb") as f:
        f.write(response.content)
    print("✓ Archivo descargado exitosamente")
else:
    print(f"Error: {response.json()}")
```

## Integración con Frontend

El endpoint está listo para ser integrado en el panel del docente. Sugerencia de implementación:

```html
<!-- Botón en docente/index.html -->
<button onclick="exportarAsistencia(sessionId)">Descargar Excel</button>

<script>
function exportarAsistencia(sessionId) {
    const url = `/api/asistencia/exportar/${sessionId}`;
    const link = document.createElement('a');
    link.href = url;
    link.download = `asistencia_${sessionId}.xlsx`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
}
</script>
```

## Contenido del Archivo Excel

### Sección de Información (Filas 1-6)
```
REPORTE DE ASISTENCIA - QR
(en blanco)
Materia:        Arquitectura de Sistemas
Código:         IS024
Grupo:          G1
Fecha/Hora Sesión QR:  2026-03-26 14:30:45
```

### Tabla de Estudiantes (A partir de fila 8)
| N° | Nombre Estudiante | Fecha de Registro | Hora de Registro |
|----|--------------------|-------------------|------------------|
| 1  | Juan José Blandón Castrillón | 2026-03-26 | 14:30:45 |
| 2  | Miguel Ángel Rodríguez Isaza | 2026-03-26 | 14:31:12 |

## Registros de Log

Cuando se exporta exitosamente, se genera un log:
```
INFO | Asistencia exportada: Asistencia_IS024_G1_20260326_143025.xlsx (sesión 550e8400..., 2 estudiantes)
```

En caso de error:
```
ERROR | Error al exportar asistencia: [descripción del error]
```

## Estructura de Datos Interna

**Diccionario `attendance_data` esperado:**
```python
{
    "session_id": "550e8400-e29b-41d4-a716-446655440000",
    "materia_nombre": "Arquitectura de Sistemas",
    "materia_codigo": "IS024",
    "grupo": "G1",
    "session_date": "2026-03-26 14:30:45",
    "students": [
        {
            "nombre": "Juan José Blandón Castrillón",
            "fecha_hora": "2026-03-26T14:30:45"
        },
        {
            "nombre": "Miguel Ángel Rodríguez Isaza",
            "fecha_hora": "2026-03-26T14:31:12"
        }
    ],
    "total_students": 2
}
```

## Testing

Para probar el endpoint:

```bash
# Usar cualquier session_id existente de la BD
curl -X GET "http://localhost:5000/api/asistencia/exportar/550e8400-e29b-41d4-a716-446655440000" \
  -o test_export.xlsx
```

## Seguridad

- El endpoint está protegido por rate limiting global (120/minute)
- Se valida que la sesión exista antes de generar el archivo
- Los logs registran quién exportó y cuántos estudiantes se incluyeron
- El archivo se genera en memoria (BytesIO), sin almacenamiento en disco

## Notas de Implementación

- Usamos `datetime.isoformat()` para mantener consistencia temporal
- El archivo se genera bajo demanda en `BytesIO` para evitar files en disco
- Los encabezados MIME se configuran automáticamente: `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`
- Compatible con Excel 2007+ (.xlsx), LibreOffice, Google Sheets

## Próximas Mejoras Sugeridas

- [ ] Agregar filtros por rango de fechas
- [ ] Exportación múltiple de sesiones en un solo archivo
- [ ] Formato CSV como alternativa a Excel
- [ ] Incluir estadísticas (asistencia/inasistencia)
- [ ] Descarga directa desde panel docente con UI mejorada
