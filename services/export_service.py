import logging
from datetime import datetime, timedelta, timezone
from io import BytesIO

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

logger = logging.getLogger(__name__)
COLOMBIA_TZ = timezone(timedelta(hours=-5))


class ExportService:
    """Servicio para exportar datos de asistencia a Excel."""

    @staticmethod
    def _to_colombia_datetime(dt_value: str | None) -> datetime | None:
        """
        Convierte un timestamp al huso horario de Colombia (UTC-5).

        Si el valor no trae zona horaria, se asume UTC.
        """
        if not dt_value:
            return None

        try:
            normalized = str(dt_value).replace("Z", "+00:00")
            parsed_dt = datetime.fromisoformat(normalized)
        except (ValueError, TypeError):
            return None

        if parsed_dt.tzinfo is None:
            parsed_dt = parsed_dt.replace(tzinfo=timezone.utc)

        return parsed_dt.astimezone(COLOMBIA_TZ)

    @staticmethod
    def export_attendance_to_excel(attendance_data: dict) -> BytesIO:
        """
        Genera un archivo Excel con los datos de asistencia de una sesión QR.
        
        Args:
            attendance_data: Diccionario con:
                - materia_nombre: str (nombre de la materia)
                - materia_codigo: str (código de la materia)
                - grupo: str (grupo)
                - session_date: str (fecha y hora de la sesión)
                - students: list[dict] con keys: nombre, fecha_hora
        
        Returns:
            BytesIO: Archivo Excel en bytes
        """
        wb = Workbook()
        ws = wb.active
        ws.title = "Asistencia"

        # Estilos
        header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF", size=12)
        border = Border(
            left=Side(style="thin"),
            right=Side(style="thin"),
            top=Side(style="thin"),
            bottom=Side(style="thin")
        )
        center_align = Alignment(horizontal="center", vertical="center", wrap_text=True)
        left_align = Alignment(horizontal="left", vertical="center", wrap_text=True)

        # Título y información de la sesión
        ws["A1"] = "REPORTE DE ASISTENCIA - QR"
        ws["A1"].font = Font(bold=True, size=14)
        ws.merge_cells("A1:D1")

        ws["A3"] = "Materia:"
        ws["B3"] = attendance_data.get("materia_nombre", "N/A")
        ws["A4"] = "Código:"
        ws["B4"] = attendance_data.get("materia_codigo", "N/A")
        ws["A5"] = "Grupo:"
        ws["B5"] = attendance_data.get("grupo", "N/A")
        ws["A6"] = "Fecha/Hora Sesión QR:"
        session_date_raw = attendance_data.get("session_date")
        session_dt = ExportService._to_colombia_datetime(session_date_raw)
        ws["B6"] = session_dt.strftime("%Y-%m-%d %H:%M:%S") if session_dt else (session_date_raw or "N/A")

        # Encabezados de la tabla
        row = 8
        headers = ["N°", "Nombre Estudiante", "Fecha de Registro", "Hora de Registro"]
        for col, header in enumerate(headers, start=1):
            cell = ws.cell(row=row, column=col)
            cell.value = header
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = center_align
            cell.border = border

        # Datos de estudiantes
        students = attendance_data.get("students", [])
        for idx, student in enumerate(students, start=1):
            row += 1
            
            # Número
            cell = ws.cell(row=row, column=1)
            cell.value = idx
            cell.alignment = center_align
            cell.border = border
            
            # Nombre
            cell = ws.cell(row=row, column=2)
            cell.value = student.get("nombre", "N/A")
            cell.alignment = left_align
            cell.border = border
            
            # Fecha
            fecha_hora_str = student.get("fecha_hora", "")
            fecha = ""
            hora = ""
            if fecha_hora_str:
                try:
                    dt = ExportService._to_colombia_datetime(fecha_hora_str)
                    if dt is None:
                        raise ValueError("Fecha inválida")
                    fecha = dt.strftime("%Y-%m-%d")
                    hora = dt.strftime("%H:%M:%S")
                except (ValueError, AttributeError):
                    fecha = fecha_hora_str
                    hora = ""
            
            cell = ws.cell(row=row, column=3)
            cell.value = fecha
            cell.alignment = center_align
            cell.border = border
            
            # Hora
            cell = ws.cell(row=row, column=4)
            cell.value = hora
            cell.alignment = center_align
            cell.border = border

        # Ajustes de ancho
        ws.column_dimensions["A"].width = 8
        ws.column_dimensions["B"].width = 35
        ws.column_dimensions["C"].width = 15
        ws.column_dimensions["D"].width = 15

        # Guardar en BytesIO
        output = BytesIO()
        wb.save(output)
        output.seek(0)
        return output

    @staticmethod
    def get_filename_from_data(attendance_data: dict) -> str:
        """Genera nombre de archivo basado en la fecha de la sesión QR."""
        materia = attendance_data.get("materia_codigo", "Asistencia")
        grupo = attendance_data.get("grupo", "General")
        
        # Usar la fecha de sesión (fecha del primer registro)
        session_date_str = attendance_data.get("session_date", "")
        session_dt = ExportService._to_colombia_datetime(session_date_str)
        
        if session_dt:
            # Formato legible: YYYY-MM-DD_HH-MM-SS
            fecha_hora = session_dt.strftime("%Y-%m-%d_%H-%M-%S")
        else:
            fecha_hora = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
        
        return f"Asistencia_{materia}_G{grupo}_{fecha_hora}.xlsx"
