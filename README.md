# 🏠 Sistema de Gestión Inmobiliaria

### MVP 1.0 — Proyecto académico de Aplicaciones en Internet

**Universidad Distrital Francisco José de Caldas**  
**Facultad Tecnológica**  
**Tecnología en Sistematización de Datos**

![Python](https://img.shields.io/badge/Python-3.14-blue?logo=python)
![Django](https://img.shields.io/badge/Django-6.1.3-darkgreen?logo=django)
![MariaDB](https://img.shields.io/badge/MariaDB-11.8.6-brown?logo=mariadb)
![JavaScript](https://img.shields.io/badge/JavaScript-Frontend-yellow?logo=javascript)
![ReportLab](https://img.shields.io/badge/ReportLab-PDF-red)
![Pillow](https://img.shields.io/badge/Pillow-Imagenes-blue)
![Version](https://img.shields.io/badge/Version-MVP%201.0-blue)
![Estado](https://img.shields.io/badge/Estado-MVP%20completado-brightgreen)

**Repositorio:** [Juanchi-Reyes/Agencia-inmobiliaria](https://github.com/Juanchi-Reyes/Agencia-inmobiliaria)

**Última actualización:** 1 de diciembre de 2026.

---

## 📑 Tabla de contenido

1. [Descripción del proyecto](#1-descripción-del-proyecto)
2. [Objetivos](#2-objetivos)
3. [Tecnologías utilizadas](#3-tecnologías-utilizadas)
4. [Arquitectura del sistema](#4-arquitectura-del-sistema)
5. [Estructura del proyecto](#5-estructura-del-proyecto)
6. [Base de datos](#6-base-de-datos)
7. [Roles y permisos](#7-roles-y-permisos)
8. [Módulos implementados](#8-módulos-implementados)
9. [Estado funcional del MVP](#9-estado-funcional-del-mvp)
10. [Instalación y configuración](#10-instalación-y-configuración)
11. [Ejecución y actualización del sistema](#11-ejecución-y-actualización-del-sistema)
12. [Pruebas y validaciones](#12-pruebas-y-validaciones)
13. [Reglas de desarrollo y seguridad](#13-reglas-de-desarrollo-y-seguridad)
14. [Almacenamiento y respaldos](#14-almacenamiento-y-respaldos)
15. [Equipo de desarrollo](#15-equipo-de-desarrollo)
16. [Estado general y proyección](#16-estado-general-y-proyección)

---

## 1. Descripción del proyecto

El **Sistema de Gestión Inmobiliaria** es una aplicación web desarrollada con Python, Django y MariaDB, cuyo propósito es centralizar y automatizar los procesos administrativos y comerciales de una agencia inmobiliaria.

El sistema permite gestionar información relacionada con inmuebles, propietarios, clientes, usuarios, ofertas comerciales, oficinas, zonas, visitas, fotografías y reportes estadísticos.

La plataforma dispone de un catálogo público de propiedades, un portal para clientes registrados y paneles de administración diferenciados según los roles y permisos de cada usuario.

### Perfiles principales

- **Administrador:** responsable de la administración general del sistema, usuarios, catálogos, reportes y recuperación de registros.
- **Vendedor:** responsable de la gestión comercial de propiedades, propietarios, clientes, ofertas, fotografías y visitas.
- **Cliente:** usuario que consulta propiedades, realiza búsquedas avanzadas, solicita visitas, descarga fichas PDF y administra su información personal.

Los visitantes no autenticados también pueden consultar el catálogo público de inmuebles y sus fotografías.

### Problema que busca resolver

Una agencia inmobiliaria necesita mantener organizada y actualizada la información de sus propiedades, propietarios, clientes y operaciones comerciales.

Cuando estos procesos se realizan manualmente o mediante herramientas independientes, pueden presentarse dificultades como:

- Duplicidad y desorganización de registros.
- Falta de centralización de información.
- Dificultad para consultar propiedades disponibles.
- Problemas de coordinación y seguimiento de visitas.
- Pérdida de información histórica.
- Ausencia de controles diferenciados según el personal.
- Dificultad para generar estadísticas comerciales.
- Falta de documentación de las visitas programadas.

La aplicación integra estas actividades en una única plataforma web, facilitando la gestión, consulta y seguimiento de la información inmobiliaria.

### Alcance del MVP

El proyecto constituye un **Producto Mínimo Viable (MVP)** de carácter académico, con los módulos funcionales establecidos durante el desarrollo.

El sistema permite demostrar conocimientos relacionados con:

- Desarrollo de aplicaciones web.
- Programación orientada a objetos.
- Arquitectura de software.
- Bases de datos relacionales.
- Operaciones CRUD con eliminación lógica.
- Autenticación y autorización.
- Gestión de archivos multimedia.
- Generación de documentos PDF.
- Consultas dinámicas y estadísticas.
- Validación de datos y pruebas de software.

No contempla dentro del alcance actual pagos electrónicos, transacciones bancarias, firma digital de contratos ni formalización jurídica de compraventas o arrendamientos.

---

## 2. Objetivos

### 2.1. Objetivo general

Desarrollar un sistema de información web para una agencia inmobiliaria, utilizando Django y MariaDB, que permita centralizar y automatizar la gestión de inmuebles, propietarios, clientes, usuarios, ofertas comerciales y visitas, mediante funcionalidades diferenciadas por roles de usuario.

### 2.2. Objetivos específicos

1. Diseñar e implementar una base de datos relacional que garantice la integridad y consistencia de la información administrativa y comercial.

2. Implementar mecanismos de autenticación y autorización mediante los roles Administrador, Vendedor y Cliente.

3. Desarrollar módulos de registro, consulta, actualización y eliminación lógica de las principales entidades del sistema.

4. Implementar un centro administrativo de recuperación de registros desactivados.

5. Desarrollar un catálogo inmobiliario público con filtros avanzados, ordenamiento y paginación.

6. Implementar un portal de clientes que permita solicitar, consultar y cancelar visitas autorizadas.

7. Generar automáticamente fichas PDF asociadas a las visitas confirmadas.

8. Desarrollar un módulo parametrizable de reportes y estadísticas con exportación a PDF.

9. Incorporar almacenamiento y gestión de fotografías de inmuebles.

10. Permitir que los usuarios administren sus datos personales y contraseñas.

11. Diseñar una interfaz web responsiva, consistente y diferenciada por roles.

12. Aplicar validaciones, restricciones de integridad y pruebas que favorezcan la calidad del sistema.

---

## 3. Tecnologías utilizadas

### 3.1. Backend

| Tecnología | Versión / Descripción |
|---|---|
| Python | 3.14.4 |
| Django | 6.1.3 |
| Django ORM | Consultas y manipulación de datos |
| Django Authentication | Autenticación, sesiones y permisos |
| Django Forms | Formularios y validación de entradas |
| Django Templates | Generación dinámica de interfaces |
| ReportLab | 5.1.2 — Generación de documentos PDF |
| Pillow | 13.0.0 — Procesamiento de imágenes |
| python-dotenv | 1.2.4 — Variables de entorno |
| mysqlclient | 2.3.0 — Conexión con MariaDB |

Las versiones de las dependencias de Python se encuentran definidas en `requirements.txt`.

### 3.2. Frontend

| Tecnología | Descripción |
|---|---|
| HTML5 | Estructura de las páginas |
| CSS3 | Diseño visual y responsivo |
| JavaScript | Interactividad del lado del cliente |
| Google Material Symbols | Iconografía |
| Django Template Language | Integración de datos del backend en HTML |

El sistema utiliza un único archivo CSS externo principal.

No requiere Node.js ni un framework JavaScript adicional para su funcionamiento.

### 3.3. Base de datos

| Tecnología | Descripción |
|---|---|
| MariaDB | Sistema gestor de bases de datos relacional |
| SQL | Definición y manipulación de datos |
| InnoDB | Motor de almacenamiento transaccional |
| Django ORM | Acceso a datos desde Python |
| JSON | Almacenamiento estructurado de resultados de reportes |
| MEDIUMBLOB | Almacenamiento binario de fichas PDF de visitas |

El entorno de desarrollo de referencia utiliza **MariaDB 11.8.6**.

### 3.4. Herramientas de desarrollo

- Visual Studio Code.
- Git.
- GitHub.
- Ubuntu Linux.
- Terminal de Linux.
- Entornos virtuales de Python.
- MariaDB como servicio del sistema operativo.
- Django Development Server.

XAMPP/LAMPP fue utilizado durante las etapas iniciales de configuración, pero no constituye un requisito para ejecutar la versión actual.

### 3.5. Entorno de ejecución

| Componente | Configuración habitual |
|---|---|
| Servidor web | Django Development Server |
| Dirección local | 127.0.0.1 |
| Puerto web | 8000 |
| Servidor de base de datos | MariaDB |
| Puerto de base de datos | 3306 |
| Base de datos | inmobiliaria |
| Zona horaria | America/Bogota |
| Moneda comercial | Peso colombiano (COP) |

---

## 4. Arquitectura del sistema

El proyecto utiliza el patrón arquitectónico **MVT (Model-View-Template)** de Django, complementado con una capa de servicios para organizar la lógica de negocio.

### 4.1. Model — Modelo

Representa las entidades y relaciones de la base de datos.

Sus responsabilidades incluyen:

- Representación de registros.
- Definición de relaciones.
- Consultas mediante el ORM.
- Persistencia de información.
- Gestión de estados de activación.

### 4.2. View — Vista

Procesa las solicitudes HTTP realizadas por los usuarios.

Sus responsabilidades incluyen:

- Recepción de solicitudes GET y POST.
- Comprobación de autenticación.
- Validación de roles y permisos.
- Procesamiento de formularios.
- Invocación de servicios.
- Generación de respuestas HTML y archivos.

### 4.3. Template — Plantilla

Representa la interfaz presentada al usuario.

Utiliza Django Template Language para mostrar información dinámica, formularios, mensajes, tablas, galerías y paneles administrativos.

### 4.4. Forms — Formularios

Centralizan la recepción y validación de información introducida por los usuarios.

Permiten validar:

- Campos obligatorios.
- Formatos de datos.
- Rangos numéricos.
- Contraseñas.
- Fechas.
- Teléfonos.
- Relaciones entre entidades.
- Parámetros de búsqueda.
- Archivos cargados.

### 4.5. Services — Servicios

Contienen las operaciones y reglas de negocio del sistema.

Sus objetivos son:

- Separar responsabilidades.
- Evitar duplicación de código.
- Organizar operaciones complejas.
- Centralizar validaciones.
- Gestionar transacciones.
- Facilitar el mantenimiento.

### 4.6. Aplicaciones Django

| Aplicación | Responsabilidad |
|---|---|
| `cuentas` | Usuarios, autenticación, roles, perfiles y recuperación de registros |
| `inmuebles` | Gestión inmobiliaria, ofertas, clientes, propietarios, ubicaciones, visitas e imágenes |
| `reportes` | Generación, almacenamiento y consulta de reportes estadísticos |

### 4.7. Flujo arquitectónico

```mermaid
flowchart TD
    A[Usuario] --> B[Navegador web]
    B --> C[URL Routing]
    C --> D[Vistas Django]
    D --> E[Formularios y validaciones]
    E --> F[Servicios de negocio]
    D --> F
    F --> G[Modelos Django ORM]
    G --> H[(MariaDB)]
    F --> I[Almacenamiento multimedia]
    F --> J[Generación de PDF]
    D --> K[Templates HTML]
    K --> B
    J --> B
    I --> B
```

### 4.8. Integración de tecnologías

El sistema utiliza solicitudes HTTP tradicionales para sus operaciones principales.

JavaScript complementa la interacción mediante:

- Formularios dinámicos.
- Confirmación de operaciones.
- Visualización de contraseñas.
- Selección de fotografías.
- Navegación de galerías.
- Interacción con componentes visuales.

La lógica de negocio y las validaciones definitivas se ejecutan en el backend.

---

## 5. Estructura del proyecto

```text
Agencia-inmobiliaria/
│
├── apps/
│   │
│   ├── cuentas/
│   │   ├── management/
│   │   │   └── commands/
│   │   │       └── crear_roles.py
│   │   ├── migrations/
│   │   ├── static/
│   │   │   ├── css/
│   │   │   │   └── styles.css
│   │   │   └── cuentas/
│   │   │       └── js/
│   │   ├── templates/
│   │   │   └── cuentas/
│   │   │       ├── componentes/
│   │   │       ├── desactivados/
│   │   │       ├── perfil/
│   │   │       ├── recuperacion/
│   │   │       └── usuarios/
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   ├── forms.py
│   │   ├── roles.py
│   │   ├── decorators.py
│   │   ├── servicios.py
│   │   ├── validaciones.py
│   │   ├── desactivados_services.py
│   │   ├── recuperacion_services.py
│   │   └── tests.py
│   │
│   ├── inmuebles/
│   │   ├── management/
│   │   │   └── commands/
│   │   │       └── generar_fichas_visitas.py
│   │   ├── migrations/
│   │   ├── templates/
│   │   │   └── inmuebles/
│   │   │       ├── atributos/
│   │   │       ├── clientes/
│   │   │       ├── gestion/
│   │   │       ├── imagenes/
│   │   │       ├── ofertas/
│   │   │       ├── propietarios/
│   │   │       ├── ubicaciones/
│   │   │       └── visitas/
│   │   ├── templatetags/
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── urls.py
│   │   ├── forms.py
│   │   ├── services.py
│   │   ├── soft_delete.py
│   │   ├── atributos_services.py
│   │   ├── busqueda_services.py
│   │   ├── clientes_services.py
│   │   ├── fichas_visitas_services.py
│   │   ├── imagenes_services.py
│   │   ├── ofertas_services.py
│   │   ├── propietarios_services.py
│   │   ├── ubicaciones_services.py
│   │   ├── visitas_services.py
│   │   └── tests.py
│   │
│   └── reportes/
│       ├── migrations/
│       ├── templates/
│       │   └── reportes/
│       ├── models.py
│       ├── views.py
│       ├── urls.py
│       ├── forms.py
│       ├── indicadores.py
│       ├── services.py
│       ├── pdf_services.py
│       └── tests.py
│
├── config/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── db_esquema/
│   ├── schema.sql
│   ├── post_migracion.sql
│   ├── datos_prueba.sql
│   ├── actualizacion_001_eliminacion_logica.sql
│   ├── actualizacion_002_eliminacion_logica_ofertas.sql
│   ├── actualizacion_003_eliminacion_logica_propietarios.sql
│   ├── actualizacion_004_eliminacion_logica_clientes.sql
│   ├── actualizacion_005_eliminacion_logica_visitas.sql
│   ├── actualizacion_006_eliminacion_logica_atributos.sql
│   ├── actualizacion_007_eliminacion_logica_ubicaciones.sql
│   ├── actualizacion_008_estados_visitas.sql
│   ├── actualizacion_009_fichas_visitas.sql
│   └── actualizacion_010_imagenes_inmuebles.sql
│
├── Mockups Inmoviliaria/
├── GUIA_INSTALACION_AGENCIA_INMOBILIARIA.md
├── manage.py
├── requirements.txt
├── .gitignore
└── README.md
```

> La estructura anterior representa los principales componentes del repositorio. Se omiten algunos archivos auxiliares para facilitar su lectura.

### 5.1. Responsabilidad de los principales servicios

| Archivo | Responsabilidad |
|---|---|
| `soft_delete.py` | Implementación reutilizable de eliminación lógica |
| `services.py` | Operaciones generales de negocio |
| `ofertas_services.py` | Gestión de ofertas comerciales |
| `propietarios_services.py` | Gestión de propietarios |
| `clientes_services.py` | Gestión de clientes y vinculación de cuentas |
| `atributos_services.py` | Características y estancias |
| `ubicaciones_services.py` | Gestión de oficinas y zonas |
| `visitas_services.py` | Solicitudes y estados de visitas |
| `busqueda_services.py` | Consultas y filtros avanzados |
| `imagenes_services.py` | Validación, almacenamiento y gestión de fotografías |
| `fichas_visitas_services.py` | Generación de fichas PDF |
| `desactivados_services.py` | Consulta y recuperación de registros |
| `recuperacion_services.py` | Recuperación académica de contraseñas |
| `indicadores.py` | Definición de indicadores estadísticos |
| `pdf_services.py` | Generación de reportes PDF |

---

## 6. Base de datos

La base de datos principal se denomina:

```sql
inmobiliaria
```

Utiliza un modelo relacional, claves primarias, claves foráneas, restricciones de integridad y tablas especializadas para los diferentes tipos de inmuebles.

### 6.1. Tablas del esquema inmobiliario

El archivo `db_esquema/schema.sql` contiene 18 tablas comerciales administradas mediante SQL.

| N.º | Tabla | Descripción |
|---:|---|---|
| 1 | `oficina` | Oficinas de la inmobiliaria |
| 2 | `zona` | Zonas geográficas |
| 3 | `propietario` | Propietarios registrados |
| 4 | `cliente` | Perfiles comerciales de clientes |
| 5 | `inmueble` | Información general de propiedades |
| 6 | `oferta` | Modalidades comerciales y precios |
| 7 | `vivienda` | Clasificación de inmuebles residenciales |
| 8 | `piso` | Información específica de pisos |
| 9 | `casa` | Información específica de casas |
| 10 | `villa` | Información específica de villas |
| 11 | `local` | Información específica de locales comerciales |
| 12 | `estancia` | Catálogo de estancias |
| 13 | `vivienda_estancia` | Estancias asignadas a viviendas |
| 14 | `caracteristica` | Catálogo de características |
| 15 | `inmueble_caracteristica` | Características asignadas a inmuebles |
| 16 | `visita` | Solicitudes y visitas comerciales |
| 17 | `visita_ficha` | Documentos PDF asociados a visitas |
| 18 | `inmueble_imagen` | Rutas y metadatos de fotografías |

### 6.2. Tablas administradas mediante Django

Además del esquema anterior, Django administra sus propias tablas mediante migraciones.

Entre ellas:

- `cuentas_usuario`.
- `reporte`.
- Grupos.
- Permisos.
- Sesiones.
- Tipos de contenido.
- Relaciones entre usuarios, grupos y permisos.
- Historial de migraciones.
- Registros de administración de Django.

Por lo tanto, las 18 tablas de `schema.sql` no representan la totalidad de las tablas de la base de datos final.

### 6.3. Relaciones principales

```mermaid
erDiagram
    PROPIETARIO ||--o{ INMUEBLE : posee
    OFICINA ||--o{ INMUEBLE : gestiona
    ZONA o|--o{ INMUEBLE : ubica
    INMUEBLE ||--o{ OFERTA : dispone
    INMUEBLE ||--o{ VISITA : recibe
    CLIENTE ||--o{ VISITA : solicita
    CUENTAS_USUARIO o|--o| CLIENTE : vincula
    INMUEBLE ||--o{ INMUEBLE_IMAGEN : contiene
    VISITA ||--o| VISITA_FICHA : genera
    INMUEBLE ||--o{ INMUEBLE_CARACTERISTICA : posee
    CARACTERISTICA ||--o{ INMUEBLE_CARACTERISTICA : clasifica
    VIVIENDA ||--o{ VIVIENDA_ESTANCIA : contiene
    ESTANCIA ||--o{ VIVIENDA_ESTANCIA : clasifica
    CUENTAS_USUARIO ||--o{ REPORTE : genera
```

> Diagrama conceptual de las relaciones principales. No sustituye la definición completa del esquema SQL.

### 6.4. Tipos de inmuebles

El sistema contempla cuatro tipos:

| Tipo | Identificador | Descripción |
|---|---|---|
| Piso | `PISO` | Inmueble residencial |
| Casa | `CASA` | Vivienda independiente |
| Villa | `VILLA` | Vivienda con información adicional de parcela y urbanización |
| Local | `LOCAL` | Inmueble destinado a actividades comerciales |

Los tipos especializados conservan sus atributos particulares y su relación con la tabla general `inmueble`.

### 6.5. Ofertas comerciales

Un inmueble puede disponer de:

- Oferta de venta.
- Oferta de alquiler.
- Ambas modalidades simultáneamente.

Cada oferta puede tener un precio establecido o un precio a convenir.

El sistema impide duplicar una misma modalidad para un inmueble.

### 6.6. Integridad referencial

El esquema utiliza:

- Claves primarias.
- Claves foráneas.
- Restricciones `UNIQUE`.
- Restricciones `CHECK`.
- Relaciones uno a uno.
- Relaciones uno a muchos.
- Relaciones muchos a muchos.
- Índices.
- Columnas generadas.
- Transacciones mediante InnoDB.

La tabla `inmueble_imagen` utiliza una columna generada denominada `principal_activa`, cuya restricción de unicidad impide registrar dos fotografías principales activas para un mismo inmueble.

La clave foránea correspondiente utiliza `ON UPDATE RESTRICT` para mantener compatibilidad con la columna generada en MariaDB.

### 6.7. Administración del esquema

Los modelos comerciales utilizan:

```python
class Meta:
    managed = False
```

Django puede consultar y modificar sus registros, pero no administra automáticamente la estructura de estas tablas.

Por esta razón, el proyecto combina dos mecanismos de administración:

| Componente | Mecanismo |
|---|---|
| Tablas inmobiliarias | Scripts SQL |
| Usuarios y autenticación | Migraciones Django |
| Reportes | Migraciones Django |
| Relación Usuario-Cliente | Script de posmigración |

### 6.8. Historial de actualizaciones SQL

| Script | Funcionalidad incorporada |
|---|---|
| 001 | Eliminación lógica de inmuebles |
| 002 | Eliminación lógica de ofertas |
| 003 | Eliminación lógica de propietarios |
| 004 | Eliminación lógica de clientes |
| 005 | Eliminación lógica de visitas |
| 006 | Eliminación lógica de atributos |
| 007 | Eliminación lógica de oficinas y zonas |
| 008 | Estados comerciales de visitas |
| 009 | Fichas PDF de visitas |
| 010 | Almacenamiento y gestión de imágenes |

Las modificaciones estructurales de estos diez scripts se encuentran incorporadas en el `schema.sql` actualizado.

Los scripts numerados se conservan para documentar la evolución de la base de datos y actualizar instalaciones anteriores.

> Una instalación nueva no debe ejecutar los diez scripts de actualización después de importar el esquema consolidado.

---

## 7. Roles y permisos

La aplicación utiliza grupos y permisos de Django, complementados con validaciones de roles y reglas de negocio en el backend.

### 7.1. Administrador

Responsable de la administración general del sistema.

Puede:

- Gestionar usuarios y asignar roles.
- Gestionar inmuebles.
- Administrar propietarios y clientes.
- Vincular cuentas con perfiles comerciales.
- Gestionar ofertas.
- Administrar visitas.
- Administrar oficinas y zonas.
- Administrar catálogos de características y estancias.
- Gestionar fotografías.
- Generar reportes estadísticos.
- Consultar y recuperar elementos desactivados.
- Administrar su cuenta personal.

### 7.2. Vendedor

Responsable de la gestión comercial.

Puede:

- Registrar, consultar y editar inmuebles.
- Registrar, consultar y editar propietarios.
- Registrar, consultar y editar clientes.
- Gestionar ofertas comerciales.
- Gestionar características y estancias asignadas.
- Gestionar fotografías.
- Registrar y editar visitas abiertas.
- Confirmar, cancelar y marcar visitas como realizadas.
- Consultar fichas PDF autorizadas.
- Administrar su cuenta personal.

No puede administrar usuarios, roles, oficinas, zonas, reportes ni el centro de elementos desactivados.

Tampoco puede desactivar inmuebles, propietarios, clientes o visitas.

### 7.3. Cliente

Usuario registrado interesado en las propiedades.

Puede:

- Consultar el catálogo.
- Utilizar la búsqueda avanzada.
- Consultar fotografías y galerías.
- Consultar ofertas comerciales.
- Solicitar visitas.
- Consultar sus propias visitas.
- Cancelar visitas propias cuando las reglas de negocio lo permitan.
- Descargar sus fichas PDF disponibles.
- Actualizar sus datos personales.
- Cambiar su contraseña.

### 7.4. Visitante

Usuario no autenticado.

Puede consultar:

- Página de inicio.
- Catálogo inmobiliario.
- Búsqueda avanzada.
- Información pública de los inmuebles.
- Fotografías activas.
- Ofertas comerciales.

Debe registrarse e iniciar sesión para solicitar visitas.

### 7.5. Matriz de permisos

| Funcionalidad | Administrador | Vendedor | Cliente | Visitante |
|---|:---:|:---:|:---:|:---:|
| Consultar catálogo | Sí | Sí | Sí | Sí |
| Búsqueda avanzada | Sí | Sí | Sí | Sí |
| Consultar fotografías | Sí | Sí | Sí | Sí |
| Crear y editar inmuebles | Sí | Sí | No | No |
| Desactivar inmuebles | Sí | No | No | No |
| Gestionar propietarios | Sí | Sí | No | No |
| Desactivar propietarios | Sí | No | No | No |
| Gestionar clientes | Sí | Sí | No | No |
| Desactivar clientes | Sí | No | No | No |
| Vincular cuentas de clientes | Sí | No | No | No |
| Gestionar ofertas | Sí | Sí | No | No |
| Desactivar ofertas | Sí | Sí | No | No |
| Gestionar atributos asignados | Sí | Sí | No | No |
| Administrar catálogos generales | Sí | No | No | No |
| Gestionar fotografías | Sí | Sí | No | No |
| Administrar oficinas y zonas | Sí | No | No | No |
| Registrar visitas | Sí | Sí | Solicitar | No |
| Consultar visitas | Sí | Sí | Propias | No |
| Confirmar visitas | Sí | Sí | No | No |
| Cancelar visitas | Sí | Sí | Propias | No |
| Marcar visitas como realizadas | Sí | Sí | No | No |
| Desactivar visitas | Sí | No | No | No |
| Descargar fichas PDF | Sí | Sí | Propias | No |
| Generar reportes | Sí | No | No | No |
| Gestionar usuarios | Sí | No | No | No |
| Recuperar registros desactivados | Sí | No | No | No |
| Consultar y editar Mi cuenta | Sí | Sí | Sí | No |
| Cambiar contraseña propia | Sí | Sí | Sí | No |
| Modificar rol desde Mi cuenta | No | No | No | No |

Las operaciones se encuentran sujetas a las validaciones de estado, integridad, autorización y disponibilidad correspondientes.

### 7.6. Configuración de permisos Django

Los grupos y permisos se configuran mediante:

```bash
python manage.py crear_roles
```

| Grupo | Permisos generales |
|---|---|
| Administrador | Permisos de usuarios, inmuebles y reportes |
| Vendedor | `view_inmueble`, `add_inmueble`, `change_inmueble` |
| Cliente | `view_inmueble` |

Las operaciones específicas se complementan con validaciones de roles y reglas de negocio.

El permiso denominado `delete_inmueble` se utiliza como autorización para operaciones restringidas de desactivación. No implica necesariamente eliminación física del registro.

---

## 8. Módulos implementados

### 8.1. Autenticación y gestión de sesiones

**Estado: Implementado.**

- Registro público de usuarios.
- Inicio de sesión.
- Cierre de sesión mediante POST.
- Autenticación con Django.
- Almacenamiento de contraseñas mediante hash.
- Redirección automática según el rol.
- Protección de vistas.
- Manejo de sesiones.
- Validación de credenciales.
- Restricción de cuentas desactivadas.

### 8.2. Recuperación de contraseña

**Estado: Implementado para demostración académica.**

El sistema dispone de un mecanismo de recuperación mediante códigos temporales.

Características:

- Código numérico aleatorio de seis dígitos.
- Vigencia de diez minutos.
- Máximo de cinco intentos.
- Espera de sesenta segundos entre solicitudes según la sesión.
- Comprobación del código mediante hash.
- Invalidación del código utilizado.
- Invalidación de solicitudes anteriores ante cambios de correo o contraseña.
- Validación de la nueva contraseña mediante Django.

> **Advertencia de seguridad:** el código se muestra directamente al solicitante en el navegador. Este mecanismo no verifica la identidad real del titular de la cuenta y solamente debe utilizarse en un entorno académico controlado. No es apto para producción.

### 8.3. Gestión de usuarios

**Estado: Implementado.**

- Listado administrativo.
- Creación de usuarios.
- Edición de información.
- Asignación de grupos.
- Desactivación de cuentas.
- Reactivación de cuentas.
- Protección de cuentas administrativas.
- Validación de correos electrónicos.
- Validación y normalización de teléfonos.
- Asociación con perfiles comerciales.

### 8.4. Paneles diferenciados por rol

**Estado: Implementado.**

#### Panel del administrador

Permite acceder a:

- Usuarios.
- Inmuebles.
- Propietarios.
- Clientes.
- Visitas.
- Oficinas.
- Zonas.
- Catálogos de atributos.
- Reportes y estadísticas.
- Elementos desactivados.
- Mi cuenta.

Incluye contadores, tarjetas estandarizadas, iconografía y botones consistentes.

#### Panel del vendedor

Permite acceder a los módulos de gestión comercial, incluyendo inmuebles, propietarios, clientes, visitas y perfil personal.

#### Panel del cliente

Permite acceder al catálogo, consultar información personal, administrar solicitudes de visitas y visualizar un resumen de sus estados.

### 8.5. Catálogo público de inmuebles

**Estado: Implementado.**

- Listado público de propiedades activas.
- Clasificación por tipo.
- Visualización de fotografía principal.
- Información de superficie y ubicación.
- Consulta de precios de venta y alquiler.
- Visualización de ofertas a convenir.
- Detalle individual de propiedades.
- Consulta de características y estancias.
- Galería de fotografías.
- Acceso a solicitud de visitas.

Cuando un inmueble no dispone de fotografías, se conserva su icono representativo.

### 8.6. Búsqueda avanzada de inmuebles

**Estado: Implementado.**

Permite utilizar los siguientes filtros:

- Búsqueda general.
- Referencia.
- Dirección.
- Tipo de inmueble.
- Zona.
- Modalidad comercial.
- Precio mínimo.
- Precio máximo.
- Superficie mínima.
- Superficie máxima.
- Características requeridas.
- Estancias requeridas.
- Tipo de estancia para consultar cantidades.
- Cantidad mínima de estancias.

Los filtros pueden combinarse simultáneamente.

Características técnicas:

- Validación de rangos.
- Consultas dinámicas mediante Django ORM.
- Uso de subconsultas `Exists`.
- Exclusión de registros desactivados.
- Coincidencia de todas las características seleccionadas.
- Coincidencia de modalidad y precio sobre una misma oferta.
- Ordenamiento configurable.
- Paginación de nueve inmuebles por página.
- Conservación de filtros mediante parámetros GET.
- Contador total de resultados.
- Mensajes diferenciados para búsquedas inválidas y sin coincidencias.

El ordenamiento por precio requiere seleccionar una modalidad comercial para evitar comparar precios totales de venta con valores mensuales de alquiler.

### 8.7. Gestión de inmuebles

**Estado: Implementado.**

- Registro de propiedades.
- Consulta administrativa.
- Edición de inmuebles.
- Clasificación por tipo.
- Asociación con propietarios.
- Asociación con oficinas.
- Asociación con zonas.
- Gestión de ofertas.
- Gestión de atributos.
- Gestión de fotografías.
- Desactivación autorizada.
- Recuperación administrativa.

### 8.8. Gestión de ofertas comerciales

**Estado: Implementado.**

- Registro de ofertas de venta.
- Registro de ofertas de alquiler.
- Actualización de precios.
- Configuración de precios a convenir.
- Consulta de ofertas activas.
- Validación de modalidades duplicadas.
- Eliminación lógica.
- Recuperación de ofertas.
- Integración con el catálogo y los reportes.

### 8.9. Gestión de propietarios

**Estado: Implementado.**

- Registro de propietarios.
- Consulta y búsqueda.
- Edición de información.
- Visualización de inmuebles asociados.
- Validación de dependencias.
- Desactivación administrativa.
- Recuperación de registros.

El sistema impide desactivar propietarios cuando existen dependencias activas que requieren conservar su disponibilidad.

### 8.10. Gestión de clientes

**Estado: Implementado.**

- Registro de clientes comerciales.
- Consulta y edición.
- Vinculación con cuentas de usuario.
- Desvinculación administrativa.
- Validación de relaciones uno a uno.
- Sincronización de nombres.
- Gestión de teléfonos.
- Consulta de visitas asociadas.
- Desactivación y recuperación.

Para clientes vinculados, la cuenta de usuario conserva su información de identidad y el perfil comercial almacena el teléfono correspondiente.

Los vendedores no pueden modificar arbitrariamente la identidad de una cuenta vinculada ni administrar su vinculación.

### 8.11. Gestión de oficinas y zonas

**Estado: Implementado.**

- Registro de oficinas.
- Registro de zonas.
- Consulta de información.
- Edición de registros.
- Asociación con inmuebles.
- Validaciones de dependencias.
- Desactivación lógica.
- Recuperación administrativa.

Las operaciones se encuentran restringidas al administrador.

### 8.12. Gestión de características y estancias

**Estado: Implementado.**

- Administración de catálogos generales.
- Registro de características.
- Registro de estancias.
- Asignación de características a inmuebles.
- Asignación de estancias a viviendas.
- Registro de cantidades.
- Edición de asignaciones.
- Desactivación y recuperación.
- Integración con la búsqueda avanzada.
- Integración con fichas PDF de visitas.

### 8.13. Portal del cliente y gestión de visitas

**Estado: Implementado.**

El sistema permite que los clientes soliciten visitas a propiedades con ofertas comerciales activas.

Los administradores y vendedores pueden gestionar las solicitudes y registrar directamente visitas confirmadas.

#### Estados comerciales

| Estado | Descripción |
|---|---|
| `PENDIENTE` | Solicitud esperando confirmación |
| `CONFIRMADA` | Visita aceptada y programada |
| `REALIZADA` | Visita registrada como efectuada |
| `CANCELADA` | Visita cancelada comercialmente |

#### Flujo de estados

```mermaid
stateDiagram-v2
    [*] --> PENDIENTE: Solicitud del cliente
    [*] --> CONFIRMADA: Registro interno
    PENDIENTE --> CONFIRMADA: Confirmar
    PENDIENTE --> CANCELADA: Cancelar
    CONFIRMADA --> REALIZADA: Registrar realización
    CONFIRMADA --> CANCELADA: Cancelar
    REALIZADA --> [*]
    CANCELADA --> [*]
```

#### Reglas de negocio

- No se permiten solicitudes con fechas pasadas.
- Se validan solicitudes duplicadas.
- El cliente solamente consulta sus propias visitas.
- Se verifica la disponibilidad del inmueble.
- Las visitas abiertas pueden editarse según sus restricciones.
- Las visitas realizadas y canceladas conservan su historial.
- La confirmación requiere autorización del personal interno.
- No se permite marcar como realizada una visita futura.
- Las operaciones de modificación requieren solicitudes POST.

La cancelación comercial es independiente de la eliminación lógica.

### 8.14. Generación automática de fichas PDF de visitas

**Estado: Implementado.**

Al confirmar una visita, el sistema genera automáticamente un documento PDF mediante ReportLab.

La ficha incluye:

- Identificador de la visita.
- Nombre del cliente.
- Teléfono del cliente.
- Fecha y hora programadas.
- Fecha de emisión.
- Observaciones.
- Referencia del inmueble.
- Tipo de inmueble.
- Dirección.
- Superficie.
- Zona.
- Descripción.
- Ofertas comerciales activas.
- Características.
- Estancias y cantidades.
- Fotografía principal, cuando se encuentra disponible.

#### Disponibilidad del documento

| Estado | Generación | Descarga |
|---|---|---|
| Pendiente | No | No |
| Confirmada | Automática | Sí |
| Realizada | Conserva la ficha | Sí, si existe |
| Cancelada | Conserva la ficha existente | No |
| Desactivada | Conserva la ficha existente | No |

Las fichas se almacenan directamente en MariaDB mediante un campo `MEDIUMBLOB`.

Cada visita dispone de una única ficha vigente.

Cuando una visita confirmada es reprogramada o editada, su ficha se genera nuevamente con la información actualizada.

La generación y el cambio de estado se realizan dentro de operaciones transaccionales.

El cliente solamente puede visualizar y descargar sus propias fichas autorizadas.

Los administradores y vendedores pueden consultar las fichas disponibles de las visitas que gestionan.

#### Generación de fichas faltantes

Para generar documentos de visitas confirmadas o realizadas que todavía no dispongan de ficha:

```bash
python manage.py generar_fichas_visitas
```

El comando no duplica documentos existentes.

### 8.15. Reportes y estadísticas

**Estado: Implementado.**

El módulo permite al administrador construir informes personalizados mediante la selección de indicadores y parámetros.

Dispone de **40 indicadores estadísticos**, organizados en cinco categorías.

#### Indicadores de inmuebles — 10

1. Total de inmuebles activos.
2. Inmuebles por tipo.
3. Total de pisos.
4. Total de casas.
5. Total de villas.
6. Total de locales.
7. Inmuebles en venta.
8. Inmuebles en alquiler.
9. Inmuebles por zona.
10. Inmuebles por oficina de gestión.

#### Indicadores de propietarios y clientes — 6

11. Total de propietarios activos.
12. Total de clientes activos.
13. Inmuebles por propietario.
14. Ranking de propietarios por inmuebles.
15. Visitas por cliente.
16. Ranking de clientes por visitas.

#### Indicadores de usuarios — 5

17. Total de usuarios activos.
18. Usuarios por rol.
19. Total de administradores.
20. Total de vendedores.
21. Total de usuarios Cliente.

#### Indicadores de visitas — 10

22. Total de visitas programadas.
23. Visitas por periodo.
24. Visitas por inmueble.
25. Visitas por zona.
26. Ranking de inmuebles por visitas.
27. Total de solicitudes pendientes.
28. Total de visitas confirmadas.
29. Total de visitas realizadas.
30. Total de visitas canceladas.
31. Distribución de visitas por estado.

#### Indicadores de ofertas y precios — 9

32. Total de ofertas de venta.
33. Total de ofertas de alquiler.
34. Precio promedio de venta.
35. Precio promedio de alquiler.
36. Precio mínimo y máximo por modalidad.
37. Precio promedio por tipo y modalidad.
38. Precio promedio por zona y modalidad.
39. Inmuebles con mayores precios de oferta.
40. Inmuebles con menores precios de oferta.

#### Parámetros disponibles

- Nombre del reporte.
- Indicadores seleccionados.
- Tipo de inmueble.
- Modalidad comercial.
- Zona.
- Oficina de gestión.
- Propietario.
- Cliente.
- Usuario.
- Nombre de persona.
- Referencia del inmueble.
- Precio mínimo y máximo.
- Periodo semanal.
- Periodo quincenal.
- Periodo mensual.
- Rango personalizado de fechas.
- Agrupación diaria, semanal, quincenal o mensual.
- Ordenamiento ascendente o descendente.
- Rankings Top 5, Top 10 y Top 20.

#### Funcionalidades

- Generación dinámica de consultas.
- Presentación de resultados numéricos.
- Presentación de tablas estadísticas.
- Visualización de gráficas según el indicador.
- Historial de reportes.
- Almacenamiento de parámetros y resultados.
- Generación y descarga de PDF.
- Identificación de reportes con PDF generado o pendiente.
- Desactivación y recuperación de reportes.

Los registros desactivados quedan excluidos de los cálculos correspondientes.

Los indicadores generales de visitas consideran visitas confirmadas y realizadas, mientras que los indicadores específicos por estado contemplan los estados comerciales que correspondan.

Los filtros temporales de visitas utilizan la fecha y hora programadas.

Los reportes guardados conservan los resultados obtenidos al momento de su generación.

### 8.16. Eliminación lógica

**Estado: Implementado.**

El sistema utiliza eliminación lógica en sus principales entidades comerciales.

En lugar de eliminar físicamente un registro mediante `DELETE`, se modifica su estado:

```text
activo = True   → Registro activo
activo = False  → Registro desactivado
```

En las cuentas de usuario se utiliza el campo `is_active` de Django.

#### Ventajas

- Conservación del historial.
- Reducción de pérdida accidental de información.
- Recuperación administrativa.
- Conservación de relaciones existentes.
- Exclusión de registros desactivados de listados ordinarios.
- Validación de dependencias.

La lógica reutilizable se encuentra en:

```text
apps/inmuebles/soft_delete.py
```

Los modelos correspondientes utilizan consultas como:

```python
Modelo.objects.activos()
```

```python
Modelo.objects.desactivados()
```

Las operaciones de desactivación y recuperación respetan las reglas de negocio de cada entidad.

### 8.17. Centro de elementos desactivados

**Estado: Implementado.**

El administrador dispone de un módulo centralizado para consultar y recuperar registros desactivados.

Actualmente contiene 14 categorías:

| N.º | Categoría |
|---:|---|
| 1 | Inmuebles |
| 2 | Fotografías de inmuebles |
| 3 | Ofertas |
| 4 | Propietarios |
| 5 | Clientes |
| 6 | Visitas |
| 7 | Oficinas |
| 8 | Zonas |
| 9 | Características |
| 10 | Estancias |
| 11 | Características asignadas |
| 12 | Estancias asignadas |
| 13 | Usuarios |
| 14 | Reportes |

Incluye:

- Contadores por categoría.
- Búsqueda de registros.
- Consulta detallada.
- Validación de dependencias.
- Reactivación de registros.
- Mensajes explicativos.
- Botones bloqueados cuando la recuperación no es posible.

El centro de recuperación está restringido al administrador.

### 8.18. Mi cuenta — Perfil de usuario

**Estado: Implementado.**

Disponible para Administrador, Vendedor y Cliente.

Funcionalidades:

- Consulta del perfil personal.
- Visualización del rol.
- Visualización del estado de la cuenta.
- Consulta de fecha de registro.
- Consulta del último inicio de sesión.
- Edición de nombre y apellidos.
- Edición del correo electrónico.
- Edición del teléfono.
- Cambio de contraseña.
- Validación de la contraseña actual.
- Conservación de la sesión actual tras cambiar la contraseña.
- Invalidación de sesiones anteriores mediante el hash de autenticación.

No permite modificar el nombre de usuario, rol, grupos, permisos ni estado de activación desde el formulario personal.

#### Almacenamiento del teléfono

| Tipo de usuario | Campo |
|---|---|
| Administrador | `cuentas_usuario.telefono` |
| Vendedor | `cuentas_usuario.telefono` |
| Cliente vinculado | `cliente.telefono` |
| Usuario sin perfil comercial vinculado | `cuentas_usuario.telefono` |

### 8.19. Gestión y almacenamiento de imágenes

**Estado: Implementado.**

El sistema permite que administradores y vendedores gestionen fotografías de las propiedades.

#### Funcionalidades

- Carga individual y múltiple.
- Selección de imagen principal.
- Edición de descripción.
- Sustitución de fotografías.
- Eliminación lógica.
- Recuperación administrativa.
- Visualización en la página de inicio.
- Visualización en el catálogo.
- Galería pública con miniaturas.
- Incorporación de la fotografía principal a las fichas PDF.

#### Especificaciones técnicas

| Propiedad | Restricción |
|---|---|
| Formatos de entrada | JPEG, PNG y WebP estáticos |
| Formato de almacenamiento | JPEG |
| Tamaño máximo por archivo | 10 MiB |
| Tamaño máximo por carga | 40 MiB |
| Dimensiones mínimas | 200 × 200 píxeles |
| Dimensiones máximas de entrada | 6000 × 6000 píxeles |
| Cantidad máxima de píxeles | 20 megapíxeles |
| Dimensiones máximas de salida | 1600 × 1600 píxeles |
| Calidad JPEG | 82 % |
| Fotografías activas por inmueble | 10 |
| Descripción | Máximo 150 caracteres |

El procesamiento se realiza mediante Pillow.

Se comprueba el contenido real del archivo, se corrige su orientación, se conserva su relación de aspecto y se normaliza a JPEG.

Los archivos utilizan nombres generados mediante UUID.

#### Reglas de negocio

- Un inmueble no puede tener dos imágenes principales activas.
- La primera fotografía se convierte automáticamente en principal.
- Al desactivar la fotografía principal, se selecciona otra fotografía activa si existe.
- Al sustituir una fotografía, el registro anterior se desactiva.
- Las fotografías desactivadas conservan su archivo físico.
- No se permite recuperar una fotografía si falta su archivo.
- No se permite superar la capacidad máxima de fotografías activas.
- Las fotografías de inmuebles desactivados no son públicamente accesibles.
- Los inmuebles sin fotografías conservan su representación mediante iconos.

Las fotografías se almacenan físicamente en el servidor y MariaDB conserva sus rutas relativas y metadatos.

### 8.20. Estandarización de interfaz

**Estado: Implementado.**

La aplicación utiliza una identidad visual consistente mediante:

- Tarjetas administrativas.
- Botones primarios y secundarios.
- Iconos Material Symbols.
- Formularios organizados.
- Tablas de gestión.
- Mensajes de éxito y error.
- Controles de confirmación.
- Indicadores de estado.
- Botones bloqueados con mensajes explicativos.
- Diseño responsivo.
- Navegación diferenciada por rol.
- Componentes HTML reutilizables.

Los estilos se encuentran centralizados en:

```text
apps/cuentas/static/css/styles.css
```

---

## 9. Estado funcional del MVP

Los trece apartados establecidos en la hoja de ruta original han sido completados según las validaciones funcionales realizadas durante el desarrollo.

### 9.1. Lista de funcionalidades completadas

- [x] Portal del cliente y solicitud de visitas.
- [x] Gestión de oficinas y zonas.
- [x] Búsqueda avanzada de inmuebles.
- [x] Generación de reportes y estadísticas.
- [x] Estandarización de botones e interfaz.
- [x] Corrección del registro de clientes y usuarios.
- [x] Gestión de inmuebles para vendedores.
- [x] Gestión de visitas para vendedores.
- [x] Permisos y navegación del vendedor.
- [x] Almacenamiento y gestión de imágenes.
- [x] Mi cuenta — Perfil de usuario.
- [x] Eliminación lógica.
- [x] Centro de elementos desactivados.

### 9.2. Funcionalidades adicionales completadas

- [x] Generación automática de fichas PDF de visitas.
- [x] Almacenamiento binario de fichas en MariaDB.
- [x] Incorporación de fotografías a fichas PDF.
- [x] Protección de descargas según roles y propiedad.
- [x] Sincronización de cuentas y perfiles comerciales.
- [x] Validación y normalización de teléfonos.
- [x] Gestión de imágenes mediante eliminación lógica.

### 9.3. Indicadores del alcance funcional

| Componente | Cantidad |
|---|---:|
| Roles principales | 3 |
| Aplicaciones Django | 3 |
| Tablas del esquema inmobiliario SQL | 18 |
| Apartados funcionales completados | 13 de 13 |
| Indicadores estadísticos | 40 |
| Categorías de recuperación | 14 |
| Scripts SQL de actualización | 10 |
| Métodos de prueba automatizada definidos | 44 |
| Fotografías activas máximas por inmueble | 10 |
| Estados comerciales de visitas | 4 |
| Tipos de inmuebles | 4 |
| Modalidades comerciales | 2 |

> El cumplimiento funcional del MVP no equivale a una certificación de seguridad, auditoría de producción o cobertura total de pruebas.

---

## 10. Instalación y configuración

### 10.1. Requisitos previos

- Git.
- Python 3.14 o una versión compatible con las dependencias.
- MariaDB Server.
- pip.
- Entorno virtual de Python.
- Navegador web moderno.
- Herramientas de compilación necesarias para `mysqlclient`.

El entorno de referencia corresponde a Ubuntu Linux.

### 10.2. Clonar el repositorio

```bash
git clone https://github.com/Juanchi-Reyes/Agencia-inmobiliaria.git

cd Agencia-inmobiliaria
```

### 10.3. Instalar dependencias del sistema

En Ubuntu:

```bash
sudo apt update

sudo apt install -y \
    git \
    mariadb-server \
    build-essential \
    pkg-config \
    python3-dev \
    python3-venv \
    libmariadb-dev \
    libmariadb-dev-compat
```

Se debe disponer de una instalación compatible de Python.

Si se utiliza una versión específica de Python, también deben instalarse sus correspondientes archivos de desarrollo y soporte para entornos virtuales.

### 10.4. Crear y activar el entorno virtual

```bash
python3 --version

python3 -m venv .venv

source .venv/bin/activate
```

Si Python 3.14 está instalado mediante un ejecutable independiente:

```bash
python3.14 -m venv .venv
```

El entorno virtual debe recrearse en cada computador. No debe copiarse desde otro equipo.

### 10.5. Instalar las dependencias de Python

```bash
python -m pip install --upgrade pip

python -m pip install -r requirements.txt
```

Verificar:

```bash
python --version

python -m django --version

python -m pip check
```

### 10.6. Iniciar MariaDB

```bash
sudo systemctl enable --now mariadb

sudo systemctl status mariadb --no-pager
```

Comprobar la versión del servidor:

```bash
sudo mariadb -e "SELECT VERSION();"
```

No es necesario iniciar Apache ni XAMPP para ejecutar Django localmente.

### 10.7. Crear la base de datos y el usuario

Ingresar a MariaDB:

```bash
sudo mariadb
```

Ejecutar:

```sql
CREATE DATABASE IF NOT EXISTS inmobiliaria
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

CREATE USER IF NOT EXISTS
'inmobiliaria_user'@'localhost'
IDENTIFIED BY 'CAMBIAR_POR_CONTRASENA_LOCAL';

GRANT ALL PRIVILEGES
ON inmobiliaria.*
TO 'inmobiliaria_user'@'localhost';

FLUSH PRIVILEGES;

EXIT;
```

Sustituir la contraseña de ejemplo por una contraseña propia.

No utilizar credenciales administrativas de MariaDB como cuenta habitual de Django.

### 10.8. Configurar las variables de entorno

Crear o configurar el archivo `.env` en la raíz del proyecto:

```env
DB_NAME=inmobiliaria
DB_USER=inmobiliaria_user
DB_PASSWORD=CAMBIAR_POR_CONTRASENA_LOCAL
DB_HOST=127.0.0.1
DB_PORT=3306
```

Los valores deben coincidir con el usuario y la base de datos creados anteriormente.

El archivo `.env` contiene configuración local y no debe publicarse con credenciales reales.

### 10.9. Importar el esquema inmobiliario

Para una instalación completamente nueva:

```bash
sudo mariadb inmobiliaria \
    < db_esquema/schema.sql
```

Este archivo contiene las 18 tablas comerciales del MVP y las actualizaciones estructurales acumuladas.

No es necesario ejecutar individualmente los scripts numerados del 001 al 010 después de importar el esquema consolidado.

### 10.10. Ejecutar las migraciones de Django

```bash
python manage.py migrate
```

Este comando crea las tablas administradas por Django, incluyendo usuarios, autenticación, sesiones, permisos y reportes.

### 10.11. Ejecutar el script de posmigración

Después de crear las tablas de Django:

```bash
sudo mariadb inmobiliaria \
    < db_esquema/post_migracion.sql
```

Este script agrega la relación entre la tabla `cliente` y la tabla `cuentas_usuario`.

Debe ejecutarse solamente cuando dicha relación todavía no exista.

Se puede comprobar mediante:

```bash
sudo mariadb inmobiliaria \
    -e "SHOW COLUMNS FROM cliente LIKE 'usuario_id';"
```

Si la columna y sus restricciones ya existen correctamente, no debe repetirse el script.

### 10.12. Configurar roles y permisos

```bash
python manage.py crear_roles
```

Resultado esperado:

```text
Roles y permisos configurados correctamente.
```

### 10.13. Crear un superusuario

```bash
python manage.py createsuperuser
```

Completar los datos solicitados.

El superusuario es reconocido como Administrador por la lógica de roles del proyecto.

También permite acceder a la administración interna de Django.

### 10.14. Cargar datos de prueba — Opcional

```bash
sudo mariadb inmobiliaria \
    < db_esquema/datos_prueba.sql
```

Este archivo contiene registros ficticios destinados a la demostración académica.

Debe ejecutarse solamente en una base de datos nueva y sin registros de prueba previamente cargados.

No debe utilizarse para actualizar instalaciones existentes con información que necesite conservarse.

### 10.15. Preparar el almacenamiento multimedia

```bash
mkdir -p \
    ~/.local/share/agencia_inmobiliaria/media/inmuebles

mkdir -p \
    ~/.local/share/agencia_inmobiliaria/media_privada
```

Estas carpetas se utilizan para almacenar fotografías y reportes PDF administrativos.

Deben disponer de permisos de lectura y escritura para el usuario que ejecuta Django.

### 10.16. Generar fichas de visitas existentes

Opcionalmente, después de cargar datos de prueba o restaurar registros antiguos:

```bash
python manage.py generar_fichas_visitas
```

### 10.17. Resumen del orden de instalación

```text
1. Clonar repositorio.
2. Crear entorno virtual.
3. Instalar dependencias.
4. Iniciar MariaDB.
5. Crear base de datos y usuario.
6. Configurar .env.
7. Importar schema.sql.
8. Ejecutar migrate.
9. Ejecutar post_migracion.sql.
10. Ejecutar crear_roles.
11. Crear superusuario.
12. Cargar datos de prueba, si se necesitan.
13. Preparar almacenamiento multimedia.
14. Generar fichas faltantes, si corresponde.
15. Verificar e iniciar Django.
```

> La guía complementaria de instalación se encuentra en `GUIA_INSTALACION_AGENCIA_INMOBILIARIA.md`. Para la versión actual del MVP deben seguirse las cantidades de tablas y actualizaciones indicadas en este README, mientras se actualiza dicha guía.

---

## 11. Ejecución y actualización del sistema

### 11.1. Iniciar una instalación existente

Desde la raíz del proyecto:

```bash
source .venv/bin/activate

sudo systemctl start mariadb

python manage.py check

python manage.py runserver
```

Resultado esperado de la verificación:

```text
System check identified no issues (0 silenced).
```

Acceder desde el navegador:

```text
http://127.0.0.1:8000/
```

### 11.2. Actualizar el proyecto desde GitHub

Antes de descargar cambios:

```bash
git status
```

Si no existen cambios locales pendientes:

```bash
git pull --ff-only

source .venv/bin/activate

python -m pip install -r requirements.txt
```

Si la actualización contiene migraciones de Django:

```bash
python manage.py migrate
```

Si existen cambios en los grupos o permisos:

```bash
python manage.py crear_roles
```

Verificar:

```bash
python manage.py check
```

### 11.3. Actualización de bases de datos anteriores

Las instalaciones existentes deben aplicar únicamente los scripts SQL de actualización que todavía no hayan sido ejecutados.

Por ejemplo, para actualizar una instalación que ya contiene todas las funcionalidades anteriores al módulo de imágenes:

```bash
sudo mariadb inmobiliaria \
    < db_esquema/actualizacion_010_imagenes_inmuebles.sql
```

Si la instalación también carece de las fichas PDF de visitas, deberá aplicar previamente el script 009.

Para versiones más antiguas, se deben identificar los cambios faltantes y aplicar los scripts correspondientes en orden ascendente.

Antes de ejecutar cada actualización se recomienda comprobar la estructura actual y realizar un respaldo.

Los scripts SQL no cuentan con un mecanismo automático de seguimiento equivalente al historial de migraciones de Django.

### Advertencias

En una instalación existente:

- No volver a importar `schema.sql`.
- No repetir `post_migracion.sql` si su modificación ya existe.
- No repetir `datos_prueba.sql`.
- No eliminar la base de datos para actualizar el código.
- No ejecutar indiscriminadamente todos los scripts numerados.
- No copiar el entorno virtual de otro computador.

### 11.4. Rutas principales

| Funcionalidad | Ruta |
|---|---|
| Inicio | `/` |
| Catálogo inmobiliario | `/inmuebles/` |
| Detalle de inmueble | `/inmuebles/<id>/` |
| Registro | `/cuentas/registro/` |
| Inicio de sesión | `/cuentas/login/` |
| Recuperación de contraseña | `/cuentas/recuperar/` |
| Panel principal | `/cuentas/panel/` |
| Panel administrador | `/cuentas/panel/administrador/` |
| Panel vendedor | `/cuentas/panel/vendedor/` |
| Panel cliente | `/cuentas/panel/cliente/` |
| Gestión de usuarios | `/cuentas/usuarios/` |
| Mi cuenta | `/cuentas/mi-cuenta/` |
| Edición del perfil | `/cuentas/mi-cuenta/editar/` |
| Cambio de contraseña | `/cuentas/mi-cuenta/password/` |
| Elementos desactivados | `/cuentas/desactivados/` |
| Gestión de inmuebles | `/inmuebles/gestion/` |
| Registro de inmuebles | `/inmuebles/gestion/crear/` |
| Gestión de propietarios | `/inmuebles/gestion/propietarios/` |
| Gestión de clientes | `/inmuebles/gestion/clientes/` |
| Gestión de oficinas | `/inmuebles/gestion/ubicaciones/oficinas/` |
| Gestión de zonas | `/inmuebles/gestion/ubicaciones/zonas/` |
| Catálogos de atributos | `/inmuebles/gestion/atributos/catalogos/` |
| Gestión de ofertas | `/inmuebles/gestion/<id>/ofertas/` |
| Gestión de imágenes | `/inmuebles/gestion/<id>/imagenes/` |
| Visualización de fotografía | `/inmuebles/imagenes/<id>/archivo/` |
| Gestión de visitas | `/inmuebles/gestion/visitas/` |
| Solicitar visita | `/inmuebles/<id>/solicitar-visita/` |
| Mis visitas | `/inmuebles/mis-visitas/` |
| Visualizar ficha PDF | `/inmuebles/visitas/<id>/pdf/` |
| Descargar ficha PDF | `/inmuebles/visitas/<id>/pdf/descargar/` |
| Historial de reportes | `/reportes/` |
| Generar reporte | `/reportes/generar/` |
| Administración Django | `/admin/` |

Los identificadores `<id>` deben sustituirse por valores correspondientes a registros existentes.

Las rutas administrativas y personales requieren los permisos correspondientes.

### 11.5. Comandos administrativos

| Comando | Funcionalidad |
|---|---|
| `python manage.py check` | Verificar configuración |
| `python manage.py runserver` | Iniciar servidor |
| `python manage.py migrate` | Aplicar migraciones Django |
| `python manage.py showmigrations` | Consultar migraciones |
| `python manage.py crear_roles` | Configurar grupos y permisos |
| `python manage.py createsuperuser` | Crear superusuario |
| `python manage.py generar_fichas_visitas` | Generar fichas PDF faltantes |
| `python manage.py shell` | Abrir consola interactiva Django |
| `python manage.py test` | Ejecutar pruebas automatizadas |

---

## 12. Pruebas y validaciones

El proyecto dispone de pruebas automatizadas y procedimientos de validación funcional realizados durante el desarrollo.

### 12.1. Distribución de pruebas automatizadas

| Aplicación | Métodos de prueba |
|---|---:|
| Cuentas | 15 |
| Inmuebles | 21 |
| Reportes | 8 |
| **Total** | **44** |

Las pruebas abarcan validaciones de formularios, teléfonos, perfiles, búsqueda avanzada, generación de documentos y procesamiento de imágenes.

### 12.2. Ejecutar las pruebas

```bash
python manage.py test \
    apps.cuentas.tests \
    apps.inmuebles.tests \
    apps.reportes.tests
```

También se pueden ejecutar individualmente:

```bash
python manage.py test apps.cuentas.tests
```

```bash
python manage.py test apps.inmuebles.tests
```

```bash
python manage.py test apps.reportes.tests
```

### 12.3. Verificaciones técnicas

```bash
python -m compileall -q apps

python manage.py check

python -m pip check
```

### 12.4. Matriz de pruebas funcionales

| Escenario | Resultado esperado |
|---|---|
| Inicio de sesión con credenciales válidas | Acceso autorizado |
| Inicio de sesión con cuenta desactivada | Acceso rechazado |
| Cliente intenta acceder a gestión administrativa | HTTP 403 |
| Vendedor intenta desactivar un inmueble | HTTP 403 |
| Cliente consulta una visita ajena | HTTP 404 |
| Cliente descarga una ficha PDF ajena | HTTP 404 |
| Usuario modifica datos restringidos desde Mi cuenta | Modificación no autorizada |
| Solicitud POST sin CSRF | HTTP 403 |
| Solicitud GET para operaciones restringidas a POST | HTTP 405 |
| Solicitud de visita duplicada | Operación rechazada |
| Solicitud de visita con fecha pasada | Operación rechazada |
| Confirmación de una visita válida | Ficha PDF generada |
| Error durante generación de ficha | Operación revertida |
| Inmueble desactivado | Excluido del catálogo |
| Fotografía desactivada | HTTP 404 al consultar su archivo |
| Imagen con formato no permitido | Carga rechazada |
| Imagen con contenido inválido | Carga rechazada |
| Carga superior a diez fotografías activas | Operación rechazada |
| Recuperación sin dependencias válidas | Operación bloqueada |

### 12.5. Validación de integridad de imágenes

```sql
SELECT
    id_inmueble,
    COUNT(*) AS imagenes_activas,
    SUM(es_principal) AS principales
FROM inmueble_imagen
WHERE activo = TRUE
GROUP BY id_inmueble
HAVING SUM(es_principal) <> 1
    OR COUNT(*) > 10;
```

La consulta no debería devolver registros en condiciones normales de funcionamiento.

### 12.6. Validación de fichas PDF

```sql
SELECT
    v.id_visita,
    v.estado,
    f.fecha_emision,
    OCTET_LENGTH(f.archivo_pdf) AS bytes_pdf
FROM visita v
LEFT JOIN visita_ficha f
    ON f.id_visita = v.id_visita
ORDER BY v.id_visita;
```

Permite comprobar la existencia y tamaño de los documentos almacenados.

### 12.7. Validaciones de regresión recomendadas

Antes de entregar una nueva versión:

- Ejecutar las pruebas automatizadas.
- Comprobar los tres roles.
- Validar las operaciones administrativas.
- Verificar las solicitudes de visitas.
- Comprobar las descargas PDF.
- Verificar la eliminación lógica.
- Comprobar la recuperación de registros.
- Revisar la disponibilidad de archivos multimedia.
- Validar el funcionamiento de los filtros.
- Comprobar una instalación desde cero.

Las cantidades de pruebas definidas no representan una medición del porcentaje de cobertura del código.

---

## 13. Reglas de desarrollo y seguridad

### 13.1. Separación de responsabilidades

- Los modelos representan entidades.
- Los formularios validan entradas.
- Las vistas procesan solicitudes.
- Los servicios implementan reglas de negocio.
- Las plantillas presentan información.
- JavaScript complementa la interacción.
- CSS administra la presentación visual.

### 13.2. Convenciones de interfaz

- Mantener un único archivo CSS externo principal.
- Evitar estilos en línea.
- Evitar bloques CSS embebidos en templates.
- Utilizar Material Symbols.
- Mantener consistencia de botones.
- Proporcionar mensajes explicativos.
- Conservar confirmaciones para operaciones sensibles.

### 13.3. Medidas de seguridad implementadas

- Hash de contraseñas mediante Django.
- Autenticación de usuarios.
- Grupos y permisos.
- Validaciones de roles.
- Validación de propiedad de registros.
- Protección CSRF.
- Restricciones de métodos HTTP.
- Validación de datos en el backend.
- Uso del ORM.
- Restricciones de integridad de MariaDB.
- Operaciones transaccionales.
- Validación del contenido real de imágenes.
- Descarga controlada de documentos PDF.
- Restricción de acceso a fotografías desactivadas.

### 13.4. Consideraciones para producción

La aplicación fue desarrollada para un entorno académico local.

Antes de realizar un despliegue público se requiere:

- Configurar `DEBUG=False`.
- Configurar `ALLOWED_HOSTS`.
- Administrar `SECRET_KEY` mediante variables de entorno.
- Retirar credenciales reales del repositorio.
- Rotar secretos previamente publicados.
- Utilizar HTTPS.
- Reemplazar la recuperación académica por un mecanismo real y verificado.
- Configurar almacenamiento y permisos de archivos.
- Implementar límites de solicitudes.
- Revisar la configuración de sesiones y cookies.
- Implementar registros de auditoría.
- Realizar pruebas de seguridad.
- Utilizar un servidor de aplicaciones apropiado.

El servidor de desarrollo de Django no debe utilizarse como servidor de producción.

### 13.5. Reglas de base de datos

- Mantener integridad referencial.
- Evitar duplicación de registros.
- Utilizar eliminación lógica cuando corresponda.
- Utilizar transacciones en operaciones relacionadas.
- Documentar modificaciones estructurales.
- Actualizar `schema.sql` junto con los scripts correspondientes.
- Conservar las migraciones de Django.
- Crear respaldos antes de cambios importantes.

### 13.6. Convenciones Git

Se recomienda utilizar commits descriptivos.

Ejemplos:

```bash
git commit -m "feat: implementar gestion de imagenes"
```

```bash
git commit -m "fix: corregir validacion de visitas"
```

```bash
git commit -m "refactor: estandarizar interfaz administrativa"
```

```bash
git commit -m "docs: actualizar documentacion del MVP"
```

Antes de realizar un commit:

```bash
git status

git diff
```

No deben incluirse:

- Entornos virtuales.
- Archivos temporales.
- Caché de Python.
- Credenciales privadas.
- Fotografías cargadas por usuarios.
- Documentos PDF privados.
- Respaldos con información personal.

---

## 14. Almacenamiento y respaldos

### 14.1. Arquitectura de almacenamiento

El sistema utiliza una combinación de almacenamiento relacional y almacenamiento de archivos.

| Información | MariaDB | Sistema de archivos |
|---|---|---|
| Usuarios | Sí | No |
| Clientes y propietarios | Sí | No |
| Inmuebles y ofertas | Sí | No |
| Visitas | Sí | No |
| Parámetros y resultados de reportes | Sí | No |
| PDF de reportes | Ruta y metadatos | Archivo PDF |
| PDF de visitas | Documento binario | No |
| Fotografías | Ruta y metadatos | Archivo JPEG |

### 14.2. Almacenamiento de fotografías

Las fotografías se almacenan en:

```text
~/.local/share/agencia_inmobiliaria/media/
```

Estructura de ejemplo:

```text
media/
└── inmuebles/
    ├── 1/
    │   ├── fotografia_uuid_1.jpg
    │   └── fotografia_uuid_2.jpg
    └── 2/
        └── fotografia_uuid_3.jpg
```

MariaDB almacena rutas relativas, por ejemplo:

```text
inmuebles/1/fotografia_uuid_1.jpg
```

El directorio no se expone directamente mediante un servidor público de archivos.

Django entrega las fotografías mediante una vista que comprueba el estado de la imagen y del inmueble.

### 14.3. Almacenamiento de reportes administrativos

Los reportes PDF se almacenan en:

```text
~/.local/share/agencia_inmobiliaria/media_privada/
```

La tabla `reporte` conserva:

- Nombre del reporte.
- Responsable.
- Fecha de generación.
- Periodo.
- Indicadores.
- Parámetros.
- Resultados.
- Ruta del archivo PDF.
- Fecha de generación del PDF.
- Estado de activación.

### 14.4. Almacenamiento de fichas PDF de visitas

Las fichas se almacenan en:

```text
visita_ficha.archivo_pdf
```

El campo utiliza el tipo SQL `MEDIUMBLOB`.

La relación entre visita y ficha es uno a cero o uno.

Los documentos forman parte directamente de los respaldos de MariaDB.

### 14.5. Respaldo de la base de datos

Para realizar un respaldo:

```bash
mkdir -p ~/respaldos_inmobiliaria

FECHA=$(date +%Y%m%d_%H%M%S)

sudo mariadb-dump \
    --single-transaction \
    --routines \
    --triggers \
    --events \
    --hex-blob \
    inmobiliaria \
    > ~/respaldos_inmobiliaria/inmobiliaria_${FECHA}.sql
```

La opción `--hex-blob` permite representar adecuadamente los datos binarios de las fichas PDF.

### 14.6. Respaldo de fotografías

```bash
tar -czf \
    ~/respaldos_inmobiliaria/imagenes_${FECHA}.tar.gz \
    -C ~/.local/share/agencia_inmobiliaria \
    media
```

### 14.7. Respaldo de reportes administrativos

```bash
tar -czf \
    ~/respaldos_inmobiliaria/reportes_${FECHA}.tar.gz \
    -C ~/.local/share/agencia_inmobiliaria \
    media_privada
```

Para mantener la consistencia entre la base de datos y los archivos, se recomienda detener temporalmente Django y evitar operaciones de escritura durante el respaldo completo.

### 14.8. Respaldo integral

Un respaldo completo debe contener:

```text
respaldos_inmobiliaria/
├── inmobiliaria_FECHA.sql
├── imagenes_FECHA.tar.gz
└── reportes_FECHA.tar.gz
```

Estos archivos deben corresponder al mismo momento de respaldo.

Deben protegerse debido a que pueden contener información personal, credenciales almacenadas mediante hash y documentación comercial.

### 14.9. Restauración multimedia

Después de restaurar la base de datos correspondiente:

```bash
mkdir -p ~/.local/share/agencia_inmobiliaria
```

Restaurar las fotografías:

```bash
tar -xzf imagenes_FECHA.tar.gz \
    -C ~/.local/share/agencia_inmobiliaria
```

Restaurar los reportes:

```bash
tar -xzf reportes_FECHA.tar.gz \
    -C ~/.local/share/agencia_inmobiliaria
```

Sustituir los nombres de ejemplo por los nombres reales de los respaldos.

La restauración de una base de datos completa debe realizarse sobre un destino preparado y después de comprobar su contenido.

No se deben combinar automáticamente un respaldo completo y `schema.sql`, porque ambos pueden contener definiciones de las mismas tablas.

### 14.10. Consideraciones al trabajar desde otro computador

Clonar o actualizar el repositorio permite recuperar:

- Código fuente.
- Templates.
- CSS.
- JavaScript.
- Migraciones.
- Scripts SQL.
- Documentación.

Sin embargo, GitHub no contiene automáticamente los registros comerciales ni los archivos generados durante la ejecución.

Para reproducir exactamente la información existente en otro computador, se requieren:

1. El repositorio actualizado.
2. Una copia de la base de datos.
3. Un respaldo de las fotografías.
4. Un respaldo de los reportes PDF administrativos.
5. Una configuración local compatible de `.env`.

Las fichas PDF de visitas se recuperan junto con la base de datos.

---

## 15. Equipo de desarrollo

Proyecto desarrollado por estudiantes de la **Universidad Distrital Francisco José de Caldas — Facultad Tecnológica**, del programa **Tecnología en Sistematización de Datos**.

| Integrante | Código estudiantil |
|---|---|
| Juan Nicolas Reyes | 20242578031 |
| Sthepanny Nayleth Tonneti | 20241578047 |
| Andres Leonardo Fonseca | 20242578009 |
| Carlos Mauricio Pinilla | 20212578154 |
| Evelyn Tatiana Valencia | 20241578219 |

**Asignatura:** Aplicaciones en Internet.

**Institución:** Universidad Distrital Francisco José de Caldas.

**Facultad:** Facultad Tecnológica.

**Programa:** Tecnología en Sistematización de Datos.

**Año:** 2026.

---

## 16. Estado general y proyección

### 16.1. Estado actual

**MVP 1.0 — Desarrollo funcional completado.**

El Sistema de Gestión Inmobiliaria integra los componentes establecidos en el alcance académico.

La aplicación permite desarrollar un flujo comercial completo, desde la administración de propiedades hasta la solicitud, confirmación y documentación de visitas.

### 16.2. Flujo comercial principal

```mermaid
flowchart TD
    A[Administrador o vendedor registra inmueble]
    A --> B[Registro de ofertas comerciales]
    B --> C[Asignación de características y estancias]
    C --> D[Carga de fotografías]
    D --> E[Publicación en catálogo]
    E --> F[Cliente realiza búsqueda avanzada]
    F --> G[Cliente consulta inmueble]
    G --> H[Cliente solicita visita]
    H --> I{Personal interno confirma}
    I -->|Sí| J[Visita confirmada]
    I -->|Cancela| K[Visita cancelada]
    J --> L[Generación automática de ficha PDF]
    L --> M[Cliente descarga ficha]
    M --> N[Seguimiento de visita]
    N --> O[Visita realizada]
    N --> K
    O --> P[Reportes y estadísticas]
    K --> P
```

### 16.3. Resultado del proyecto

El MVP integra:

- Autenticación y autorización.
- Administración de usuarios.
- Gestión de propiedades.
- Gestión de propietarios y clientes.
- Administración de oficinas y zonas.
- Gestión de ofertas comerciales.
- Gestión de características y estancias.
- Catálogo público.
- Búsqueda avanzada.
- Portal del cliente.
- Gestión de visitas.
- Generación automática de fichas PDF.
- Reportes y estadísticas parametrizables.
- Gestión de fotografías.
- Galerías públicas.
- Eliminación lógica.
- Recuperación administrativa.
- Gestión del perfil personal.
- Interfaces diferenciadas por roles.

### 16.4. Mejoras futuras

Las siguientes funcionalidades representan posibles ampliaciones y no constituyen requisitos pendientes del alcance actual del MVP.

#### Seguridad y autenticación

- Recuperación real de contraseñas mediante correo electrónico.
- Verificación de correo electrónico.
- Autenticación de dos factores.
- Auditoría de operaciones.
- Registro de actividad de usuarios.
- Protección adicional contra abuso de solicitudes.

#### Gestión comercial

- Asignación de vendedores a propiedades y visitas.
- Agenda y calendario comercial.
- Detección global de conflictos de horarios.
- Notificaciones automáticas de visitas.
- Favoritos de inmuebles.
- Historial de interacciones con clientes.
- Gestión de oportunidades comerciales.
- Seguimiento de procesos de venta y alquiler.

#### Gestión documental

- Contratos de arrendamiento.
- Contratos de compraventa.
- Gestión de documentos de propietarios.
- Historial de versiones de documentos.
- Firma electrónica.

#### Reportes y análisis

- Exportación a Excel y CSV.
- Paneles analíticos interactivos.
- Comparación histórica de periodos.
- Indicadores de conversión comercial.
- Reportes programados.

#### Infraestructura

- Despliegue en un servidor de producción.
- Almacenamiento multimedia en la nube.
- Automatización de respaldos.
- Limpieza controlada de archivos huérfanos.
- Integración y despliegue continuos.
- Ampliación de pruebas automatizadas.
- Optimización de consultas.
- API REST para integraciones externas.
- Contenedores Docker.

### 16.5. Limitaciones del MVP

- La recuperación de contraseña es una simulación académica.
- La aplicación está configurada principalmente para ejecución local.
- No implementa pagos ni transacciones bancarias.
- No formaliza contratos comerciales.
- No dispone de una agenda global de vendedores.
- Conserva una única ficha PDF vigente por visita.
- Los documentos históricos no se actualizan automáticamente al modificar un inmueble.
- Los archivos multimedia se almacenan localmente.
- No existe una transacción distribuida entre MariaDB y el sistema de archivos.
- No constituye un sistema certificado para producción.

### 16.6. Conclusión

El Sistema de Gestión Inmobiliaria constituye una solución web funcional que integra procesos administrativos y comerciales mediante una arquitectura organizada y una base de datos relacional.

El desarrollo del MVP permitió aplicar conocimientos relacionados con programación, bases de datos, arquitectura MVT, autenticación, autorización, diseño de interfaces, gestión documental, almacenamiento multimedia y pruebas de software.

La estructura modular del proyecto permite mantener, modificar y ampliar sus funcionalidades en futuras versiones.

---

## 📌 Información del repositorio

| Propiedad | Información |
|---|---|
| Nombre | Agencia-inmobiliaria |
| Tipo | Proyecto académico |
| Versión documentada | MVP 1.0 |
| Estado | Desarrollo funcional completado |
| Arquitectura | Django MVT + Servicios |
| Backend | Python y Django |
| Frontend | HTML, CSS y JavaScript |
| Base de datos | MariaDB |
| Documentos PDF | ReportLab |
| Procesamiento multimedia | Pillow |
| Control de versiones | Git y GitHub |
| Entorno de referencia | Ubuntu Linux |
| Año | 2026 |

**Repositorio oficial:**

https://github.com/Juanchi-Reyes/Agencia-inmobiliaria

---

<p align="center">
    <strong>Universidad Distrital Francisco José de Caldas</strong>
    <br>
    Facultad Tecnológica
    <br>
    Tecnología en Sistematización de Datos
    <br>
    Aplicaciones en Internet — 2026
</p>

<p align="center">
    <strong>🏠 Sistema de Gestión Inmobiliaria — MVP 1.0</strong>
</p>