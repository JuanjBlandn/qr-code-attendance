#!/usr/bin/env python3
"""
Script para generar un QR de prueba en HTML.
Útil para validar el flujo completo sin necesidad de estar en el panel docente.
"""

import base64
import json
import time
import uuid
from utils.encryption import encrypt_data
from models.qr_payload import QrPayload
import pyqrcode
import io

def generate_test_qr():
    """Genera un QR de prueba y lo exporta a HTML."""
    
    print("📦 Generando QR de prueba...")
    
    # Crear payload
    payload = QrPayload(
        materia_id="IS024",
        grupo="G1",
        timestamp=int(time.time()),
        token=str(uuid.uuid4())
    )
    
    print(f"  Token: {payload.token}")
    print(f"  Válido por: 70 segundos")
    
    # Cifrar y codificar
    payload_json = payload.to_json_string()
    encrypted_payload = encrypt_data(payload_json)
    encoded_payload = base64.urlsafe_b64encode(encrypted_payload).decode('utf-8')
    
    # Generar QR
    qr_url = f"http://192.168.0.20:5000/api/asistencia/validar/{encoded_payload}"
    qr_code = pyqrcode.create(qr_url)
    
    # Exportar a PNG en memoria
    buffer = io.BytesIO()
    qr_code.png(buffer, scale=6)
    qr_image_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
    
    # Crear HTML
    html_content = f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>QR de Prueba - Asistencia</title>
    <script src="https://cdn.tailwindcss.com"></script>
    <style>
        @keyframes fadeIn {{
            from {{ opacity: 0; transform: scale(0.95); }}
            to {{ opacity: 1; transform: scale(1); }}
        }}
        body {{ animation: fadeIn 0.5s ease-out; }}
    </style>
</head>
<body class="bg-gradient-to-br from-blue-50 to-gray-100 min-h-screen flex items-center justify-center p-4">
    <div class="bg-white rounded-2xl shadow-2xl p-8 w-full max-w-md">
        <h1 class="text-3xl font-bold text-center mb-2 text-gray-800">QR de Prueba</h1>
        <p class="text-center text-gray-500 mb-6">Arquitectura de Sistemas (IS024/G1)</p>
        
        <div class="flex justify-center mb-6">
            <div class="p-4 bg-white border-4 border-gray-200 rounded-lg">
                <img src="data:image/png;base64,{qr_image_base64}" alt="Código QR" class="w-96 h-96">
            </div>
        </div>
        
        <div class="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-6">
            <h2 class="font-bold text-blue-900 mb-2">📋 Instrucciones:</h2>
            <ol class="text-sm text-blue-800 space-y-1 list-decimal list-inside">
                <li>Escanea este QR con tu celular</li>
                <li>Ingresa tu nombre completo (con tildes)</li>
                <li>Presiona "Verificar y Registrar"</li>
                <li>Verás confirmación de asistencia</li>
            </ol>
        </div>
        
        <div class="bg-amber-50 border border-amber-200 rounded-lg p-4 mb-6">
            <h2 class="font-bold text-amber-900 mb-2">⏱️ Importante:</h2>
            <p class="text-sm text-amber-800">Este QR es válido por <strong>70 segundos</strong>. Después expirará.</p>
            <p class="text-xs text-amber-700 mt-2">Token: {payload.token}</p>
        </div>
        
        <div class="bg-green-50 border border-green-200 rounded-lg p-4">
            <h2 class="font-bold text-green-900 mb-2">✅ Estudiantes de prueba:</h2>
            <ul class="text-sm text-green-800 space-y-1">
                <li>• Juan José Blandón Castrillón</li>
                <li>• Miguel Ángel Rodríguez Isaza</li>
                <li>• Valentina Herrera Pérez</li>
                <li>• Daniel Alejandro Valencia Rincón</li>
                <li>• Camilo Andrés Moreno López</li>
            </ul>
        </div>
        
        <p class="text-center text-gray-500 text-xs mt-6">
            <a href="http://192.168.0.20:5000/docente" class="text-blue-500 hover:underline">Para generar más QR, ve al panel docente →</a>
        </p>
    </div>
</body>
</html>
"""
    
    # Guardar archivo
    output_file = "test_qr.html"
    with open(output_file, "w", encoding="utf-8") as f:
        f.write(html_content)
    
    print(f"\n✅ QR de prueba generado: {output_file}")
    print(f"\nAbre en tu navegador:")
    print(f"  file://{__file__.replace('generate_test_qr.py', output_file)}")
    print(f"\nO accede directamente desde el QR que apareció.")

if __name__ == "__main__":
    generate_test_qr()
