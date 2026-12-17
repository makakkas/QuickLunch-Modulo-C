QuickLunch – Módulo C: Cocina y Producción

Proyecto de desarrollo de software | INACAP
Versión: EV4
Tecnologías: Python · Django · MySQL · HTML · CSS

---

¿De qué trata este módulo?

QuickLunch es un sistema orientado a la gestión de pedidos de alimentación. Este repositorio contiene el Módulo C: Cocina y Producción, desarrollado para facilitar el trabajo del personal de cocina y mantener un control sobre los pedidos que deben prepararse.

La aplicación permite consultar los pedidos confirmados, revisar los productos y sus cantidades, calcular el total de porciones necesarias para una fecha determinada y actualizar el estado de preparación de cada pedido.

Durante el desarrollo también se trabajó en mejorar la validación de los datos, controlar los cambios de estado y mantener un registro de las operaciones realizadas.

Funcionalidades principales

El módulo cuenta con las siguientes funcionalidades:

- Inicio de sesión: acceso mediante usuario y contraseña.
- Listado de pedidos: permite consultar los pedidos confirmados según la fecha de servicio.
- Filtros por estado: facilita la búsqueda de pedidos pendientes, en preparación o preparados.
- Consolidado de cocina: agrupa las cantidades de los productos para conocer cuántas porciones se deben preparar.
- Actualización de estados: permite avanzar o retroceder en el proceso de preparación, respetando las reglas establecidas.
- Historial de pedidos: muestra los cambios realizados sobre cada pedido.
- Historial de operaciones: permite revisar los registros de actividad del módulo.
- Control de acceso: restringe las funciones de cocina a los usuarios que pertenecen al grupo correspondiente.

Tecnologías utilizadas

Tecnología| Uso dentro del proyecto
Python| Lenguaje principal.
Django| Desarrollo de la aplicación web y lógica del sistema.
MySQL| Almacenamiento de la información.
HTML| Estructura de las páginas.
CSS| Diseño y presentación de la interfaz.
python-dotenv| Lectura de variables de entorno.
mysqlclient| Conexión entre Django y MySQL.

Requisitos para ejecutar el proyecto

Antes de comenzar, es necesario contar con:

- Python 3.10 o superior.
- MySQL instalado y funcionando.
- XAMPP, si se utiliza para administrar MySQL localmente.
- Git (opcional, para clonar el repositorio).
- Un editor de código, como Visual Studio Code.

Instalación y configuración

Los siguientes pasos permiten preparar el proyecto desde una instalación nueva.

1. Obtener el proyecto

Clonar el repositorio:

git clone https://github.com/makakkas/QuickLunch-Modulo-C.git

Ingresar a la carpeta:

cd QuickLunch-Modulo-C

2. Crear un entorno virtual

Se recomienda trabajar con un entorno virtual para mantener las dependencias del proyecto separadas de otras instalaciones de Python.

En Windows:

python -m venv venv

Activarlo:

.\venv\Scripts\Activate.ps1

3. Instalar las dependencias

Con el entorno virtual activado, ejecutar:

pip install -r requirements.txt

4. Crear la base de datos

Iniciar MySQL desde XAMPP o desde el servicio correspondiente.

Ingresar a phpMyAdmin y crear una base de datos con el siguiente nombre:

CREATE DATABASE cocina_bd
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

La aplicación utilizará esta base de datos para almacenar los pedidos, productos, usuarios y registros del historial.

5. Configurar las variables de entorno

En la carpeta principal del proyecto se encuentra el archivo ".env.example".

Crear una copia llamada ".env":

Copy-Item .env.example .env

Abrir el archivo ".env" y configurar los datos de conexión según el entorno local:

# Configuración de Django
SECRET_KEY=coloca-tu-clave-secreta
DEBUG=True

# Conexión a MySQL
DB_NAME=cocina_bd
DB_USER=root
DB_PASSWORD=
DB_HOST=127.0.0.1
DB_PORT=3306

Los valores de usuario y contraseña deben coincidir con la configuración de MySQL de cada equipo.

Importante: el archivo ".env" contiene información de configuración privada y no debe subirse al repositorio. Para compartir la configuración se utiliza ".env.example", que funciona como plantilla.

6. Aplicar las migraciones

Una vez configurada la conexión a la base de datos, ejecutar:

python manage.py migrate

Este comando crea las tablas necesarias para el funcionamiento de la aplicación.

7. Cargar datos de demostración

Para facilitar las pruebas y la revisión del módulo, se incorporó un comando que genera usuarios, productos y pedidos ficticios.

Ejecutar:

python manage.py cargar_datos_demo

Los datos permiten revisar el funcionamiento del listado, los estados de preparación, el consolidado y el historial.

El comando también incorpora validaciones para evitar pedidos activos repetidos por trabajador y fecha. Si detecta una inconsistencia, cancela la carga.

Si los datos de demostración ya se encuentran cargados para las fechas correspondientes, el comando evita volver a insertarlos.

8. Iniciar el servidor

Finalmente, ejecutar:

python manage.py runserver

Abrir el navegador e ingresar a:

http://127.0.0.1:8000/

---

Usuarios de demostración

Para facilitar la revisión del sistema, el comando de carga crea usuarios de prueba con distintos permisos.

Usuario| Contraseña| Rol
cocina_demo1| DemoCocina2026!| Cocina
cocina_demo2| DemoCocina2026!| Cocina
trabajador_demo1| DemoTrabajador2026!| Trabajador
trabajador_demo2| DemoTrabajador2026!| Trabajador
trabajador_demo3| DemoTrabajador2026!| Trabajador

Los usuarios del grupo Cocina pueden acceder al módulo y gestionar los estados de preparación.

Los usuarios del grupo Trabajador no tienen acceso a las funcionalidades restringidas de cocina.

Estas cuentas son exclusivamente para demostración y pruebas locales. No deben utilizarse en un entorno de producción.

Reglas de funcionamiento

Para mantener un funcionamiento ordenado, el módulo considera las siguientes reglas:

1. Pedidos confirmados y cancelados

Solo los pedidos confirmados se muestran en el listado de cocina y se consideran para calcular el consolidado. Los pedidos cancelados permanecen almacenados como parte del registro del sistema.

2. Consolidado de porciones

El sistema agrupa las cantidades de cada producto según la fecha de servicio. De esta manera, cocina puede conocer cuánto debe preparar sin tener que sumar cada pedido manualmente.

3. Control de pedidos activos (RN01 / AT02)

Los datos de demostración deben respetar la regla de que un trabajador no tenga más de un pedido activo para una misma fecha. Los pedidos cancelados no se consideran activos.

4. Estados de preparación

El proceso de preparación sigue esta secuencia:

- Pendiente.
- En preparación.
- Preparado.

No se permiten saltos de una etapa a otra. Cuando se necesita retroceder, se debe ingresar una justificación.

5. Registro de operaciones

Cada cambio de estado genera un registro con el usuario responsable, el estado anterior, el nuevo estado, la fecha y hora y la justificación correspondiente.

Los registros históricos están protegidos contra modificaciones y eliminaciones desde los modelos del sistema.

6. Control de permisos

Las funcionalidades del módulo están restringidas a usuarios autenticados que pertenezcan al grupo Cocina.

---

Correcciones y mejoras realizadas

A partir de las observaciones recibidas durante la revisión del proyecto, se trabajó en distintos aspectos del módulo.

Corrección de pedidos repetidos

Se reorganizaron los datos de demostración para distribuir los pedidos entre cuatro fechas de servicio.

También se incorporó una validación que agrupa los pedidos por trabajador y fecha, comprobando que no existan más de un pedido activo en cada grupo.

Mejora en la carga de datos

Se agregó una comprobación para evitar que una nueva ejecución del comando de demostración vuelva a generar los mismos pedidos cuando estos ya están cargados.

Validación de estados

Se reforzó la lógica de actualización para impedir cambios que no correspondan al flujo de preparación.

Los retrocesos requieren una justificación y los pedidos cancelados no pueden modificarse.

Protección del historial

Se reforzó la protección de los registros para evitar que los cambios históricos sean modificados o eliminados desde las operaciones habituales del sistema.

Configuración de instalación

Se incorporó ".env.example" para facilitar la configuración de las variables de entorno sin compartir credenciales privadas.

Pruebas automatizadas

Se incorporaron pruebas para comprobar el cálculo del consolidado, los permisos, las transiciones de estado, los pedidos cancelados y la carga de datos.

---

Pruebas del sistema

El proyecto cuenta con pruebas automatizadas desarrolladas utilizando las herramientas de testing de Django.

Para ejecutarlas, utilizar:

python manage.py test Cocinaapp

Entre los escenarios considerados se encuentran:

Prueba| Comportamiento esperado
Consolidado de productos| Sumar correctamente las cantidades confirmadas.
Pedidos cancelados| Excluirlos del consolidado.
Transiciones de estado| Rechazar los saltos de etapas.
Retrocesos| Exigir una justificación.
Permisos| Restringir el acceso a usuarios sin el rol Cocina.
Fechas sin pedidos| Mostrar un consolidado sin resultados.
Historial| Mantener los registros protegidos.
Carga de demostración| Evitar duplicaciones al repetir la ejecución.

Ejemplo de comprobación del consolidado

Se considera el siguiente escenario:

- Trabajador 1: 2 porciones confirmadas.
- Trabajador 2: 2 porciones confirmadas.
- Trabajador 3: 2 porciones confirmadas.
- Pedido cancelado: 5 porciones.

El resultado esperado es:

2 + 2 + 2 = 6 porciones.

Las cinco porciones del pedido cancelado no deben incluirse en el resultado.

---

Estructura del proyecto

La organización principal de los archivos es la siguiente:

QuickLunch-Modulo-C/
│
├── Cocinaapp/
│ ├── management/
│ │ └── commands/
│ │ └── cargar_datos_demo.py
│ │
│ ├── migrations/
│ ├── static/
│ │ └── Cocinaapp/
│ │ └── cocina.css
│ │
│ ├── templates/
│ │ └── Cocinaapp/
│ │ ├── 403.html
│ │ ├── consolidado.html
│ │ ├── historial.html
│ │ ├── historial_pedido.html
│ │ ├── login.html
│ │ └── pedidos.html
│ │
│ ├── admin.py
│ ├── decorators.py
│ ├── models.py
│ ├── services.py
│ ├── tests.py
│ ├── urls.py
│ └── views.py
│
├── modulo_cocina/
│ ├── settings.py
│ ├── urls.py
│ ├── asgi.py
│ └── wsgi.py
│
├── .env.example
├── .gitignore
├── base.sql
├── manage.py
├── README.md
└── requirements.txt

Archivos importantes

Archivo| Descripción
"models.py"| Define los modelos y las relaciones de la base de datos.
"views.py"| Gestiona las solicitudes y las páginas del sistema.
"services.py"| Contiene las operaciones y reglas de negocio.
"decorators.py"| Controla el acceso según el rol del usuario.
"tests.py"| Contiene las pruebas automatizadas.
"cargar_datos_demo.py"| Genera los datos necesarios para las demostraciones.
"settings.py"| Configura Django y la conexión a MySQL.
"urls.py"| Define las rutas de navegación.
"cocina.css"| Contiene los estilos de la interfaz.
"requirements.txt"| Lista las dependencias necesarias.
".env.example"| Plantilla para configurar las variables de entorno.

---

Consideraciones

- La base de datos debe estar disponible antes de iniciar el servidor.
- Es necesario configurar correctamente las variables de entorno.
- Los datos generados por el comando de demostración son ficticios.
- Los usuarios de prueba no están destinados a un entorno de producción.
- Las migraciones de Django deben aplicarse antes de utilizar el módulo.

---

Equipo de desarrollo

Proyecto: QuickLunch – Módulo C: Cocina y Producción.

Desarrollado como parte del trabajo académico de la carrera de Informática en INACAP.

Objetivo del módulo: facilitar la gestión de los pedidos confirmados, apoyar la planificación de la preparación de alimentos y mantener un registro ordenado de las operaciones realizadas por el personal de cocina.

---

QuickLunch – Módulo C | EV4
