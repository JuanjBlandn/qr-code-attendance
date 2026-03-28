from cryptography.fernet import Fernet

# Este comando genera una clave segura y en el formato correcto
key = Fernet.generate_key()

# La imprimimos en la consola para poder copiarla
print("Tu nueva clave segura es:")
print(key.decode('utf-8'))