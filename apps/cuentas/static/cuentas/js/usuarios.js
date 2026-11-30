document.addEventListener("DOMContentLoaded", () => {

    const formularios = document.querySelectorAll(
        ".form-accion"
    );

    const modal = document.getElementById(
        "modal-confirmacion"
    );

    const titulo = document.getElementById(
        "modal-titulo"
    );

    const mensaje = document.getElementById(
        "modal-mensaje"
    );

    const advertencia = document.getElementById(
        "modal-usuario-advertencia"
    );

    const icono = document.getElementById(
        "modal-usuario-icono"
    );

    const botonConfirmar = document.getElementById(
        "modal-confirmar"
    );

    const botonCancelar = document.getElementById(
        "modal-cancelar"
    );

    if (
        !modal ||
        !titulo ||
        !mensaje ||
        !advertencia ||
        !icono ||
        !botonConfirmar ||
        !botonCancelar
    ) {
        return;
    }

    let formularioSeleccionado = null;
    let elementoAnterior = null;

    formularios.forEach(formulario => {

        formulario.addEventListener("submit", evento => {

            evento.preventDefault();

            formularioSeleccionado = formulario;

            elementoAnterior = (
                evento.submitter ||
                document.activeElement
            );

            const accion = formulario.dataset.accion;

            const usuario = formulario.dataset.usuario;

            if (accion === "desactivar") {

                titulo.textContent = "¿Desactivar usuario?";

                mensaje.textContent =
                    `Vas a desactivar la cuenta "${usuario}".`;

                advertencia.textContent =
                    "El usuario perderá el acceso al sistema. " +
                    "Sus datos y su perfil comercial " +
                    "permanecerán almacenados.";

                icono.textContent = "block";

                botonConfirmar.textContent =
                    "Sí, desactivar";

                botonConfirmar.className =
                    "boton boton-peligro";

            } else if (accion === "reactivar") {

                titulo.textContent = "¿Reactivar usuario?";

                mensaje.textContent =
                    `Vas a reactivar la cuenta "${usuario}".`;

                advertencia.textContent =
                    "El usuario recuperará su acceso " +
                    "si cumple las validaciones del sistema.";

                icono.textContent = "restore";

                botonConfirmar.textContent =
                    "Sí, reactivar";

                botonConfirmar.className =
                    "boton boton-primario";

            } else {

                formularioSeleccionado = null;
                return;
            }

            botonConfirmar.disabled = false;

            modal.hidden = false;

            botonCancelar.focus();

        });

    });

    function cerrarModal() {

        modal.hidden = true;

        formularioSeleccionado = null;

        if (elementoAnterior) {

            elementoAnterior.focus();

            elementoAnterior = null;
        }
    }

    botonCancelar.addEventListener(
        "click",
        cerrarModal
    );

    botonConfirmar.addEventListener("click", () => {

        if (formularioSeleccionado) {

            botonConfirmar.disabled = true;

            formularioSeleccionado.submit();
        }

    });

    modal.addEventListener("click", evento => {

        if (evento.target === modal) {

            cerrarModal();
        }

    });

    document.addEventListener("keydown", evento => {

        if (evento.key === "Escape" && !modal.hidden) {

            cerrarModal();
        }

    });

});
