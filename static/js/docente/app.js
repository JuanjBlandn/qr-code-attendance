const API_BASE_URL = '/api';

const materiaSelect = document.getElementById('materia-select');
const generateBtn = document.getElementById('generate-btn');
const qrDisplay = document.getElementById('qr-display');
const qrImage = document.getElementById('qr-image');
const statusMessage = document.getElementById('status-message');
const timerText = document.getElementById('timer-text');
const timerProgress = document.getElementById('timer-progress');
const qrStatus = document.getElementById('qr-status');
const exportBtn = document.getElementById('export-btn');

let countdownInterval;
let currentSessionId = null;

const radius = timerProgress.r.baseVal.value;
const circumference = 2 * Math.PI * radius;
timerProgress.style.strokeDasharray = `${circumference} ${circumference}`;
timerProgress.style.strokeDashoffset = circumference;

const connectionStatus = document.createElement('div');
document.body.appendChild(connectionStatus);
connectionStatus.style.position = 'fixed';
connectionStatus.style.top = '10px';
connectionStatus.style.right = '10px';
connectionStatus.style.padding = '8px 12px';
connectionStatus.style.borderRadius = '8px';
connectionStatus.style.color = 'white';
connectionStatus.style.fontWeight = 'bold';
connectionStatus.style.zIndex = '100';

function setupEventSource() {
    const eventSource = new EventSource("/api/stream");
    eventSource.onopen = function() {
        console.log("✅ Conexión al stream de notificaciones establecida.");
        connectionStatus.textContent = "● Conectado";
        connectionStatus.style.backgroundColor = '#22c55e';
    };
    eventSource.addEventListener('new_attendance', function(event) {
        const data = JSON.parse(event.data);
        showFloatingBubble(data.studentName);
    });
    eventSource.onerror = function(err) {
        console.error("❌ La conexión al stream falló o se cerró. Intentando reconectar...");
        connectionStatus.textContent = "● Reconectando...";
        connectionStatus.style.backgroundColor = '#f97316';
    };
}

document.addEventListener('DOMContentLoaded', async () => {
    try {
        generateBtn.disabled = true;
        const response = await fetch(`${API_BASE_URL}/materias`);
        if (!response.ok) throw new Error('No se pudieron cargar las materias.');
        
        const materias = await response.json();
        
        materiaSelect.innerHTML = '<option value="" disabled selected> -- Elija una materia -- </option>';
        materias.forEach(materia => {
            const option = document.createElement('option');
           
            option.value = materia.valor_select; 
            option.textContent = materia.nombre;

            materiaSelect.appendChild(option);
        });
        generateBtn.disabled = false;
    } catch (error) {
        materiaSelect.innerHTML = '<option>Error al cargar</option>';
        statusMessage.textContent = error.message;
    }
    setupEventSource();
});

generateBtn.addEventListener('click', async () => {
    const selectedMateria = materiaSelect.value;
    if (!selectedMateria) {
        statusMessage.textContent = 'Por favor, seleccione una materia.';
        return;
    }
    generateBtn.disabled = true;
    generateBtn.textContent = 'Generando...';
    statusMessage.textContent = '';
    qrDisplay.classList.add('hidden');
    exportBtn.classList.add('hidden');
    try {
        const response = await fetch(`${API_BASE_URL}/qr/generate`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ materia_id: selectedMateria })
        });
        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.error || 'Ocurrió un error en el servidor.');
        }
        // Guardar el session_id para la descarga posterior
        currentSessionId = data.session_id;
        qrImage.src = data.qr_image;
        qrImage.classList.remove('opacity-20');
        qrDisplay.classList.remove('hidden');
        startTimer(data.expires_in_seconds);
    } catch (error) {
        statusMessage.textContent = error.message;
    } finally {
        generateBtn.disabled = false;
        generateBtn.textContent = 'Generar Nuevo Código QR';
    }
});

function startTimer(duration) {
    clearInterval(countdownInterval);
    let timeLeft = duration;
    const updateDisplay = () => {
        timerText.textContent = timeLeft;
        const progress = timeLeft / duration;
        const offset = circumference * (1 - progress);
        timerProgress.style.strokeDashoffset = offset;
        if (timeLeft > 0) {
            qrStatus.textContent = `Válido por ${timeLeft} segundos.`;
            qrStatus.className = 'text-sm text-center font-medium text-green-600';
            exportBtn.classList.add('hidden');
        } else {
            clearInterval(countdownInterval);
            qrImage.classList.add('opacity-20');
            timerText.textContent = '0';
            qrStatus.textContent = 'Este código QR ha expirado.';
            qrStatus.className = 'text-sm text-center font-medium text-red-500';
            // Mostrar botón de descarga cuando el QR expira
            exportBtn.classList.remove('hidden');
        }
        timeLeft--;
    };
    updateDisplay();
    countdownInterval = setInterval(updateDisplay, 1000);
}

function downloadReport() {
    if (!currentSessionId) {
        alert('Error: No hay sesión establecida. Genera un nuevo QR.');
        return;
    }
    
    exportBtn.disabled = true;
    exportBtn.innerHTML = '<span>Descargando...</span>';
    
    const url = `${API_BASE_URL}/asistencia/exportar/${currentSessionId}`;
    
    fetch(url)
        .then(response => {
            if (!response.ok) {
                throw new Error(`Error ${response.status}: No se pudo descargar el reporte`);
            }
            return response.blob();
        })
        .then(blob => {
            // Crear un URL temporal para descargar el archivo
            const downloadUrl = window.URL.createObjectURL(blob);
            const link = document.createElement('a');
            link.href = downloadUrl;
            
            // Obtener nombre del archivo desde header o generar uno por defecto
            const filename = `Asistencia_${currentSessionId}_${new Date().toISOString().split('T')[0]}.xlsx`;
            link.download = filename;
            
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
            window.URL.revokeObjectURL(downloadUrl);
            
            exportBtn.disabled = false;
            exportBtn.innerHTML = '<svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" viewBox="0 0 20 20" fill="currentColor"><path fill-rule="evenodd" d="M3 17a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1zm3.293-7.707a1 1 0 011.414 0L9 10.586V3a1 1 0 112 0v7.586l1.293-1.293a1 1 0 111.414 1.414l-3 3a1 1 0 01-1.414 0l-3-3a1 1 0 010-1.414z" clip-rule="evenodd" /></svg><span>Descargar Reporte (.xlsx)</span>';
        })
        .catch(error => {
            alert(`Error al descargar: ${error.message}`);
            exportBtn.disabled = false;
            exportBtn.innerHTML = '<svg xmlns="http://www.w3.org/2000/svg" class="h-5 w-5" viewBox="0 0 20 20" fill="currentColor"><path fill-rule="evenodd" d="M3 17a1 1 0 011-1h12a1 1 0 110 2H4a1 1 0 01-1-1zm3.293-7.707a1 1 0 011.414 0L9 10.586V3a1 1 0 112 0v7.586l1.293-1.293a1 1 0 111.414 1.414l-3 3a1 1 0 01-1.414 0l-3-3a1 1 0 010-1.414z" clip-rule="evenodd" /></svg><span>Descargar Reporte (.xlsx)</span>';
        });
}

// Event listener para el botón de descarga
exportBtn.addEventListener('click', downloadReport);

function showFloatingBubble(studentName) {
    const container = document.getElementById('notification-container');
    if (!container) return;
    const bubble = document.createElement('div');
    bubble.className = 'notification-bubble';
    bubble.innerHTML = `
        <svg class="icon" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" fill="currentColor">
            <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
        </svg>
        <span><strong>${studentName}</strong> ha registrado su asistencia.</span>
    `;
    container.appendChild(bubble);
    setTimeout(() => {
        bubble.remove();
    }, 5000);
}