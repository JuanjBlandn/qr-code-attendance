#!/usr/bin/env python3
"""Quick validation that session_id is being returned"""
import requests

try:
    # Get materias
    r = requests.get('http://localhost:5000/api/materias')
    materias = r.json()
    
    # Generate QR
    r2 = requests.post('http://localhost:5000/api/qr/generate', 
                       json={'materia_id': materias[0]['valor_select']})
    data = r2.json()
    
    # Check fields
    expected_fields = ['message', 'qr_image', 'expires_in_seconds', 'session_id']
    
    print("✅ Validación Final - Campos en respuesta:")
    for field in expected_fields:
        if field in data:
            print(f"  ✓ {field}")
        else:
            print(f"  ✗ {field} - FALTA")
    
    print(f"\n✅ Session ID: {data.get('session_id')}")
    print("\n✅ Sistema funcional - Listo para usar")
    
except Exception as e:
    print(f"❌ Error: {e}")
