# QuickLunch – Módulo C: Cocina y Producción

Proyecto de desarrollo de software | **INACAP**  
**Evaluación Numero:** 4  
**Tecnologías:** Python · Django · MySQL · HTML · CSS

**Integrantes:** Francine Flores & Javier Briceño

---

## ¿De qué trata este módulo?

**QuickLunch** es un sistema orientado a la gestión de pedidos de alimentación. Este repositorio contiene el **Módulo C: Cocina y Producción**, hecho para facilitar el trabajo del personal de cocina y mantener el control sobre los pedidos que deben prepararse.

La aplicación permite consultar los pedidos confirmados, revisar los productos y sus cantidades, calcular el total de porciones necesarias para una fecha determinada y actualizar el estado de preparación de cada pedido. Durante el desarrollo también se mejoró la validación de datos, el control de cambios de estado y el registro de las operaciones realizadas.

### Funcionalidades principales

* **Inicio de sesión:** Acceso mediante usuario y contraseña.
* **Listado de pedidos:** Consulta de pedidos confirmados según la fecha de servicio.
* **Filtros por estado:** Búsqueda rápida de pedidos pendientes, en preparación o preparados.
* **Consolidado de cocina:** Agrupación de cantidades por producto para saber cuántas porciones preparar en total.
* **Actualización de estados:** Permite avanzar o retroceder en el flujo de preparación respetando las reglas del negocio.
* **Historial de pedidos:** Muestra los cambios realizados sobre cada pedido en particular.
* **Historial de operaciones:** Registro general de actividad del módulo.
* **Control de acceso:** Restringe las vistas y funciones de cocina únicamente a los usuarios del grupo correspondiente.

---

## Tecnologías utilizadas

| Tecnología | Uso dentro del proyecto |
| :--- | :--- |
| **Python** | Lenguaje principal. |
| **Django** | Desarrollo de la aplicación web y lógica del sistema. |
| **MySQL** | Almacenamiento de la información. |
| **HTML** | Estructura de las páginas. |
| **CSS** | Diseño y presentación de la interfaz. |
| **python-dotenv** | Lectura de variables de entorno. |
| **mysqlclient** | Conexión entre Django y MySQL. |

---

## Requisitos para ejecutar el proyecto

Antes de comenzar, necesitas tener instalado:

* **Python 3.10** o superior.
* **MySQL** instalado y corriendo.
* **XAMPP** (si administras MySQL de forma local).
* **Git** (opcional, para clonar el repositorio).
* Un editor de código, como **Visual Studio Code**.

---

## Instalación y configuración

Pasos para levantar el proyecto desde cero en un entorno local:

### 1. Obtener el proyecto
Clona el repositorio y entra a la carpeta del proyecto:
```bash
git clone https://github.com
cd QuickLunch-Modulo-C
```

### 2. Crear un entorno virtual
Es recomendable usar un entorno virtual para aislar las dependencias del proyecto. En Windows (PowerShell):
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

### 3. Instalar las dependencias
Con el entorno virtual activado, instala los paquetes necesarios:
```bash
pip install -r requirements.txt
```

### 4. Crear la base de datos
Inicia MySQL (desde XAMPP o el servicio de tu sistema), entra a **phpMyAdmin** y crea la base de datos:
```sql
CREATE DATABASE cocina_bd
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;
```
La aplicación usará esta base de datos para guardar pedidos, productos, usuarios y registros del historial.

### 5. Configurar las variables de entorno
En la raíz del proyecto encontrarás el archivo `.env.example`. Crea una copia llamada `.env`:
```powershell
Copy-Item .env.example .env
```

Abre el archivo `.env` y ajusta los datos según tu entorno local:
```env
# Configuración de Django
SECRET_KEY=coloca-tu-clave-secreta
DEBUG=True

# Conexión a MySQL
DB_NAME=cocina_bd
DB_USER=root
DB_PASSWORD=
DB_HOST=127.0.0.1
DB_PORT=3306
```
> **Importante:** Los valores de usuario y contraseña deben coincidir con tu configuración local de MySQL. El archivo `.env` tiene datos privados y **no debe subirse al repositorio**; para compartir la estructura se usa `.env.example`.

### 6. Aplicar las migraciones
Con la base de datos ya conectada, crea las tablas del sistema:
```bash
python manage.py migrate
```

### 7. Cargar datos de demostración
Para probar el módulo sin cargar datos a mano, ejecuta el comando personalizado que crea usuarios, productos y pedidos ficticios:
```bash
python manage.py cargar_datos_demo
```
*Nota: Este comando valida que no existan pedidos activos repetidos por trabajador y fecha (si detecta una inconsistencia, cancela la carga). Además, si los datos ya existen para esas fechas, evita duplicarlos.*

### 8. Iniciar el servidor
Levanta el servidor de desarrollo de Django:
```bash
python manage.py runserver
```
Luego abre tu navegador en: `http://127.0.0`

---

## Usuarios de demostración

El comando de carga inicial crea las siguientes cuentas de prueba con distintos permisos:

| Usuario | Contraseña | Rol |
| :--- | :--- | :--- |
| `cocina_demo1` | `DemoCocina2026!` | Cocina |
| `cocina_demo2` | `DemoCocina2026!` | Cocina |
| `trabajador_demo1` | `DemoTrabajador2026!` | Trabajador |
| `trabajador_demo2` | `DemoTrabajador2026!` | Trabajador |
| `trabajador_demo3` | `DemoTrabajador2026!` | Trabajador |

* Los usuarios del grupo **Cocina** pueden entrar al módulo y gestionar los estados de preparación.
* Los usuarios del grupo **Trabajador** tienen el acceso bloqueado a las vistas de cocina.
* *Estas cuentas son solo para pruebas locales y no deben usarse en producción.*

---

## Reglas de funcionamiento

1. **Pedidos confirmados y cancelados:** Solo los pedidos confirmados aparecen en el listado de cocina y suman en el consolidado. Los cancelados quedan guardados en la base de datos como respaldo.
2. **Consolidado de porciones:** El sistema agrupa las cantidades de cada producto según la fecha de servicio para evitar cálculos manuales.
3. **Control de pedidos activos (RN01 / AT02):** Un trabajador no puede tener más de un pedido activo para una misma fecha (los cancelados no cuentan como activos).
4. **Estados de preparación:** El flujo sigue el orden `Pendiente` -> `En preparación` -> `Preparado`. No se permiten saltos entre etapas, y si se necesita retroceder un estado, el sistema exige una justificación.
5. **Registro de operaciones:** Cada cambio de estado guarda el usuario responsable, estado anterior, estado nuevo, fecha/hora y justificación. Los registros históricos están protegidos contra edición y borrado a nivel de modelo.
6. **Control de permisos:** Todas las funciones del módulo exigen haber iniciado sesión y pertenecer al grupo `Cocina`.

---

## Correcciones y mejoras realizadas

A partir de las observaciones recibidas en las revisiones del proyecto, se implementaron los siguientes ajustes:

* **Corrección de pedidos repetidos:** Se reorganizaron los datos de prueba en cuatro fechas de servicio y se añadió una validación que agrupa por trabajador y fecha para impedir más de un pedido activo por grupo.
* **Mejora en la carga de datos:** Se agregó una verificación en `cargar_datos_demo` para no duplicar registros si el comando se ejecuta más de una vez.
* **Validación de estados:** Se reforzó la lógica para bloquear saltos de etapa, exigir justificación en retrocesos e impedir cambios en pedidos cancelados.
* **Protección del historial:** Se blindaron los modelos del historial para evitar que los registros sean modificados o eliminados desde el sistema.
* **Configuración de instalación:** Se añadió `.env.example` para manejar credenciales de forma segura.
* **Pruebas automatizadas:** Se agregaron tests unitarios para validar consolidados, permisos, transiciones, cancelaciones y carga de datos.

---

## Pruebas del sistema

El proyecto incluye pruebas automatizadas hechas con el framework de testing de Django. Para correrlas:
```bash
python manage.py test Cocinaapp
```

### Escenarios evaluados

| Prueba | Comportamiento esperado |
| :--- | :--- |
| **Consolidado de productos** | Sumar correctamente las cantidades confirmadas. |
| **Pedidos cancelados** | Excluirlos del cálculo del consolidado. |
| **Transiciones de estado** | Rechazar saltos de etapas. |
| **Retrocesos** | Exigir una justificación obligatoria. |
| **Permisos** | Restringir el acceso a usuarios sin el rol `Cocina`. |
| **Fechas sin pedidos** | Mostrar un consolidado vacío sin errores. |
| **Historial** | Mantener los registros protegidos contra cambios. |
| **Carga de demostración** | Evitar duplicados al ejecutar el comando nuevamente. |

### Ejemplo de comprobación del consolidado
Para una misma fecha con los siguientes pedidos:
* Trabajador 1: `2 porciones` (confirmado)
* Trabajador 2: `2 porciones` (confirmado)
* Trabajador 3: `2 porciones` (confirmado)
* Pedido cancelado: `5 porciones`

**Resultado esperado:** `2 + 2 + 2 = 6 porciones` (las 5 porciones del pedido cancelado quedan fuera).

---

## Estructura del proyecto

```text
QuickLunch-Modulo-C/
│
├── Cocinaapp/
│   ├── management/
│   │   └── commands/
│   │       └── cargar_datos_demo.py
│   ├── migrations/
│   ├── static/
│   │   └── Cocinaapp/
│   │       └── cocina.css
│   ├── templates/
│   │   └── Cocinaapp/
│   │       ├── 403.html
│   │       ├── consolidado.html
│   │       ├── historial.html
│   │       ├── historial_pedido.html
│   │       ├── login.html
│   │       └── pedidos.html
│   ├── admin.py
│   ├── decorators.py
│   ├── models.py
│   ├── services.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
│
├── modulo_cocina/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── .env.example
├── .gitignore
├── base.sql
├── manage.py
├── README.md
└── requirements.txt
```

### Archivos importantes

| Archivo | Descripción |
| :--- | :--- |
| `models.py` | Define los modelos y relaciones de la base de datos. |
| `views.py` | Gestiona las solicitudes HTTP y renderiza las plantillas. |
| `services.py` | Contiene las operaciones principales y reglas de negocio. |


# Ingeniería de Software - Prof. Peter Jhostin Valdivia Calderón
