
# HoodieCustomWeb

## Descripción del proyecto

HoodieCustomWeb es una aplicación web desarrollada como proyecto académico de Ingeniería de Software para la personalización y venta de hoodies en la ciudad de Bogotá.

La plataforma permite a los usuarios registrarse, seleccionar modelos de prendas, personalizar diseños mediante textos e imágenes en dos dimensiones (2D), administrar pedidos y realizar pagos utilizando la pasarela Wompi en entorno Sandbox.

---

## Objetivo

Desarrollar una solución web que permita a los clientes diseñar de forma interactiva hoodies personalizados, automatizar la captura de las especificaciones de diseño y gestionar el proceso de compra y fabricación desde un entorno digital.

---

## Características principales

- Registro e inicio de sesión de usuarios.
- Catálogo dinámico de hoodies.
- Personalización interactiva de prendas en 2D.
- Vista frontal y posterior del diseño.
- Adición de textos personalizados.
- Selección de colores y tallas.
- Carga de imágenes y logotipos.
- Carrito de compras persistente.
- Gestión de pedidos.
- Cálculo automático de costos de envío para las 20 localidades de Bogotá.
- Integración con Wompi Sandbox.
- Historial de pedidos del usuario.
- Panel administrativo.
- Generación de fichas técnicas de confección.
- Exportación de órdenes en formatos JSON, CSV y PNG.
- Registro de auditoría.
- Pruebas unitarias y de integración automatizadas.

---

## Tecnologías utilizadas

### Backend

- Python 3.12
- Flask 3
- SQLite
- Werkzeug
- python-dotenv

### Frontend

- HTML5
- CSS3
- JavaScript ES6
- Fabric.js 5.3.1
- Jinja2

### Herramientas

- Git
- GitHub
- Visual Studio Code
- Wompi Sandbox
- unittest

---

## Arquitectura del proyecto

El sistema implementa una arquitectura en capas basada en los patrones Modelo-Vista-Controlador (MVC) y Repositorio, aplicando principios de programación orientada a objetos.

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

### Programación orientada a objetos

- Encapsulamiento.
- Abstracción.
- Herencia.
- Polimorfismo.
- Composición.
- Inyección de dependencias.
- Principio de responsabilidad única.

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

### 6. Configurar variables de entorno

Crear un archivo .env a partir del archivo .env.example y configurar las variables requeridas por la aplicación, incluyendo las credenciales de Wompi Sandbox.

No publicar credenciales ni secretos en el repositorio.

### 7. Ejecutar aplicación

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

## Pruebas automatizadas

Ejecutar las pruebas unitarias y de integración:

```bash
python -m unittest discover tests -v
```

Resultado esperado según el manual técnico:

```text
Ran 20 tests

OK
```

### Cobertura de pruebas

| Módulo | Pruebas aprobadas |
| --- | ---: |
| Autenticación | 5 |
| Carrito de compras | 4 |
| Logística y órdenes | 4 |
| Pagos | 6 |
| Integración extremo a extremo | 1 |
| Total | 20 |

---

## Requisitos funcionales implementados

| ID | Requisito |
| --- | --- |
| RF01 | Registro de usuarios |
| RF02 | Inicio de sesión seguro |
| RF03 | Consulta del catálogo |
| RF04 | Selección de talla y color |
| RF05 | Personalización 2D |
| RF06 | Previsualización frente y espalda |
| RF07 | Gestión del carrito |
| RF08 | Pago simulado con pasarela |
| RF09 | Registro de pedidos |
| RF10 | Gestión administrativa y ficha técnica |

---

## Requisitos no funcionales

| ID | Requisito | Estado |
| --- | --- | --- |
| RNF01 | Tiempo de respuesta inferior a 2 segundos | Cumplido en pruebas locales |
| RNF02 | Soporte de 100 usuarios concurrentes | Pendiente de validación |
| RNF03 | Seguridad de datos y sesiones | Cumplido |
| RNF04 | Usabilidad e interacción intuitiva | Cumplido |
| RNF05 | Compatibilidad y adaptabilidad | Cumplido |
| RNF06 | Mantenibilidad y modularidad | Cumplido |

---

## Seguridad

El sistema incorpora los siguientes controles de seguridad:

- Hash de contraseñas con sal.
- Protección contra ataques CSRF.
- Consultas SQL parametrizadas.
- Control de acceso basado en roles.
- Validación de formularios y archivos.
- Gestión segura de sesiones.
- Firma de integridad SHA-256 para pagos.
- Verificación de transacciones servidor a servidor.
- Gestión de secretos mediante variables de entorno.
- Registro de eventos de auditoría.

---

## Calidad del software

La evaluación de calidad del sistema toma como referencia el modelo ISO/IEC 25010:2011, considerando:

- Adecuación funcional.
- Eficiencia de desempeño.
- Compatibilidad.
- Usabilidad.
- Fiabilidad.
- Seguridad.
- Mantenibilidad.
- Portabilidad.

---

## Evidencias de implementación

Durante la fase de construcción e implementación se desarrollaron:

- Repositorio GitHub.
- Catálogo dinámico de productos.
- Módulo de personalización gráfica 2D.
- Carrito de compras persistente.
- Gestión logística de envíos.
- Integración Wompi Sandbox.
- Panel administrativo.
- Generación de fichas técnicas.
- Pruebas unitarias y de integración.
- Base de datos SQLite.
- Manual técnico de implementación.

---

## Documentación del proyecto
**Manual técnico final:** [Consultar documento PDF](docs/Manual_Tecnico_HoodieCustomWeb.pdf)

La documentación técnica describe la continuidad de la formulación del proyecto (Actividad 2), el diseño del prototipo (Actividad 4) y su implementación final (Actividad 6).

Incluye:

- Arquitectura del sistema.
- Modelo entidad-relación.
- Matriz de trazabilidad de requisitos.
- Descripción de clases y componentes.
- Rutas web y servicios API REST.
- Evidencias funcionales.
- Controles de seguridad.
- Resultados de pruebas automatizadas.
- Evaluación de calidad.
- Seguimiento de riesgos.
- Conclusiones.

---

## Limitaciones actuales

- La pasarela de pagos funciona en entorno Sandbox.
- La cobertura logística se limita a las 20 localidades de Bogotá.
- Está pendiente la prueba de carga con 100 usuarios concurrentes.
- Está pendiente la validación cronometrada del flujo de compra con usuarios finales.

---

## Integrantes

- Mariana González Calderón
- Omar Dario Mesa Gomez

---

## Proyecto académico

**Institución:** Corporación Universitaria Iberoamericana

**Programa:** Ingeniería de Software

**Asignatura:** Proyecto de Software

**Actividad:** Actividad 6 - Entrega final del proyecto

**Docente:** Ana Mosquera

**Año:** 2026
