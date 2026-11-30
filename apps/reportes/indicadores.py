INDICADORES = {
    "Inmuebles": [
        ("total_inmuebles", "Total de inmuebles activos"),
        ("inmuebles_tipo", "Inmuebles por tipo"),
        ("total_pisos", "Total de pisos"),
        ("total_casas", "Total de casas"),
        ("total_villas", "Total de villas"),
        ("total_locales", "Total de locales"),
        ("inmuebles_venta", "Inmuebles en venta"),
        ("inmuebles_alquiler", "Inmuebles en alquiler"),
        ("inmuebles_zona", "Inmuebles por zona"),
        ("inmuebles_oficina", "Inmuebles por oficina de gestión"),
    ],

    "Propietarios y clientes": [
        ("total_propietarios", "Total de propietarios activos"),
        ("total_clientes", "Total de clientes activos"),
        ("inmuebles_propietario", "Inmuebles por propietario"),
        ("top_propietarios", "Ranking de propietarios por inmuebles"),
        ("visitas_cliente", "Visitas por cliente"),
        ("top_clientes", "Ranking de clientes por visitas"),
    ],

    "Usuarios": [
        ("total_usuarios", "Total de usuarios activos"),
        ("usuarios_rol", "Usuarios por rol"),
        ("total_administradores", "Total de administradores"),
        ("total_vendedores", "Total de vendedores"),
        ("total_usuarios_cliente", "Total de usuarios Cliente"),
    ],

    "Visitas": [
        ("total_visitas", "Total de visitas programadas"),
        ("visitas_periodo", "Visitas por periodo"),
        ("visitas_inmueble", "Visitas por inmueble"),
        ("visitas_zona", "Visitas por zona"),
        ("top_inmuebles", "Ranking de inmuebles por visitas"),
        ("visitas_pendientes", "Total de solicitudes pendientes"),
        ("visitas_confirmadas", "Total de visitas confirmadas"),
        ("visitas_realizadas", "Total de visitas realizadas"),
        ("visitas_canceladas", "Total de visitas canceladas"),
        ("visitas_estado", "Distribución de visitas por estado"),
    ],

    "Ofertas y precios": [
        ("ofertas_venta", "Total de ofertas de venta"),
        ("ofertas_alquiler", "Total de ofertas de alquiler"),
        ("promedio_venta", "Precio promedio de venta"),
        ("promedio_alquiler", "Precio promedio de alquiler"),
        ("precios_extremos", "Precio mínimo y máximo por modalidad"),
        ("precios_tipo", "Precio promedio por tipo y modalidad"),
        ("precios_zona", "Precio promedio por zona y modalidad"),
        ("top_precios", "Inmuebles con mayores precios de oferta"),
        ("menores_precios", "Inmuebles con menores precios de oferta"),
    ],
}


OPCIONES_INDICADORES = [
    (grupo, opciones)
    for grupo, opciones in INDICADORES.items()
]


TITULOS_INDICADORES = {
    clave: titulo
    for opciones in INDICADORES.values()
    for clave, titulo in opciones
}

