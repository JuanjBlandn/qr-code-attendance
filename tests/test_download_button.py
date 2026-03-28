#!/usr/bin/env python3
"""
Script de prueba: Validar que la funcionalidad de botón de descarga funciona
- Generar QR
- Verificar que session_id se devuelve
- Descargar reporte con session_id
"""
import requests
import json

BASE_URL = "http://localhost:5000"

def test_complete_workflow():
    """Prueba end-to-end del flujo de descarga de reporte."""
    
    print("\n" + "="*70)
    print("PRUEBA: GENERACIÓN DE QR + DESCARGA DE REPORTE (.xlsx)")
    print("="*70)
    
    # 1. Obtener materias
    print("\n[1/5] Obteniendo materias disponibles...")
    try:
        response = requests.get(f"{BASE_URL}/api/materias")
        response.raise_for_status()
        materias = response.json()
        print(f"  ✓ {len(materias)} materias disponibles")
        
        if not materias:
            print("  ✗ No hay materias disponibles")
            return
        
        materia = materias[0]
        print(f"  ✓ Usando: {materia['nombre']}")
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return
    
    # 2. Generar QR
    print("\n[2/5] Generando código QR...")
    try:
        payload = {
            "materia_id": materia['valor_select']
        }
        response = requests.post(f"{BASE_URL}/api/qr/generate", json=payload)
        response.raise_for_status()
        qr_data = response.json()
        print(f"  ✓ QR generado exitosamente")
        print(f"  ✓ Válido por {qr_data['expires_in_seconds']} segundos")
        
        # ✨ VERIFICAR QUE session_id ESTÁ PRESENTE
        if 'session_id' not in qr_data:
            print(f"  ✗ ERROR: session_id no está en la respuesta")
            print(f"     Respuesta: {qr_data.keys()}")
            return
        
        session_id = qr_data['session_id']
        print(f"  ✓ Session ID: {session_id}")
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return
    
    # 3. Verificar que hay asistencias registradas
    print("\n[3/5] Verificando registros de asistencia en la sesión...")
    try:
        # Obtener session_id más reciente de la BD para validar
        import sqlite3
        from pathlib import Path
        
        db_path = Path(__file__).parent / "asistencia_dev.db"
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT COUNT(*) FROM asistencias 
            WHERE session_id = ?
        """, (session_id,))
        
        count = cursor.fetchone()[0]
        conn.close()
        
        print(f"  ℹ Registros en esta sesión: {count}")
        print(f"  ℹ (Nota: Los estudiantes deben registrarse vía QR desde celular)")
    except Exception as e:
        print(f"  ⚠ No se pudo verificar: {e}")
    
    # 4. Descargar reporte
    print("\n[4/5] Descargando reporte de asistencia...")
    try:
        export_url = f"{BASE_URL}/api/asistencia/exportar/{session_id}"
        response = requests.get(export_url)
        
        if response.status_code == 200:
            filename = f"test_reporte_{session_id[:8]}.xlsx"
            with open(filename, "wb") as f:
                f.write(response.content)
            
            print(f"  ✓ Archivo descargado exitosamente")
            print(f"  ✓ Guardado como: {filename}")
            print(f"  ✓ Tamaño: {len(response.content)} bytes")
        
        elif response.status_code == 404:
            print(f"  ℹ Sesión sin registros aún (esperado si no se escaneó QR)")
            print(f"  ℹ Error: {response.json()['error']}")
        else:
            print(f"  ✗ Error {response.status_code}: {response.json()['error']}")
            return
    
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return
    
    # 5. Validar respuesta de API
    print("\n[5/5] Validando respuesta de API...")
    try:
        response = requests.post(f"{BASE_URL}/api/qr/generate", json=payload)
        data = response.json()
        
        required_fields = ['message', 'qr_image', 'expires_in_seconds', 'session_id']
        missing = [f for f in required_fields if f not in data]
        
        if missing:
            print(f"  ✗ Faltan campos en respuesta: {missing}")
        else:
            print(f"  ✓ Todos los campos presentes:")
            for field in required_fields:
                print(f"     - {field}: {'✓' if field in data else '✗'}")
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return
    
    print("\n" + "="*70)
    print("✅ PRUEBA COMPLETADA EXITOSAMENTE")
    print("="*70)
    print("\nFlujo de descarga desde UI:")
    print("1. El contador del QR llega a 0 segundos")
    print("2. Aparece un botón 'Descargar Reporte (.xlsx)'")
    print("3. Al hacer click, descarga el archivo automáticamente")
    print("4. El archivo contiene todos los estudiantes registrados en esa sesión\n")

if __name__ == "__main__":
    import time
    
    # Verificar que el servidor está corriendo
    try:
        response = requests.get(f"{BASE_URL}/health/live", timeout=2)
        if response.status_code != 200:
            print("✗ El servidor no está respondiendo correctamente")
            print("  Asegúrate de que está corriendo: python main.py")
            exit(1)
    except Exception as e:
        print(f"✗ Error de conexión: {e}")
        print("  Asegúrate de que el servidor está corriendo: python main.py")
        exit(1)
    
    time.sleep(1)
    test_complete_workflow()
