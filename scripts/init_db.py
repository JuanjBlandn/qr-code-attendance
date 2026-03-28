#!/usr/bin/env python3
"""
Script para inicializar la base de datos con esquema y datos de prueba.
Ejecutar una sola vez antes de iniciar el servidor.
"""

import os
import sqlite3
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

# Importar config para obtener DATABASE_URL
from config import config


def _table_columns(cursor, table_name: str) -> set[str]:
    cursor.execute(f"PRAGMA table_info({table_name})")
    return {row[1] for row in cursor.fetchall()}


def migrate_schema_if_needed(conn: sqlite3.Connection, cursor: sqlite3.Cursor) -> None:
    """Migra esquema legado para que codigo_est pertenezca a inscripciones."""
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='estudiantes'")
    has_estudiantes = cursor.fetchone() is not None
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='inscripciones'")
    has_inscripciones = cursor.fetchone() is not None

    if not has_estudiantes or not has_inscripciones:
        return

    est_columns = _table_columns(cursor, "estudiantes")
    insc_columns = _table_columns(cursor, "inscripciones")

    needs_migration = "codigo_est" in est_columns or "codigo_est" not in insc_columns
    if not needs_migration:
        return

    print("🔄 Migrando esquema: codigo_est por materia en tabla 'inscripciones'...")
    cursor.execute("PRAGMA foreign_keys = OFF")

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS inscripciones_new (
            estudiante_id INTEGER NOT NULL REFERENCES estudiantes(id),
            materia_id INTEGER NOT NULL REFERENCES materias(id),
            codigo_est VARCHAR(50) NOT NULL,
            PRIMARY KEY (estudiante_id, materia_id),
            UNIQUE (materia_id, codigo_est)
        )
        """
    )

    if "codigo_est" in insc_columns:
        cursor.execute(
            """
            INSERT OR IGNORE INTO inscripciones_new (estudiante_id, materia_id, codigo_est)
            SELECT estudiante_id, materia_id, codigo_est
            FROM inscripciones
            """
        )
    elif "codigo_est" in est_columns:
        cursor.execute(
            """
            INSERT OR IGNORE INTO inscripciones_new (estudiante_id, materia_id, codigo_est)
            SELECT i.estudiante_id, i.materia_id, e.codigo_est
            FROM inscripciones i
            JOIN estudiantes e ON e.id = i.estudiante_id
            """
        )
    else:
        cursor.execute(
            """
            INSERT OR IGNORE INTO inscripciones_new (estudiante_id, materia_id, codigo_est)
            SELECT estudiante_id, materia_id, printf('EST-%03d', estudiante_id)
            FROM inscripciones
            """
        )

    cursor.execute("DROP TABLE inscripciones")
    cursor.execute("ALTER TABLE inscripciones_new RENAME TO inscripciones")

    if "codigo_est" in est_columns:
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS estudiantes_new (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre_completo VARCHAR(150) NOT NULL UNIQUE
            )
            """
        )
        cursor.execute(
            """
            INSERT OR IGNORE INTO estudiantes_new (id, nombre_completo)
            SELECT id, nombre_completo
            FROM estudiantes
            """
        )
        cursor.execute("DROP TABLE estudiantes")
        cursor.execute("ALTER TABLE estudiantes_new RENAME TO estudiantes")

    cursor.execute("PRAGMA foreign_keys = ON")
    conn.commit()
    print("✅ Migración de esquema completada.")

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

    cursor.execute("PRAGMA foreign_keys = ON")
    
    print(f"📦 Inicializando base de datos en: {db_path}")
    
    # ============ CREAR TABLAS ============
    try:
        # Tabla estudiantes
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS estudiantes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre_completo VARCHAR(150) NOT NULL UNIQUE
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
                codigo_est VARCHAR(50) NOT NULL,
                PRIMARY KEY (estudiante_id, materia_id),
                UNIQUE (materia_id, codigo_est)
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

    migrate_schema_if_needed(conn, cursor)
    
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
            "Juan José Blandón Castrillón",
            "Miguel Ángel Rodríguez Isaza",
            "Valentina Herrera Pérez",
            "Daniel Alejandro Valencia Rincón",
            "Camilo Andrés Moreno López",
        ]

        for nombre in estudiantes:
            try:
                cursor.execute(
                    "INSERT INTO estudiantes (nombre_completo) VALUES (?)",
                    (nombre,)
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
        # El codigo_est ahora pertenece a la inscripcion (estudiante + materia).
        cursor.execute("SELECT id FROM estudiantes ORDER BY id")
        estudiantes_db = [row[0] for row in cursor.fetchall()]

        cursor.execute("SELECT id FROM materias ORDER BY id")
        materias_db = [row[0] for row in cursor.fetchall()]

        for mat_index, mat_id in enumerate(materias_db):
            for est_pos, est_id in enumerate(estudiantes_db):
                codigo_num = ((est_pos + mat_index) % len(estudiantes_db)) + 1
                codigo_est = f"EST-{codigo_num:03d}"
                try:
                    cursor.execute(
                        """
                        INSERT INTO inscripciones (estudiante_id, materia_id, codigo_est)
                        VALUES (?, ?, ?)
                        """,
                        (est_id, mat_id, codigo_est),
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
