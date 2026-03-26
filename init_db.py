#!/usr/bin/env python3
"""
Script para inicializar la base de datos con esquema y datos de prueba.
Ejecutar una sola vez antes de iniciar el servidor.
"""

import os
import sqlite3
from pathlib import Path

# Importar config para obtener DATABASE_URL
from config import config

def init_database():
    """Crea las tablas de la BD si no existen e inserta datos de prueba."""
    
    # Extraer ruta de archivo de DATABASE_URL (sqlite:///./archivo.db)
    db_url = config.DATABASE_URL
    if db_url.startswith("sqlite:///"):
        db_path = db_url.replace("sqlite:///", "")
    else:
        raise ValueError(f"DATABASE_URL no es SQLite válido: {db_url}")
    
    # Crear conexión
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print(f"📦 Inicializando base de datos en: {db_path}")
    
    # ============ CREAR TABLAS ============
    try:
        # Tabla estudiantes
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS estudiantes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre_completo VARCHAR(150) NOT NULL UNIQUE,
                codigo_est VARCHAR(50) NOT NULL UNIQUE
            )
        """)
        print("✓ Tabla 'estudiantes' creada/validada")
        
        # Tabla materias
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS materias (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre_materia VARCHAR(150) NOT NULL,
                codigo_materia VARCHAR(20) NOT NULL,
                grupo VARCHAR(10) NOT NULL,
                UNIQUE(codigo_materia, grupo)
            )
        """)
        print("✓ Tabla 'materias' creada/validada")
        
        # Tabla inscripciones
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS inscripciones (
                estudiante_id INTEGER NOT NULL REFERENCES estudiantes(id),
                materia_id INTEGER NOT NULL REFERENCES materias(id),
                PRIMARY KEY (estudiante_id, materia_id)
            )
        """)
        print("✓ Tabla 'inscripciones' creada/validada")
        
        # Tabla asistencias
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS asistencias (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id VARCHAR(100) NOT NULL,
                estudiante_id INTEGER NOT NULL REFERENCES estudiantes(id),
                materia_id INTEGER NOT NULL REFERENCES materias(id),
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                ip_address VARCHAR(45),
                UNIQUE(session_id, estudiante_id)
            )
        """)
        print("✓ Tabla 'asistencias' creada/validada")
        
    except sqlite3.OperationalError as e:
        if "already exists" in str(e):
            print("ℹ️  Las tablas ya existen, pasando a datos de prueba...")
        else:
            raise
    
    # ============ INSERTAR DATOS DE PRUEBA ============
    print("\n📝 Insertando datos de prueba...")
    
    try:
        # Limpiar datos previos (opcional, comentar para mantener histórico)
        # cursor.execute("DELETE FROM asistencias")
        # cursor.execute("DELETE FROM inscripciones")
        # cursor.execute("DELETE FROM materias")
        # cursor.execute("DELETE FROM estudiantes")
        
        # Insertar estudiantes
        estudiantes = [
            ("Juan José Blandón Castrillón", "EST-001"),
            ("Miguel Ángel Rodríguez Isaza", "EST-002"),
            ("Valentina Herrera Pérez", "EST-003"),
            ("Daniel Alejandro Valencia Rincón", "EST-004"),
            ("Camilo Andrés Moreno López", "EST-005"),
        ]
        
        for nombre, codigo in estudiantes:
            try:
                cursor.execute(
                    "INSERT INTO estudiantes (nombre_completo, codigo_est) VALUES (?, ?)",
                    (nombre, codigo)
                )
                print(f"  ✓ Estudiante: {nombre}")
            except sqlite3.IntegrityError:
                print(f"  ℹ️  Estudiante ya existe: {nombre}")
        
        # Insertar materias
        materias = [
            ("Arquitectura de Sistemas", "IS024", "G1"),
            ("Bases de Datos Avanzada", "ISLPE04", "G1"),
            ("Metodologías Ágiles", "ISLPE06", "G1"),
            ("Programación Orientada a Objetos", "IS023", "G2"),
        ]
        
        for nombre, codigo, grupo in materias:
            try:
                cursor.execute(
                    "INSERT INTO materias (nombre_materia, codigo_materia, grupo) VALUES (?, ?, ?)",
                    (nombre, codigo, grupo)
                )
                print(f"  ✓ Materia: {nombre} ({codigo}/{grupo})")
            except sqlite3.IntegrityError:
                print(f"  ℹ️  Materia ya existe: {nombre} ({codigo}/{grupo})")
        
        # Insertar inscripciones (todos en todas las materias para pruebas)
        cursor.execute("SELECT id FROM estudiantes")
        estudiantes_db = [row[0] for row in cursor.fetchall()]
        
        cursor.execute("SELECT id FROM materias")
        materias_db = [row[0] for row in cursor.fetchall()]
        
        for est_id in estudiantes_db:
            for mat_id in materias_db:
                try:
                    cursor.execute(
                        "INSERT INTO inscripciones (estudiante_id, materia_id) VALUES (?, ?)",
                        (est_id, mat_id)
                    )
                except sqlite3.IntegrityError:
                    pass  # Ya existe
        
        print(f"  ✓ Inscripciones: {len(estudiantes_db)} estudiantes × {len(materias_db)} materias")
        
        conn.commit()
        print("\n✅ Base de datos inicializada correctamente.")
        print(f"📍 Archivo: {db_path}")
        
    except Exception as e:
        conn.rollback()
        print(f"❌ Error al insertar datos: {e}")
        raise
    finally:
        conn.close()

if __name__ == "__main__":
    init_database()
