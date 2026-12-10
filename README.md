
# HoodieCustomWeb

## Descripción del proyecto

HoodieCustomWeb es una aplicación web desarrollada como proyecto académico de Ingeniería de Software para la personalización y venta de hoodies en la ciudad de Bogotá.

La plataforma permite a los usuarios registrarse, seleccionar modelos de prendas, personalizar diseños mediante textos e imágenes, administrar pedidos y realizar pagos utilizando la pasarela Wompi en entorno Sandbox.

---

## Objetivo

Desarrollar una solución web que permita a los clientes diseñar de forma interactiva hoodies personalizados y gestionar el proceso completo de compra desde un entorno digital.

---

## Características principales

- Registro e inicio de sesión de usuarios.
- Catálogo de hoodies.
- Personalización de prendas.
- Vista frontal y posterior del diseño.
- Adición de textos personalizados.
- Selección de colores y tallas.
- Carga de imágenes y logotipos.
- Carrito de compras.
- Gestión de pedidos.
- Cálculo automático de costos de envío.
- Integración con Wompi Sandbox.
- Historial de pedidos del usuario.
- Panel administrativo básico.
- Pruebas automatizadas.

---

## Tecnologías utilizadas

### Backend

- Python 3.11
- Flask
- SQLite

### Frontend

- HTML5
- CSS3
- JavaScript

### Herramientas

- Git
- GitHub
- Visual Studio Code
- Wompi Sandbox

---

## Arquitectura del proyecto

```text
HoodieCustomWeb/
│
├── modelos/
├── scripts/
├── servicios/
├── static/
│   ├── css/
│   ├── js/
│   └── img/
├── templates/
├── tests/
├── vistas/
│
├── .env.example
├── .gitignore
├── app.py
├── requirements.txt
└── README.md
```

---

## Instalación

### 1. Clonar el repositorio

```bash
git clone https://github.com/TableBuild/HoodieCustomWeb.git
```

### 2. Ingresar al proyecto

```bash
cd HoodieCustomWeb
```

### 3. Crear entorno virtual

```bash
python -m venv venv
```

### 4. Activar entorno virtual

Windows (PowerShell):

```powershell
.\venv\Scripts\Activate.ps1
```

Linux/Mac:

```bash
source venv/bin/activate
```

### 5. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 6. Ejecutar aplicación

```bash
python app.py
```

---

## Acceso al sistema

Abrir en el navegador:

```text
http://localhost:5000
```

---

## Pruebas

Ejecutar las pruebas automatizadas:

```bash
python -m unittest discover tests
```

Resultado esperado:

```text
Ran 19 tests

OK
```

---

## Requisitos funcionales implementados

- RF01 Registro de usuarios.
- RF02 Inicio de sesión.
- RF03 Consulta de catálogo.
- RF04 Selección de hoodie.
- RF05 Personalización del diseño.
- RF06 Configuración de colores y tallas.
- RF07 Gestión del carrito.
- RF08 Registro de envío.
- RF09 Procesamiento del pedido.
- RF10 Consulta de pedidos.

---

## Requisitos no funcionales implementados

- Seguridad de autenticación.
- Validación de formularios.
- Integridad de datos.
- Disponibilidad del sistema.
- Mantenibilidad.
- Usabilidad.

---

## Evidencias de implementación

Durante la fase de construcción e implementación se desarrollaron:

- Repositorio GitHub.
- Catálogo de productos.
- Módulo de personalización.
- Carrito de compras.
- Gestión de envío.
- Integración Wompi Sandbox.
- Pruebas automatizadas.
- Base de datos SQLite.

---

## Integrantes

- Mariana González Calderón
- Omar Dario Mesa Gomez

---

## Proyecto académico

**Institución:** Corporación Universitaria Iberoamericana

**Programa:** Ingeniería de Software

**Asignatura:** Proyecto de Software

**Año:** 2026
