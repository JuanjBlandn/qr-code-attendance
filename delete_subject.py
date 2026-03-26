#!/usr/bin/env python3
"""
Script para eliminar materia específica
"""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "asistencia_dev.db"

def delete_subject(nombre_materia):
    """Elimina una materia y sus dependencias."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    try:
        # Obtener ID de la materia
        cursor.execute("SELECT id FROM materias WHERE nombre_materia = ?", (nombre_materia,))
        result = cursor.fetchone()
        
        if result:
            subject_id = result[0]
            # Eliminar inscripciones
            cursor.execute("DELETE FROM inscripciones WHERE materia_id = ?", (subject_id,))
            # Eliminar asistencias
            cursor.execute("DELETE FROM asistencias WHERE materia_id = ?", (subject_id,))
            # Eliminar materia
            cursor.execute("DELETE FROM materias WHERE id = ?", (subject_id,))
            conn.commit()
            print(f"✓ Materia eliminada: {nombre_materia}")
        else:
            print(f"✗ Materia no encontrada: {nombre_materia}")
    finally:
        conn.close()

def show_subjects():
    """Muestra todas las materias."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, nombre_materia, codigo_materia, grupo FROM materias ORDER BY nombre_materia")
    result = cursor.fetchall()
    conn.close()
    
    print("\n" + "="*70)
    print("MATERIAS ACTUALES:")
    print("="*70)
    for row in result:
        print(f"  {row[0]}. {row[1]} ({row[2]} - Grupo {row[3]})")
    print("="*70 + "\n")

if __name__ == "__main__":
    print("\n" + "="*70)
    print("ANTES:")
    print("="*70)
    show_subjects()
    
    delete_subject("Arquitectura de Sistemas G2")
    
    print("\n" + "="*70)
    print("DESPUÉS:")
    print("="*70)
    show_subjects()
