# QuickLunch - Módulo C: Cocina v1.0-EV3.

Aplicación web para que el personal de cocina consulte los pedidos confirmados, calcule las porciones que debe preparar y actualice el estado de preparación.

## Requisitos

- Python instalado.
- XAMPP con MySQL iniciado.
- Una base de datos llamada `cocina_bd`.

## Instalación en Windows

1. Abre una terminal en la carpeta del proyecto.
2. Crea y activa un entorno virtual:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

3. Instala las librerías:

```powershell
pip install -r requirements.txt
```

4. En phpMyAdmin crea la base de datos `cocina_bd`.
5. Copia `.env.example` y llama al nuevo archivo `.env`:

```powershell
Copy-Item .env.example .env
```

6. Ejecuta las migraciones y carga los datos de demostración:

```powershell
python manage.py migrate
python manage.py cargar_datos_demo
```

7. Inicia el servidor:

```powershell
python manage.py runserver
```

Abre `http://127.0.0.1:8000/` en el navegador.

## Usuarios de demostración

| Usuario | Contraseña | Permiso |
|---|---|---|
| `cocina_demo1` | `DemoCocina2026!` | Puede entrar al módulo Cocina |
| `cocina_demo2` | `DemoCocina2026!` | Puede entrar al módulo Cocina |
| `trabajador_demo1` | `DemoTrabajador2026!` | No puede entrar al módulo Cocina |
| `trabajador_demo2` | `DemoTrabajador2026!` | No puede entrar al módulo Cocina |
| `trabajador_demo3` | `DemoTrabajador2026!` | No puede entrar al módulo Cocina |

## Archivos principales

| Archivo | Para qué sirve |
|---|---|
| `Cocinaapp/models.py` | Define las tablas y sus relaciones. |
| `Cocinaapp/views.py` | Recibe las solicitudes del navegador y muestra las páginas. |
| `Cocinaapp/services.py` | Contiene las reglas para consultar pedidos y cambiar sus estados. |
| `Cocinaapp/decorators.py` | Comprueba que el usuario pertenezca al grupo Cocina. |
| `Cocinaapp/urls.py` | Conecta las direcciones del módulo con sus vistas. |
| `Cocinaapp/templates/Cocinaapp/` | Contiene las páginas HTML. |
| `Cocinaapp/static/Cocinaapp/cocina.css` | Contiene los estilos visuales. |
| `modulo_cocina/settings.py` | Configura Django y la conexión a MySQL. |

## Reglas principales

- Cocina solo ve pedidos confirmados.
- Los pedidos cancelados se mantienen guardados, pero no aparecen en la lista ni en el consolidado.
- El consolidado suma las cantidades de cada producto para la fecha elegida.
- Los estados avanzan así: `pendiente` → `en_preparacion` → `preparado`.
- Para retroceder un estado, Cocina debe escribir una justificación.
- Cada cambio queda registrado con el usuario, los estados y la fecha y hora.

## Pruebas

Para ejecutar las pruebas automatizadas:

```powershell
python manage.py test Cocinaapp
```

## Diagramas incluidos

En `diagramas_drawio/` se mantienen solo los tres diagramas principales: modelo de datos, actividad y casos de uso. Se pueden abrir y editar con draw.io.
