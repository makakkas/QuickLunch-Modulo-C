# QuickLunch - Módulo C: Cocina y Producción

Proyecto de Ingeniería de Software de INACAP.

**Equipo C:** Francine Flores, Diego Carmona y Javier Briceño.  
**Tecnologías:** Python, Django, MariaDB/MySQL, HTML y CSS.

## ¿Qué hace este módulo?

Este repositorio contiene la parte de Cocina y Producción de QuickLunch. El personal de cocina puede revisar los pedidos confirmados de una fecha, consultar cuántas porciones debe preparar y actualizar el avance de cada pedido.

El módulo también guarda quién realizó cada cambio y permite revisar el historial de preparación. El acceso a estas pantallas está limitado a los usuarios que pertenecen al grupo `Cocina`.

## Funciones principales

- Inicio y cierre de sesión con usuarios de Django.
- Acceso a las páginas de cocina según el grupo del usuario.
- Consulta de pedidos confirmados por fecha y estado de preparación.
- Consolidado de porciones por producto. Los pedidos cancelados no se suman.
- Avance de `pendiente` a `en_preparacion` y luego a `preparado`.
- Retroceso de una etapa cuando se escribe una justificación.
- Registro de los cambios de estado y consulta de sus historiales.

## Tecnologías utilizadas

| Tecnología | Uso en el proyecto |
|---|---|
| Python | Lenguaje utilizado para las reglas del módulo. |
| Django | Maneja las rutas, vistas, modelos, usuarios y autenticación. |
| MariaDB / MySQL | Guarda los usuarios, productos, pedidos y sus movimientos. |
| HTML y CSS | Presentan las pantallas del módulo. |
| `mysqlclient` | Conecta Django con MariaDB o MySQL. |
| `python-dotenv` | Lee los datos de conexión desde el archivo `.env`. |

## Organización de los archivos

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
├── .env.example
├── .gitignore
├── base.sql
├── manage.py
├── README.md
└── requirements.txt
```

Los archivos más importantes para trabajar en el módulo son:

| Archivo | Qué se encuentra ahí |
|---|---|
| `models.py` | Los modelos Producto, Pedido, DetallePedido, EstadoPreparacion e Historial. |
| `views.py` | Las funciones que reciben las solicitudes del navegador y preparan lo que se muestra. |
| `services.py` | Las consultas del módulo, el cálculo del consolidado y las reglas para cambiar estados. |
| `decorators.py` | La comprobación de inicio de sesión y pertenencia al grupo requerido. |
| `tests.py` | Las pruebas de consultas, permisos, transiciones, carga de datos y concurrencia. |
| `cargar_datos_demo.py` | Los productos, usuarios y pedidos ficticios que se usan para probar el módulo. |
| `settings.py` | La conexión a la base de datos y el resto de la configuración de Django. |

## Requisitos para instalarlo en Linux

Se necesita Python 3.10 o superior, Git y una base de datos MySQL o MariaDB. Para trabajar con XAMPP, inicia sus servicios antes de ejecutar Django:

```bash
sudo /opt/lampp/lampp start
```

En Ubuntu o Debian instala los paquetes que se necesitan para crear el entorno virtual y la conexión con MariaDB:

```bash
sudo apt update
sudo apt install python3 python3-venv python3-dev build-essential pkg-config default-libmysqlclient-dev
```

## Instalación del proyecto

### 1. Descargar el repositorio

Copia la dirección HTTPS del repositorio de GitHub y úsala en el comando:

```bash
git clone URL_DEL_REPOSITORIO
cd QuickLunch-Modulo-C
```

Reemplaza `URL_DEL_REPOSITORIO` por la dirección real del repositorio.

### 2. Crear el entorno virtual

Desde la carpeta donde está `manage.py`, ejecuta:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Cuando el entorno esté activo, verás `(.venv)` al comienzo de la línea de la terminal.

### 3. Instalar las librerías

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 4. Crear la base de datos

Con XAMPP iniciado, abre phpMyAdmin en `http://localhost/phpmyadmin` y crea una base de datos llamada `cocina_bd`, con cotejamiento `utf8mb4_unicode_ci`.

También puedes crearla desde la terminal, usando el archivo incluido:

```bash
/opt/lampp/bin/mysql -u root < base.sql
```

`base.sql` crea la base de datos, pero no crea las tablas ni carga pedidos. Esas tareas se hacen desde Django.

### 5. Preparar las variables de entorno

Copia la plantilla:

```bash
cp .env.example .env
```

Abre `.env` y coloca los datos de tu instalación. Para un XAMPP local con el usuario `root` sin contraseña, la configuración suele quedar así:

```env
SECRET_KEY=pega_aqui_una_clave_generada_para_django
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost

DB_NAME=cocina_bd
DB_USER=root
DB_PASSWORD=
DB_HOST=127.0.0.1
DB_PORT=3306
```

Puedes generar una clave para el entorno local con:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Copia el resultado en `SECRET_KEY`. El archivo `.env` no se debe subir a GitHub porque contiene datos propios del equipo. La plantilla `.env.example` sí se incluye en el repositorio.

### 6. Crear las tablas

Las migraciones del proyecto ya están incluidas. Con el entorno virtual activo y MariaDB funcionando, ejecuta:

```bash
python manage.py check
python manage.py migrate
```

No hace falta ejecutar `makemigrations` al instalar el proyecto. Ese comando se usa cuando se modifica un modelo y se necesita crear una migración nueva.

### 7. Cargar los datos de demostración

```bash
python manage.py cargar_datos_demo
```

El comando crea:

- 45 productos de ejemplo, entre platos principales, ensaladas, acompañamientos, bebidas y postres.
- Dos cuentas del grupo `Cocina`.
- Tres cuentas del grupo `Trabajador`.
- 15 pedidos repartidos en cuatro fechas, con detalles y algunos cambios de preparación para mostrar el historial.

Los productos que aparecen en los pedidos de demostración mantienen sus nombres para que los detalles se relacionen con el catálogo. No hace falta importar otro SQL para agregar esos 45 productos: este comando ya carga el catálogo. Si se había importado antes el archivo de productos, los nombres existentes se reconocen y no se vuelven a insertar.

La carga se puede ejecutar más de una vez. Si ya existen pedidos asociados a las cuentas de demostración, no vuelve a crear otros 15. Los productos que falten se agregan; los que ya existen no se duplican ni se les cambia el precio. Antes de guardar los pedidos, el comando revisa que no haya más de un pedido activo por trabajador y fecha. Los pedidos cancelados no cuentan para esa regla.

El primer día está preparado para la comprobación que pidió el profesor: cada uno de los tres trabajadores tiene un pedido confirmado de dos porciones de `Pollo con arroz`, y además hay un pedido cancelado de cinco porciones. Al consultar el consolidado de ese día, el resultado debe ser **6 porciones**.

Si necesitas volver a cargar desde cero los pedidos de demostración, puedes ejecutar:

```bash
python manage.py cargar_datos_demo --reiniciar
```

Esta opción elimina los pedidos asociados a `trabajador_demo1`, `trabajador_demo2` y `trabajador_demo3`, junto con sus detalles y registros de preparación, y luego los crea otra vez. No elimina pedidos de otros usuarios ni productos del catálogo. Úsala solo si quieres reemplazar los datos de esas cuentas de prueba.

Las cuentas de demostración son para uso local. El comando deja sus contraseñas en los valores que aparecen en la tabla de abajo.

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

Estas contraseñas son conocidas porque se usan para probar el proyecto. No se deben ocupar en una instalación publicada ni en cuentas reales.

## Cómo está organizado el código

Separamos las tareas para que cada archivo tenga una responsabilidad clara:

- `models.py` describe qué información se guarda y cómo se relaciona.
- `views.py` recibe las solicitudes, consulta los servicios y devuelve una página.
- `services.py` contiene las reglas que no dependen de una pantalla en particular. Por ejemplo, valida los cambios de estado y calcula las porciones.
- `decorators.py` protege las páginas que solo puede utilizar Cocina.
- `tests.py` comprueba que las reglas sigan funcionando cuando se hacen cambios al código.

En los archivos Python se usan nombres `snake_case` para variables y funciones, y `PascalCase` para las clases. Las constantes se escriben en mayúsculas. Las funciones principales tienen anotaciones de tipos y docstrings que explican para qué sirven, qué reciben y qué devuelven. Los comentarios se dejan para explicar decisiones que no se entienden solo leyendo la instrucción.

Por ejemplo, una función del servicio indica qué fecha recibe y qué información entrega:

```python
def obtener_consolidado(fecha: date) -> QuerySet:
    """Suma las porciones de cada producto para una fecha.

    Args:
        fecha: Día de servicio que se va a resumir.

    Returns:
        Filas con el nombre y la cantidad total de cada producto.
    """
```

## Relación entre los datos

El pedido es el registro principal. Cada pedido puede tener varios detalles de productos y varios cambios de preparación. En cada cambio también se guarda el usuario de Cocina que lo realizó.

```mermaid
erDiagram
    User ||--o{ Pedido : crea
    Pedido ||--|{ DetallePedido : contiene
    Producto ||--o{ DetallePedido : aparece_en
    Pedido ||--o{ EstadoPreparacion : registra
    User ||--o{ EstadoPreparacion : realiza
    User o|--o{ Historial : genera
```

## Reglas que debe respetar el módulo

1. **Pedidos confirmados:** son los que aparecen en la lista de cocina y se consideran en el consolidado.
2. **Pedidos cancelados:** siguen guardados para mantener el registro, pero no se suman ni se pueden modificar desde el módulo.
3. **RN01:** una persona no debe tener más de un pedido activo para la misma fecha de servicio. Los pedidos cancelados no cuentan como activos. El comando de demostración comprueba esta regla antes y después de cargar los datos.
4. **Avance:** el orden permitido es `pendiente` → `en_preparacion` → `preparado`. No se permite saltar una etapa.
5. **Retroceso:** solo se puede volver a la etapa anterior y hay que escribir el motivo.
6. **Historial:** cada cambio guarda el estado anterior, el nuevo estado, el usuario, la fecha y la justificación cuando corresponde.
7. **Permisos:** las páginas de cocina requieren una sesión iniciada y pertenecer al grupo `Cocina`.

El módulo C consulta y trabaja con los pedidos que ya existen. La creación y confirmación de pedidos corresponde al módulo que se encarga de esa parte del sistema.

### Revisar RN01 desde phpMyAdmin

Esta consulta agrupa los pedidos activos por trabajador y fecha. Para cumplir RN01, no debería devolver filas:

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

Cambia la fecha del ejemplo por el día que estés revisando. La suma debe coincidir con la pantalla de consolidado:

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

## Cambios de estado y manejo de errores

La función `cambiar_estado_pedido` trabaja dentro de una transacción. Primero comprueba el usuario y el estado actual del pedido. Luego guarda el movimiento, actualiza el pedido y registra la acción general.

Si una de esas operaciones falla, la transacción revierte los cambios. De esta forma no queda el pedido actualizado sin su registro correspondiente.

La consulta del pedido utiliza `select_for_update()` para bloquear esa fila mientras se realiza el cambio. Las tablas deben usar InnoDB, que es el motor transaccional habitual cuando Django crea las tablas con MySQL/MariaDB. En ese caso, una segunda solicitud sobre el mismo pedido espera a que termine la primera. Cuando continúa, vuelve a comprobar el estado y rechaza un cambio que ya no corresponde.

## Pruebas

Con la base de datos disponible y las dependencias instaladas, ejecuta:

```bash
python manage.py test Cocinaapp
```

Entre los escenarios que se prueban están:

- Tres trabajadores con dos porciones confirmadas cada uno y un pedido cancelado de cinco porciones. El consolidado debe mostrar **seis porciones**.
- Una fecha que no tiene pedidos.
- El rechazo de un salto directo de `pendiente` a `preparado`.
- La obligación de justificar un retroceso.
- El bloqueo de pedidos cancelados.
- La reversión de la transacción si falla el registro del historial.
- El acceso de Cocina y el rechazo de usuarios Trabajador.
- La protección de los registros del historial.
- La carga de los productos y pedidos de demostración sin duplicarlos.
- El ejemplo de seis porciones, dejando fuera el pedido cancelado de cinco.
- La opción `--reiniciar`, que reemplaza solo los pedidos de las cuentas de demostración.

También se agregó una prueba con dos solicitudes simultáneas sobre el mismo pedido. Para ejecutarla por separado:

```bash
python manage.py test Cocinaapp.tests.CocinaConcurrenciaTests
```

Esa prueba necesita MySQL o MariaDB con bloqueo de filas. Si se ejecuta usando SQLite, Django la omite porque ese motor no ofrece el mismo comportamiento de `select_for_update()`.

## Cloud Computing, SaaS e IaaS

Estos términos describen distintas maneras de utilizar recursos tecnológicos. El hecho de que QuickLunch se pueda ejecutar en un equipo local no significa que ya esté publicado en la nube.

- **Cloud Computing:** uso de servidores, almacenamiento, bases de datos u otros recursos informáticos a través de una red, sin tener que administrar físicamente los equipos donde funcionan.
- **IaaS (Infrastructure as a Service):** entrega infraestructura virtual, como máquinas virtuales, redes y almacenamiento. Una alternativa para QuickLunch sería arrendar una máquina virtual para ejecutar Django y administrar allí sus servicios.
- **SaaS (Software as a Service):** entrega una aplicación lista para utilizar por Internet, normalmente desde un navegador. QuickLunch podría ofrecerse de esta forma si se aloja y mantiene como un servicio para sus usuarios.

En esta entrega Django se ejecuta localmente y utiliza una base de datos MariaDB/MySQL. Para realizar un despliegue real habría que elegir un proveedor, configurar el servidor, respaldos, seguridad, disponibilidad y administración de la base de datos.

## Marco jurídico chileno relacionado con el módulo

QuickLunch trabaja con cuentas de usuario y pedidos asociados a personas. Si se utiliza con información real, se deben proteger esos datos y limitar su uso a los fines informados a quienes los entregan.

Como referencias generales para el proyecto:

- **Constitución Política, artículo 19 N.º 4:** reconoce la protección de la vida privada y de los datos personales.
- **Ley N.º 19.628:** regula la protección de la vida privada y el tratamiento de datos personales.
- **Ley N.º 21.719:** actualiza las normas sobre tratamiento de datos personales y crea la Agencia de Protección de Datos Personales. Su entrada en vigor quedó fijada para el 15 de octubre de 2027 por la modificación establecida en la Ley N.º 21.855.
- **Ley N.º 19.799:** regula los documentos electrónicos y la firma electrónica. Se menciona como referencia general; este módulo no implementa firma electrónica.

En una instalación real también se debe definir quién puede consultar los datos, cuánto tiempo se conservan, cómo se protegen las cuentas y qué procedimiento se seguirá ante una solicitud o un incidente. Tener controles en el código no demuestra por sí solo que una organización cumpla toda la normativa.

Fuentes oficiales para consultar el texto legal:

- [Biblioteca del Congreso Nacional - Ley N.º 19.628](https://www.bcn.cl/leychile/navegar?idNorma=141599)
- [Biblioteca del Congreso Nacional - Ley N.º 21.719](https://www.bcn.cl/leychile/navegar?idNorma=1209272)
- [Biblioteca del Congreso Nacional - Ley N.º 21.855](https://www.bcn.cl/leychile/navegar?idNorma=1230520)
- [Biblioteca del Congreso Nacional - Ley N.º 19.799](https://www.bcn.cl/leychile/navegar?idNorma=196640)

Esta sección sirve como referencia para la documentación académica; no reemplaza una revisión legal.

## Antes de entregar

Antes de enviar el proyecto, conviene:

1. Ejecutar `python manage.py check`.
2. Ejecutar las pruebas con `python manage.py test Cocinaapp` y guardar el resultado.
3. Comprobar en la base de datos que no haya grupos de pedidos activos repetidos por trabajador y fecha.
4. Comparar manualmente el consolidado con los detalles de los pedidos.
5. Adjuntar capturas de esas comprobaciones al informe EV4 y usar la plantilla indicada por el docente.

El README explica cómo instalar y probar el repositorio, pero no reemplaza el informe de evaluación ni las evidencias que se deben entregar por separado.
