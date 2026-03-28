#!/usr/bin/env python3
"""
Script de prueba: Validar que una IP no puede registrar múltiples estudiantes.
"""

import requests
import json
import time
import base64
from models.qr_payload import QrPayload
from utils.encryption import encrypt_data
import uuid

API_BASE = "http://localhost:5000/api"

def test_ip_restriction():
    """Prueba que una IP solo puede registrar 1 estudiante por QR."""
    
    print("=" * 70)
    print("PRUEBA: Una IP solo puede registrar UN estudiante por sesión QR")
    print("=" * 70)
    
    # 1. Obtener materias
    print("\n[1/6] Obteniendo materias disponibles...")
    resp = requests.get(f"{API_BASE}/materias")
    materias = resp.json()
    print(f"  ✓ {len(materias)} materias disponibles")
    
    # Seleccionar primera materia
    materia = materias[0]
    print(f"  Seleccionada: {materia['nombre']}")
    
    # 2. Generar QR
    print("\n[2/6] Generando código QR...")
    resp = requests.post(
        f"{API_BASE}/qr/generate",
        json={"materia_id": materia['valor_select']},
        headers={"Content-Type": "application/json"}
    )
    qr_data = resp.json()
    payload_image = qr_data["qr_image"]  # No lo necesitamos
    token = qr_data["expires_in_seconds"]
    print(f"  ✓ QR generado (válido por {token} segundos)")
    
    # Extraer el token y payload del método manual (simulado)
    # Lo haremos de forma manual generando el payload
    session_id = str(uuid.uuid4())
    payload = QrPayload(
        materia_id="IS024",
        grupo="G1",
        timestamp=int(time.time()),
        token=session_id
    )
    
    payload_json = payload.to_json_string()
    encrypted_payload = encrypt_data(payload_json)
    encoded_payload = base64.urlsafe_b64encode(encrypted_payload).decode('utf-8')
    print(f"  Token de sesión: {session_id[:8]}...")
    
    # 3. Registrar primer estudiante
    print("\n[3/6] Registrando PRIMER estudiante (Juan José)...")
    resp = requests.post(
        f"{API_BASE}/asistencia/verificar",
        data={
            "student_name": "Juan José Blandón Castrillón",
            "payload": encoded_payload
        }
    )
    
    if resp.status_code == 200:
        print("  ✓ Primera asistencia registrada correctamente")
        print(f"  Nombre registrado: Juan José Blandón Castrillón")
    else:
        print(f"  ✗ Error: {resp.status_code}")
        print(f"  {resp.text[:200]}")
        return False
    
    # 4. Intentar registrar segundo estudiante
    print("\n[4/6] Intentando registrar SEGUNDO estudiante (Miguel Ángel) desde MISMA IP...")
    print("  ⚠️  Esto DEBE FALLAR (validación de seguridad)")
    
    resp = requests.post(
        f"{API_BASE}/asistencia/verificar",
        data={
            "student_name": "Miguel Ángel Rodríguez Isaza",
            "payload": encoded_payload
        }
    )
    
    if resp.status_code == 400:
        error_text = resp.text
        if "device" in error_text.lower() or "ip" in error_text.lower() or "dispositivo" in error_text.lower():
            print("  ✓ VALIDACIÓN FUNCIONÓ CORRECTAMENTE")
            print(f"  Error capturado: {error_text[:150]}...")
            return True
        else:
            print(f"  ✗ Error diferente: {error_text}")
            return False
    else:
        print(f"  ✗ ERROR: La validación NO funcionó")
        print(f"  Status esperado: 400, obtenido: {resp.status_code}")
        print(f"  Respuesta: {resp.text}")
        return False

if __name__ == "__main__":
    success = test_ip_restriction()
    print("\n" + "=" * 70)
    if success:
        print("✅ PRUEBA EXITOSA: Sistema rechaza múltiples estudiantes por IP")
    else:
        print("❌ PRUEBA FALLIDA: El sistema todavía permite múltiples estudiantes")
    print("=" * 70)
