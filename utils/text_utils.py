import unicodedata

def normalize_name(name: str) -> str:
    """
    Normaliza un nombre para una comparación tolerante.
    - Convierte a minúsculas.
    - Elimina acentos (tildes).
    - Quita espacios en blanco al inicio y al final.
    """
    if not name:
        return ""
    
    # 1. Descomponer caracteres (ej. "á" se convierte en "a" + "´")
    nfkd_form = unicodedata.normalize('NFKD', name)
    
    # 2. Filtrar los caracteres que no son de espaciado (los acentos)
    only_ascii_bytes = nfkd_form.encode('ASCII', 'ignore')
    
    # 3. Decodificar de nuevo a string, convertir a minúsculas y limpiar espacios
    return only_ascii_bytes.decode('ASCII').lower().strip()
