# QuickLunch - Módulo C: Cocina y Producción

Proyecto de Ingeniería de Software de INACAP.

**Equipo C:** Francine Flores & Javier Briceño.  
**Tecnologías:** Python, Django, MariaDB/MySQL, HTML y CSS.

## ¿De qué trata el módulo?

Este repositorio contiene el módulo de Cocina y Producción de QuickLunch. Desde aquí, el personal de cocina puede revisar los pedidos confirmados para una fecha, consultar cuántas porciones debe preparar y actualizar el estado de preparación.

Cada cambio queda asociado al usuario que lo realizó y se puede consultar en el historial. Para entrar a las páginas de cocina, la cuenta debe haber iniciado sesión y pertenecer al grupo `Cocina`.

## Funciones principales

- Inicio y cierre de sesión mediante el sistema de usuarios de Django.
- Acceso al módulo de cocina según el grupo del usuario.
- Consulta de pedidos confirmados por fecha y estado de preparación.
- Consolidado de porciones por producto. Los pedidos cancelados no se incluyen en el cálculo.
- Avance de `pendiente` a `en_preparacion` y después a `preparado`.
- Retroceso a la etapa anterior cuando se indica una justificación.
- Registro y consulta de los cambios realizados a cada pedido.

## Tecnologías utilizadas

| Tecnología | Uso en el proyecto |
|---|---|
| Python | Lenguaje utilizado para desarrollar la lógica del módulo. |
| Django | Maneja las rutas, vistas, modelos, usuarios y autenticación. |
| MariaDB / MySQL | Almacena usuarios, productos, pedidos y movimientos. |
| HTML y CSS | Presentan las pantallas del módulo. |
| `mysqlclient` | Permite que Django se conecte con MariaDB o MySQL. |
| `python-dotenv` | Lee la configuración de la base de datos desde `.env`. |

## Organización del proyecto

```text
QuickLunch-Modulo-C/
│
├── Cocinaapp/
│   ├── management/commands/
│   │   └── cargar_datos_demo.py
│   ├── migrations/
│   ├── static/Cocinaapp/
│   │   └── cocina.css
│   ├── templates/Cocinaapp/
│   │   ├── 403.html
│   │   ├── consolidado.html
│   │   ├── historial.html
│   │   ├── historial_pedido.html
│   │   ├── login.html
│   │   └── pedidos.html
│   ├── admin.py
│   ├── apps.py
│   ├── decorators.py
│   ├── models.py
│   ├── services.py
│   ├── tests.py
│   └── views.py
│
├── modulo_cocina/
│   ├── settings.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
│
├── evidencias/          # salidas reales de pruebas y consultas de la entrega EV4
├── .env.example
├── .gitignore
├── pyproject.toml       # convención de formato (líneas de hasta 99 caracteres)
├── base.sql
├── manage.py
├── README.md
└── requirements.txt
```

Los archivos que más se utilizan al trabajar en este módulo son:

| Archivo | Contenido |
|---|---|
| `models.py` | Define Producto, Pedido, DetallePedido, EstadoPreparacion e Historial. |
| `views.py` | Recibe las solicitudes del navegador y prepara las páginas que se muestran. |
| `services.py` | Contiene las consultas, el cálculo del consolidado y las reglas para cambiar estados. |
| `decorators.py` | Comprueba que el usuario haya iniciado sesión y pertenezca al grupo requerido. |
| `tests.py` | Prueba las consultas, permisos, transiciones, carga de datos y concurrencia. |
| `cargar_datos_demo.py` | Crea los productos, usuarios y pedidos ficticios para probar el módulo. |
| `settings.py` | Contiene la configuración de Django y la conexión a la base de datos. |

## Requisitos

Para ejecutar el proyecto se necesita:

- Python 3.10 o superior.
- Git.
- MariaDB o MySQL.
- XAMPP, si se quiere utilizar la instalación local de MariaDB que incluye.

En Ubuntu o Debian, instala los paquetes necesarios para crear el entorno virtual y compilar el conector de MySQL:

```bash
sudo apt update
sudo apt install python3 python3-venv python3-dev build-essential pkg-config default-libmysqlclient-dev
```

Si utilizas XAMPP, inicia sus servicios:

```bash
sudo /opt/lampp/lampp start
```

## Instalación en Linux

### 1. Descargar el repositorio

Copia la dirección HTTPS del repositorio de GitHub y reemplaza `URL_DEL_REPOSITORIO` en el siguiente comando:

```bash
git clone URL_DEL_REPOSITORIO
cd QuickLunch-Modulo-C
```

### 2. Crear y activar el entorno virtual

Ejecuta estos comandos desde la carpeta donde se encuentra `manage.py`:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Cuando el entorno esté activo, aparecerá `(.venv)` al comienzo de la línea de la terminal.

### 3. Instalar las dependencias

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Crear la base de datos

Con MariaDB iniciado, abre phpMyAdmin en `http://localhost/phpmyadmin` y crea una base de datos llamada `cocina_bd`, con cotejamiento `utf8mb4_unicode_ci`.

También puedes crearla desde la terminal con el archivo `base.sql`:

```bash
/opt/lampp/bin/mysql -u root < base.sql
```

Este archivo solo crea la base de datos. Las tablas se generan con las migraciones de Django y los datos de demostración se cargan en otro paso.

### 5. Configurar las variables de entorno

Copia el archivo de ejemplo:

```bash
cp .env.example .env
```

Abre `.env` y completa los datos de tu instalación. Para una instalación local de XAMPP que utiliza `root` sin contraseña, puede quedar así:

```env
SECRET_KEY=pon_aqui_una_clave_propia_para_django
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

DB_NAME=cocina_bd
DB_USER=root
DB_PASSWORD=
DB_HOST=127.0.0.1
DB_PORT=3306
```

Puedes generar una clave para Django con este comando:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Copia el resultado en `SECRET_KEY`. El archivo `.env` contiene datos propios de cada instalación y no se debe subir a GitHub. Para eso se incluye `.env.example`, que sirve como plantilla.

### 6. Crear las tablas

Las migraciones del proyecto están incluidas. Con el entorno virtual activo y MariaDB funcionando, ejecuta:

```bash
python manage.py check
python manage.py migrate
```

No es necesario ejecutar `makemigrations` al instalar el proyecto. Ese comando se utiliza cuando se modifican los modelos y se necesita generar una migración nueva.

### 7. Cargar los datos de demostración

```bash
python manage.py cargar_datos_demo
```

El comando prepara los datos que se utilizan para revisar el módulo:

- 45 productos de ejemplo: platos principales, ensaladas, acompañamientos, bebidas y postres.
- Dos cuentas que pertenecen al grupo `Cocina`.
- Tres cuentas que pertenecen al grupo `Trabajador`.
- 15 pedidos repartidos en cuatro fechas, con sus detalles y algunos cambios de preparación para mostrar el historial.

Los productos necesarios para los pedidos también forman parte de este catálogo. No hace falta importar otro archivo SQL para cargar los 45 productos. Si ya existen productos con esos nombres, el comando los reutiliza y conserva el precio y la disponibilidad que tengan.

La carga se puede ejecutar más de una vez. Si ya hay pedidos asociados a las cuentas de demostración, el comando avisa y no agrega otros 15. Antes de guardar, comprueba que no exista más de un pedido activo por trabajador y fecha. Los pedidos cancelados no cuentan como activos.

El conjunto de datos de hoy reproduce la comprobación solicitada por el profesor: cada uno de los tres trabajadores tiene un pedido confirmado de dos porciones de `Pollo con arroz`, y también hay un pedido cancelado de cinco porciones. Al revisar el consolidado de esa fecha, el resultado esperado es **6 porciones**.

Si necesitas volver a crear los pedidos de demostración desde cero, utiliza:

```bash
python manage.py cargar_datos_demo --reiniciar
```

Esta opción elimina los pedidos asociados a `trabajador_demo1`, `trabajador_demo2` y `trabajador_demo3`, junto con sus detalles y registros de preparación, y después los crea nuevamente. No elimina pedidos de otras cuentas ni productos del catálogo. Úsala solo cuando quieras reemplazar los datos de esas cuentas de prueba.

Las cuentas de demostración son para uso local. Sus contraseñas se muestran en la siguiente tabla.

### 8. Iniciar el servidor

```bash
python manage.py runserver
```

Abre `http://127.0.0.1:8000/cocina/` en el navegador. Para detener el servidor, vuelve a la terminal y presiona `Ctrl + C`.

## Usuarios de demostración

| Usuario | Contraseña | Grupo |
|---|---|---|
| `cocina_demo1` | `DemoCocina2026!` | Cocina |
| `cocina_demo2` | `DemoCocina2026!` | Cocina |
| `trabajador_demo1` | `DemoTrabajador2026!` | Trabajador |
| `trabajador_demo2` | `DemoTrabajador2026!` | Trabajador |
| `trabajador_demo3` | `DemoTrabajador2026!` | Trabajador |

Estas cuentas permiten probar los permisos y las pantallas del módulo. No utilices estas contraseñas en una instalación publicada ni para usuarios reales.

## Convenciones de código

En el proyecto se usan nombres `snake_case` para variables y funciones, `PascalCase` para clases y mayúsculas para constantes. Las funciones principales tienen anotaciones de tipos y docstrings que explican qué hacen, qué datos reciben y qué resultado entregan. Los comentarios se dejan para aclarar reglas o decisiones que no son evidentes al leer el código.

El equipo acordó líneas de hasta **99 caracteres**, el máximo que permite PEP 8 cuando un equipo lo define. Así, las instrucciones que caben se escriben en una sola línea en vez de dividirse en varias. La regla está en `pyproject.toml` y se puede revisar o aplicar con Ruff:

```bash
python -m pip install ruff
ruff format .                 # aplica el formato
ruff check --select E501 .    # comprueba que ninguna línea supere 99 caracteres
```

## Reglas del módulo

1. **Pedidos confirmados:** aparecen en la lista de cocina y se consideran en el consolidado.
2. **Pedidos cancelados:** se mantienen guardados, pero no se suman ni se pueden modificar desde el módulo.
3. **RN01:** un trabajador no debe tener más de un pedido activo para la misma fecha de servicio. Los pedidos cancelados no cuentan como activos.
4. **Avance de preparación:** el orden permitido es `pendiente` → `en_preparacion` → `preparado`. No se puede saltar una etapa.
5. **Retroceso:** solo se permite volver a la etapa anterior y se debe escribir el motivo.
6. **Historial:** cada cambio registra el estado anterior, el nuevo estado, el usuario, la fecha y la justificación cuando corresponde.
7. **Permisos:** las páginas de cocina requieren una sesión iniciada y pertenecer al grupo `Cocina`.

Este módulo consulta y trabaja con los pedidos que ya existen en el sistema. La creación y confirmación de pedidos corresponde al módulo encargado de esa parte del proyecto.

### Revisar RN01 desde phpMyAdmin

La siguiente consulta agrupa los pedidos activos por trabajador y fecha. Si no devuelve filas, no se encontraron grupos con más de un pedido activo:

```sql
SELECT
    usuario.username,
    pedido.fecha_servicio,
    COUNT(*) AS pedidos_activos
FROM Cocinaapp_pedido AS pedido
INNER JOIN auth_user AS usuario
    ON usuario.id = pedido.usuario_id
WHERE pedido.estado <> 'cancelado'
GROUP BY usuario.username, pedido.fecha_servicio
HAVING COUNT(*) > 1;
```

### Comparar el consolidado con los detalles

Cambia la fecha del ejemplo por la fecha que quieras revisar. La suma debe coincidir con la pantalla de consolidado:

```sql
SELECT
    producto.nombre,
    SUM(detalle.cantidad) AS total_porciones
FROM Cocinaapp_detallepedido AS detalle
INNER JOIN Cocinaapp_pedido AS pedido
    ON pedido.id = detalle.pedido_id
INNER JOIN Cocinaapp_producto AS producto
    ON producto.id = detalle.producto_id
WHERE pedido.fecha_servicio = 'AAAA-MM-DD'
  AND pedido.estado = 'confirmado'
GROUP BY producto.id, producto.nombre
ORDER BY producto.nombre;
```

## Decisiones y cuidados del módulo

Hay algunas decisiones que conviene tener presentes al trabajar con esta parte del sistema:

- El módulo C trabaja con pedidos que ya fueron creados y confirmados. La creación de pedidos corresponde al módulo encargado de esa tarea.
- El acceso a las pantallas de cocina se controla con el grupo `Cocina` de Django. Por eso, además de tener una cuenta, el usuario debe pertenecer a ese grupo.
- Los cambios de preparación se guardan dentro de una transacción para que el pedido y su historial no queden con información distinta si ocurre un error.
- El bloqueo de un pedido con `select_for_update()` depende de la base de datos. Para comprobar ese comportamiento se debe usar MariaDB/MySQL con InnoDB; SQLite no sirve para esa prueba.
- Las contraseñas incluidas son solo para las cuentas de demostración. No se deben reutilizar en un servidor publicado. La clave de Django y los datos de conexión se guardan en `.env`, que no se sube al repositorio.
- La opción `--reiniciar` reemplaza los pedidos de las cuentas de prueba. No debe utilizarse si esas cuentas contienen pedidos que se quieran conservar.

## Cambios de estado y manejo de errores

La función `cambiar_estado_pedido` realiza el cambio dentro de una transacción. Comprueba que el usuario pertenezca al grupo `Cocina`, revisa el estado actual y verifica que el movimiento esté permitido. Después registra el cambio, actualiza el pedido y guarda la acción en el historial.

Si ocurre un error durante ese proceso, la transacción revierte los cambios para evitar que el pedido quede actualizado sin su registro correspondiente.

También se utiliza `select_for_update()` para bloquear el pedido mientras se realiza el cambio. El bloqueo de filas requiere un motor de base de datos que lo soporte, como InnoDB en MariaDB/MySQL. Si dos solicitudes intentan modificar el mismo pedido al mismo tiempo, la segunda espera y después vuelve a comprobar el estado actual antes de guardar.

## Pruebas

Con las dependencias instaladas y la base de datos configurada, ejecuta todas las pruebas del módulo con:

```bash
python manage.py test Cocinaapp --verbosity=2
```

La suite tiene 20 pruebas: 3 unitarias de `validar_transicion` (sin base de datos), 16 pruebas de la aplicación y 1 prueba de concurrencia. Revisan, entre otros casos:

- Tres trabajadores con dos porciones confirmadas cada uno y un pedido cancelado de cinco porciones. El consolidado debe mostrar seis porciones.
- Una fecha sin pedidos.
- El rechazo de un salto directo de `pendiente` a `preparado`.
- La obligación de justificar un retroceso.
- El bloqueo de pedidos cancelados.
- La reversión de la transacción si falla el registro del historial.
- El acceso de usuarios de Cocina y el rechazo de usuarios Trabajador.
- Credenciales inválidas, cierre de sesión, contraseñas guardadas con hash y filtros manipulados.
- La protección de los registros del historial.
- La carga de productos y pedidos de demostración sin duplicarlos.
- La opción `--reiniciar`, que reemplaza los pedidos de las cuentas de demostración.

También hay una prueba que intenta realizar dos cambios sobre el mismo pedido al mismo tiempo. Se puede ejecutar por separado con:

```bash
python manage.py test Cocinaapp.tests.CocinaConcurrenciaTests
```

Esta prueba necesita MariaDB o MySQL con bloqueo de filas. Si se ejecuta con SQLite, Django la omite porque ese motor no ofrece el mismo comportamiento para `select_for_update()`.

## Cloud Computing, SaaS e IaaS

Estos conceptos describen distintas formas de utilizar recursos informáticos. Que QuickLunch se ejecute en un computador local no significa que esté publicado en la nube.

- **Cloud Computing:** permite utilizar recursos como servidores, almacenamiento y bases de datos a través de una red, sin tener que mantener físicamente los equipos.
- **IaaS (Infrastructure as a Service):** entrega infraestructura virtual, por ejemplo, máquinas virtuales, redes y almacenamiento. QuickLunch podría instalarse en una máquina virtual arrendada a un proveedor.
- **SaaS (Software as a Service):** ofrece una aplicación lista para utilizar por Internet, normalmente desde un navegador. QuickLunch podría funcionar como SaaS si se alojara y mantuviera como un servicio para sus usuarios.

En esta entrega, Django se ejecuta localmente y utiliza MariaDB/MySQL. Para publicarlo habría que elegir un proveedor, configurar el servidor y la base de datos, preparar respaldos y definir medidas de seguridad y disponibilidad.

## Marco jurídico chileno

QuickLunch utiliza cuentas de usuario y registra pedidos asociados a personas. Cuando se trabaja con información real, esos datos deben utilizarse para un propósito claro y protegerse contra accesos que no correspondan.

Las principales normas relacionadas con este proyecto son:

- **Constitución Política, artículo 19 N.º 4:** reconoce la protección de la vida privada y de los datos personales.
- **Ley N.º 19.628:** regula la protección de la vida privada y el tratamiento de datos personales.
- **Ley N.º 21.719:** actualiza las reglas sobre tratamiento de datos personales y crea la Agencia de Protección de Datos Personales. Su entrada en vigencia está fijada para el **15 de octubre de 2027**, según la modificación establecida por la Ley N.º 21.855.
- **Ley N.º 19.799:** regula los documentos electrónicos y la firma electrónica. Se incluye como referencia general; este módulo no implementa firma electrónica.

Para un uso real también habría que definir quién puede consultar los datos, durante cuánto tiempo se conservan, cómo se protegen las cuentas y qué hacer ante una solicitud o un incidente. Tener controles en el código ayuda, pero por sí solo no demuestra el cumplimiento de toda la normativa.

Fuentes oficiales para revisar estas normas:

- [Biblioteca del Congreso Nacional - Ley N.º 19.628](https://www.bcn.cl/leychile/navegar?idNorma=141599)
- [Biblioteca del Congreso Nacional - Ley N.º 21.719](https://www.bcn.cl/leychile/navegar?idNorma=1209272)
- [Biblioteca del Congreso Nacional - Ley N.º 21.855](https://www.bcn.cl/leychile/navegar?idNorma=1230520)
- [Biblioteca del Congreso Nacional - Ley N.º 19.799](https://www.bcn.cl/leychile/navegar?idNorma=196640)

Esta explicación se incluye como parte de la documentación académica y no reemplaza una revisión legal.

## Antes de entregar

Antes de enviar el proyecto, revisa lo siguiente:

1. Ejecutar `python manage.py check`.
2. Ejecutar `python manage.py test Cocinaapp` y guardar el resultado.
3. Comprobar en la base de datos que no existan pedidos activos repetidos por trabajador y fecha.
4. Comparar el consolidado que muestra la aplicación con la suma de los detalles guardados.
5. Adjuntar capturas de esas comprobaciones al informe EV4 y utilizar la plantilla indicada por el profesor.

Este README explica cómo instalar, ejecutar y probar el módulo. El informe EV4 y sus evidencias se entregan por separado.
