@echo off
REM Script para inicializar BD y arrancar el servidor de asistencia QR

echo.
echo ========================================
echo  Sistema de Asistencia QR - Inicio
echo ========================================
echo.

REM Verificar que estamos en el directorio correcto
if not exist "venv\Scripts\activate.bat" (
    echo ERROR: No se encontro el entorno virtual.
    echo Por favor ejecuta este script desde la carpeta raiz del proyecto.
    pause
    exit /b 1
)

REM Activar entorno virtual
call venv\Scripts\activate.bat

REM Inicializar BD
echo [1/2] Inicializando base de datos...
python scripts/init_db.py
if %ERRORLEVEL% NEQ 0 (
    echo ERROR: No se pudo inicializar la BD.
    pause
    exit /b 1
)

echo.
echo [2/2] Iniciando servidor...
echo.
echo    ========================================
echo    ✓ Servidor iniciado en: http://192.168.0.20:5000
echo    ========================================
echo.
echo    Panel Docente:  http://192.168.0.20:5000/docente
echo    API:            http://192.168.0.20:5000/api
echo.
echo    Desde tu CEULAR:
echo    1. Abre navegador y ve a: http://192.168.0.20:5000
echo    2. Escanea el codigo QR desde el panel docente
echo    3. Ingresa tu nombre completo cuando se pida
echo.
echo    Desde tu LAPTOP (panel docente):
echo    1. Abre navegador y ve a: http://localhost:5000/docente
echo    2. Selecciona una materia y genera QR
echo    3. Compartilo con otros dispositivos
echo.

python main.py
