# Guía rápida para explicar el código

## Cómo funciona una solicitud

1. El usuario abre una dirección, por ejemplo `/cocina/`.
2. `Cocinaapp/urls.py` identifica qué vista debe ejecutar.
3. `decorators.py` comprueba que el usuario haya iniciado sesión y pertenezca al grupo `Cocina`.
4. `views.py` recibe los datos, consulta la información y elige la página que se mostrará.
5. Cuando hay una regla de negocio, la vista llama a una función de `services.py`.
6. Los modelos de `models.py` guardan o consultan los datos de MySQL.
7. Django entrega la página HTML al navegador.

## Qué hace cada modelo

- `Producto`: guarda el nombre, precio y disponibilidad del producto.
- `Pedido`: guarda al trabajador, la fecha del servicio y los estados del pedido.
- `DetallePedido`: relaciona un pedido con un producto y guarda la cantidad solicitada.
- `EstadoPreparacion`: guarda cada cambio de preparación, quién lo hizo y cuándo.
- `Historial`: registra acciones generales, como el inicio de sesión y los cambios de estado.

## Funciones importantes

En `services.py`:

- `verificar_rol`: comprueba que el usuario esté autenticado y pertenezca al grupo indicado.
- `obtener_pedidos_confirmados`: busca los pedidos confirmados de una fecha y aplica el filtro de estado.
- `obtener_consolidado`: suma en la base de datos las cantidades agrupadas por producto.
- `cambiar_estado_pedido`: valida el cambio, guarda el nuevo estado y registra el historial.

En `views.py`:

- `lista_pedidos`: muestra los pedidos y los contadores del día.
- `consolidado_cocina`: muestra el total de porciones por producto.
- `actualizar_pedido`: recibe el nuevo estado y la justificación desde el formulario.
- `historial_pedido`: muestra los cambios de un pedido.
- `historial_operaciones`: muestra los cambios y acciones recientes.
- `LoginRegistrado`: inicia sesión y guarda el evento en el historial.

## Cómo explicar el cambio de estado

El sistema permite dos avances: `pendiente` a `en_preparacion` y `en_preparacion` a `preparado`. También permite volver un paso atrás, pero exige una justificación. Si el cambio no corresponde a esas opciones, o falta la justificación, se rechaza antes de guardar. Cuando es válido, se actualiza el pedido y se crean los registros de historial.

## Qué significa `transaction.atomic`

Es una protección de Django para guardar las operaciones relacionadas como una sola unidad. En este caso, el cambio del pedido y sus registros de historial se confirman juntos. Si ocurre un error durante el proceso, Django revierte la operación.
