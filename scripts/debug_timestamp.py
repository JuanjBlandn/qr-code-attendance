#!/usr/bin/env python3
"""Debug script para verificar el datos timestamp"""
import sqlite3
from pathlib import Path

db_path = Path(__file__).parent / "asistencia_dev.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

cursor.execute("""
    SELECT e.nombre_completo, a.timestamp, typeof(a.timestamp)
    FROM asistencias a
    JOIN estudiantes e ON a.estudiante_id = e.id
    LIMIT 1
""")

result = cursor.fetchone()
conn.close()

if result:
    print(f"Nombre: {result[0]}")
    print(f"Timestamp valor: {result[1]}")
    print(f"Timestamp tipo: {result[2]}")
    print(f"Python type: {type(result[1])}")
else:
    print("No hay registros")
