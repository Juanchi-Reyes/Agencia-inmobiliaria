document.addEventListener("DOMContentLoaded", () => {

    const galerias = document.querySelectorAll(
        "[data-galeria]"
    );

    galerias.forEach((galeria) => {

        const principal = galeria.querySelector(
            ".galeria-foto-principal"
        );

        const enlacePrincipal = galeria.querySelector(
            ".galeria-foto-enlace"
        );

        const descripcion = galeria.querySelector(
            ".galeria-descripcion"
        );

        const miniaturas = galeria.querySelectorAll(
            ".galeria-miniatura"
        );

        if (!principal || !enlacePrincipal) {
            return;
        }

        miniaturas.forEach((miniatura) => {

            miniatura.addEventListener("click", (evento) => {

                // Conservar la navegación normal
                // al utilizar teclas modificadoras.

                if (
                    evento.ctrlKey ||
                    evento.metaKey ||
                    evento.shiftKey ||
                    evento.altKey
                ) {
                    return;
                }

                evento.preventDefault();

                const ruta = miniatura.href;

                const texto = (
                    miniatura.dataset.descripcion ||
                    "Fotografía del inmueble"
                );

                principal.src = ruta;

                principal.alt = texto;

                enlacePrincipal.href = ruta;

                if (descripcion) {

                    descripcion.textContent = texto;

                }

                miniaturas.forEach((elemento) => {

                    elemento.setAttribute(
                        "aria-current",
                        "false"
                    );

                });

                miniatura.setAttribute(
                    "aria-current",
                    "true"
                );

            });

        });

    });

});