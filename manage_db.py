#!/usr/bin/env python3
"""
Script para gestionar la base de datos: eliminar estudiantes, materias y agregar nuevas.
"""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "asistencia_dev.db"

def execute_query(query, params=None):
    """Ejecuta una query en la BD."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        conn.commit()
        return cursor.fetchall() if query.strip().upper().startswith("SELECT") else cursor.rowcount
    finally:
        conn.close()

def delete_students(names):
    """Elimina estudiantes por nombre completo."""
    for name in names:
        # Primero obtener el ID del estudiante
        query = "SELECT id FROM estudiantes WHERE nombre_completo = ?"
        result = execute_query(query, (name,))
        if result:
            student_id = result[0][0]
            # Eliminar inscripciones (cascada)
            execute_query("DELETE FROM inscripciones WHERE estudiante_id = ?", (student_id,))
            # Eliminar asistencias
            execute_query("DELETE FROM asistencias WHERE estudiante_id = ?", (student_id,))
            # Eliminar estudiante
            execute_query("DELETE FROM estudiantes WHERE id = ?", (student_id,))
            print(f"✓ Estudiante eliminado: {name}")
        else:
            print(f"✗ Estudiante no encontrado: {name}")

def delete_subjects(names):
    """Elimina materias por nombre."""
    for name in names:
        # Obtener el ID de la materia
        query = "SELECT id FROM materias WHERE nombre_materia = ?"
        result = execute_query(query, (name,))
        if result:
            subject_id = result[0][0]
            # Eliminar inscripciones (cascada)
            execute_query("DELETE FROM inscripciones WHERE materia_id = ?", (subject_id,))
            # Eliminar asistencias
            execute_query("DELETE FROM asistencias WHERE materia_id = ?", (subject_id,))
            # Eliminar materia
            execute_query("DELETE FROM materias WHERE id = ?", (subject_id,))
            print(f"✓ Materia eliminada: {name}")
        else:
            print(f"✗ Materia no encontrada: {name}")

def add_subject(nombre_materia, codigo_materia, grupo):
    """Añade una nueva materia."""
    # Verificar si ya existe
    query = "SELECT id FROM materias WHERE codigo_materia = ? AND grupo = ?"
    result = execute_query(query, (codigo_materia, grupo))
    if result:
        print(f"✗ Materia ya existe: {nombre_materia} ({codigo_materia} - {grupo})")
        return
    
    insert_query = "INSERT INTO materias (nombre_materia, codigo_materia, grupo) VALUES (?, ?, ?)"
    execute_query(insert_query, (nombre_materia, codigo_materia, grupo))
    print(f"✓ Materia agregada: {nombre_materia} ({codigo_materia} - {grupo})")

def show_current_data():
    """Muestra datos actuales de la BD."""
    print("\n" + "="*70)
    print("ESTUDIANTES ACTUALES:")
    print("="*70)
    result = execute_query("SELECT id, nombre_completo FROM estudiantes ORDER BY nombre_completo")
    for row in result:
        print(f"  {row[0]}. {row[1]}")
    
    print("\n" + "="*70)
    print("MATERIAS ACTUALES:")
    print("="*70)
    result = execute_query("SELECT id, nombre_materia, codigo_materia, grupo FROM materias ORDER BY nombre_materia")
    for row in result:
        print(f"  {row[0]}. {row[1]} ({row[2]} - Grupo {row[3]})")

if __name__ == "__main__":
    print("\n" + "="*70)
    print("GESTOR DE BASE DE DATOS - ASISTENCIA QR")
    print("="*70)
    
    # Mostrar datos antes
    show_current_data()
    
    # Ejecutar cambios
    print("\n" + "="*70)
    print("EJECUTANDO CAMBIOS...")
    print("="*70)
    
    # Eliminar estudiantes
    delete_students([
        "Daniel Alejandro Valencia Rincón",
        "Camilo Andrés Moreno López"
    ])
    
    # Eliminar materias
    delete_subjects([
        "Bases de Datos Avanzada",
        "Programación Orientada a Objetos"
    ])
    
    # Agregar nueva materia
    add_subject("Arquitectura de Sistemas", "IS024", "G2")
    
    # Mostrar datos después
    show_current_data()
    
    print("\n" + "="*70)
    print("✅ CAMBIOS COMPLETADOS")
    print("="*70 + "\n")
