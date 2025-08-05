document.addEventListener('DOMContentLoaded', function() {
    const cards = document.querySelectorAll('.kanban-card:not([data-estado="cancelado"]):not([data-estado="concluido"])');
    const columns = document.querySelectorAll('.kanban-column');

    let draggedCard = null;

    // Eventos para las tarjetas movibles
    cards.forEach(card => {
        card.addEventListener('dragstart', dragStart);
        card.addEventListener('dragend', dragEnd);

        // Añadir estilo para indicar que no es movible
        const estado = card.getAttribute('data-estado');
        if (estado === 'cancelado' || estado === 'concluido') {
            card.style.opacity = '0.7';
            card.style.cursor = 'not-allowed';
            card.draggable = false;
        }
    });

    // Eventos para las columnas
    columns.forEach(column => {
        column.addEventListener('dragover', dragOver);
        column.addEventListener('dragenter', dragEnter);
        column.addEventListener('dragleave', dragLeave);
        column.addEventListener('drop', drop);
    });

    function dragStart() {
        draggedCard = this;
        setTimeout(() => {
            this.style.opacity = '0.4';
        }, 0);
    }

    function dragEnd() {
        this.style.opacity = '1';
    }

    function dragOver(e) {
        e.preventDefault();
    }

    function dragEnter(e) {
        e.preventDefault();
        // No resaltar columnas si la tarjeta no es movible
        if (draggedCard && !isCardMovable(draggedCard)) {
            return;
        }
        this.style.backgroundColor = 'rgba(0,0,0,0.1)';
    }

   function isCardMovable(card) {
        const estado = card.getAttribute('data-estado');
        return estado !== 'cancelado' && estado !== 'concluido';
    }
    function dragLeave() {
        this.style.backgroundColor = '';
    }

    // Elementos del modal
    const modal = document.getElementById('reprogramarModal');
    const closeModalButtons = document.querySelectorAll('.close-modal');
    const reprogramarForm = document.getElementById('reprogramarForm');
    const fechaReprogramacionInput = document.getElementById('fechaReprogramacion');
    const modalServicioIdInput = document.getElementById('modalServicioId');
    const modalError = document.getElementById('modalError');
    let targetColumnAfterReprogram = null;
    let draggedCardAfterReprogram = null;

    // Mostrar modal al soltar en "Reprogramado"
    function drop() {
        this.style.backgroundColor = '';

        if (draggedCard.parentElement !== this.querySelector('.kanban-cards')) {
            const targetStatus = this.getAttribute('data-estado');

            if (targetStatus === 'reprogramado') {
                // Guardar referencia para después del modal
                targetColumnAfterReprogram = this;
                draggedCardAfterReprogram = draggedCard;
                const cardId = draggedCard.getAttribute('data-servicio-id');

                // Mostrar modal
                modalServicioIdInput.value = cardId;
                // Establecer fecha mínima como hoy
                const today = new Date().toISOString().split('T')[0];
                fechaReprogramacionInput.min = today;
                fechaReprogramacionInput.value = today;
                modal.style.display = 'block';
                modalError.style.display = 'none';
            } else {
                // Para otros estados, proceder normalmente
                updateServiceStatus(draggedCard, this);
            }
        }
    }

    // Cerrar modal
    closeModalButtons.forEach(button => {
        button.addEventListener('click', function() {
            modal.style.display = 'none';
        });
    });

    // Cerrar modal al hacer clic fuera
    window.addEventListener('click', function(event) {
        if (event.target === modal) {
            modal.style.display = 'none';
        }
    });

    // Enviar formulario de reprogramación
    reprogramarForm.addEventListener('submit', function(e) {
        e.preventDefault();

        const servicioId = modalServicioIdInput.value;
        const fechaReprogramacion = fechaReprogramacionInput.value;

        // Validar fecha
        const selectedDate = new Date(fechaReprogramacion);
        const today = new Date();
        today.setHours(0, 0, 0, 0);

        if (selectedDate < today) {
            modalError.textContent = 'La fecha debe ser hoy o en el futuro';
            modalError.style.display = 'block';
            return;
        }

        fetch('/actualizar-estado/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
                'X-CSRFToken': getCookie('csrftoken'),
            },
            body: `servicio_id=${servicioId}&nuevo_estado=reprogramado&fecha_reprogramacion=${fechaReprogramacion}`
        })
        .then(response => {
            if (!response.ok) {
                throw new Error('Error en la respuesta del servidor');
            }
            return response.json();
        })
        .then(data => {
            if (data.success) {
                // Mover la tarjeta después de confirmar
                targetColumnAfterReprogram.querySelector('.kanban-cards').appendChild(draggedCardAfterReprogram);
                modal.style.display = 'none';

                // Actualizar la fecha en la tarjeta
                updateCardDate(draggedCardAfterReprogram, data.fecha_reprogramacion);
            } else {
                throw new Error(data.error || 'Error desconocido');
            }
        })
        .catch(error => {
            modalError.textContent = error.message;
            modalError.style.display = 'block';
            console.error('Error:', error);
        });
    });

    // Función para actualizar el estado del servicio (para otros estados)
    function updateServiceStatus(card, targetColumn) {
        const targetStatus = targetColumn.getAttribute('data-estado');
        const cardId = card.getAttribute('data-servicio-id');

        fetch('/actualizar-estado/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
                'X-CSRFToken': getCookie('csrftoken'),
            },
            body: `servicio_id=${cardId}&nuevo_estado=${targetStatus}`
        })
        .then(response => {
            if (!response.ok) {
                throw new Error('Error en la respuesta del servidor');
            }
            return response.json();
        })
        .then(data => {
            if (data.success) {
                targetColumn.querySelector('.kanban-cards').appendChild(card);

                // Si es reprogramado, actualizar fecha
                if (targetStatus === 'reprogramado' && data.fecha_reprogramacion) {
                    updateCardDate(card, data.fecha_reprogramacion);
                }
            } else {
                throw new Error(data.error || 'Error al actualizar el estado');
            }
        })
        .catch(error => {
            console.error('Error:', error);
            // Aquí podrías mostrar un mensaje de error al usuario
        });
    }

    // Función para actualizar la fecha en la tarjeta
    function updateCardDate(card, dateString) {
        // Buscar si ya existe un elemento de fecha de reprogramación
        let fechaElement = card.querySelector('.fecha-reprogramacion');

        if (!fechaElement) {
            // Si no existe, crear uno nuevo
            fechaElement = document.createElement('p');
            fechaElement.className = 'fecha-reprogramacion';
            card.appendChild(fechaElement);
        }

        fechaElement.innerHTML = `<strong>Reprogramado:</strong> ${formatDate(dateString)}`;
    }

    // Función para formatear fecha
    function formatDate(dateString) {
        if (!dateString) return '';
        const date = new Date(dateString);
        return date.toLocaleDateString('es-ES');
    }

    // Función para obtener el token CSRF
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== '') {
            const cookies = document.cookie.split(';');
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.substring(0, name.length + 1) === (name + '=')) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }
});