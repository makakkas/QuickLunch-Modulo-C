"""Modelos que guardan los productos, pedidos y movimientos de QuickLunch."""

from typing import Any

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models


class Producto(models.Model):
    """Producto que puede incluirse en uno o varios pedidos.

    Attributes:
        nombre: Nombre que se muestra en el catálogo.
        precio: Precio del producto en pesos chilenos.
        activo: Indica si el producto se puede seguir utilizando.
    """

    nombre = models.CharField(max_length=100)
    precio = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
    )
    activo = models.BooleanField(default=True)

    def clean(self) -> None:
        """Quita espacios del nombre y comprueba que no quede vacío.

        Raises:
            ValidationError: Si el nombre queda vacío.
        """
        super().clean()
        self.nombre = self.nombre.strip()

        if not self.nombre:
            raise ValidationError("El nombre del producto es obligatorio.")

    def __str__(self) -> str:
        """Devuelve el nombre del producto para mostrarlo en Django Admin."""
        return self.nombre


class Pedido(models.Model):
    """Pedido de un trabajador para una fecha de servicio.

    Attributes:
        usuario: Trabajador al que pertenece el pedido.
        fecha_servicio: Día en que se debe entregar la comida.
        fecha_hora_creacion: Momento en que se registró el pedido.
        estado: Indica si el pedido está confirmado o cancelado.
        estado_preparacion: Etapa en la que se encuentra la preparación.
    """

    ESTADOS_PEDIDO = [
        ("confirmado", "Confirmado"),
        ("cancelado", "Cancelado"),
    ]

    ESTADOS_PREPARACION = [
        ("pendiente", "Pendiente"),
        ("en_preparacion", "En preparación"),
        ("preparado", "Preparado"),
    ]

    usuario = models.ForeignKey(User, on_delete=models.PROTECT)
    fecha_servicio = models.DateField()
    fecha_hora_creacion = models.DateTimeField(auto_now_add=True)
    estado = models.CharField(
        max_length=20,
        choices=ESTADOS_PEDIDO,
        default="confirmado",
    )
    estado_preparacion = models.CharField(
        max_length=20,
        choices=ESTADOS_PREPARACION,
        default="pendiente",
    )

    def __str__(self) -> str:
        """Identifica el pedido con su número, trabajador y fecha."""
        return f"Pedido {self.id} - {self.usuario} - {self.fecha_servicio}"


class DetallePedido(models.Model):
    """Producto y cantidad que forman parte de un pedido.

    Attributes:
        pedido: Pedido al que pertenece el detalle.
        producto: Producto que se debe preparar.
        cantidad: Número de porciones solicitadas.
    """

    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.PROTECT,
        related_name="detalles",
    )
    producto = models.ForeignKey(
        Producto,
        on_delete=models.PROTECT,
        related_name="detalles",
    )
    cantidad = models.PositiveIntegerField(
        validators=[MinValueValidator(1)],
    )

    class Meta:
        """Evita agregar dos veces el mismo producto a un pedido."""

        constraints = [
            models.UniqueConstraint(
                fields=["pedido", "producto"],
                name="producto_unico_por_pedido",
            )
        ]

    def __str__(self) -> str:
        """Muestra la cantidad y el producto del detalle."""
        return f"{self.cantidad} x {self.producto}"


class EstadoPreparacion(models.Model):
    """Registro de un cambio de estado realizado sobre un pedido.

    Attributes:
        pedido: Pedido que tuvo el cambio.
        estado_anterior: Etapa en la que estaba antes del cambio.
        estado_nuevo: Etapa a la que pasó.
        usuario: Persona de Cocina que realizó la operación.
        fecha_hora: Momento en que se guardó el cambio.
        justificacion: Motivo escrito cuando se retrocede una etapa.
    """

    pedido = models.ForeignKey(
        Pedido,
        on_delete=models.PROTECT,
        related_name="historial_estados",
    )
    estado_anterior = models.CharField(
        max_length=20,
        choices=Pedido.ESTADOS_PREPARACION,
    )
    estado_nuevo = models.CharField(
        max_length=20,
        choices=Pedido.ESTADOS_PREPARACION,
    )
    usuario = models.ForeignKey(User, on_delete=models.PROTECT)
    fecha_hora = models.DateTimeField(auto_now_add=True)
    justificacion = models.TextField(blank=True)

    def save(self, *args: Any, **kwargs: Any) -> None:
        """Guarda el registro solo cuando se crea por primera vez.

        Raises:
            ValidationError: Si se intenta modificar un cambio ya guardado.
        """
        if self.pk:
            raise ValidationError("No se puede modificar un cambio guardado.")

        super().save(*args, **kwargs)

    def delete(self, *args: Any, **kwargs: Any) -> None:
        """Evita borrar un cambio del historial.

        Raises:
            ValidationError: Siempre, porque los cambios se deben conservar.
        """
        raise ValidationError("No se puede eliminar el historial de estados.")

    def __str__(self) -> str:
        """Resume el cambio de estado que quedó guardado."""
        return (
            f"Pedido {self.pedido_id}: "
            f"{self.estado_anterior} -> {self.estado_nuevo}"
        )


class Historial(models.Model):
    """Registro general de acciones realizadas dentro del módulo.

    Attributes:
        usuario: Cuenta que realizó la acción, si estaba identificada.
        entidad: Parte del sistema donde ocurrió la acción.
        accion: Descripción breve de lo que se hizo.
        fecha_hora: Momento en que se creó el registro.
    """

    usuario = models.ForeignKey(
        User,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
    )
    entidad = models.CharField(max_length=100)
    accion = models.CharField(max_length=100)
    fecha_hora = models.DateTimeField(auto_now_add=True)

    def save(self, *args: Any, **kwargs: Any) -> None:
        """Guarda el registro solo cuando se crea por primera vez.

        Raises:
            ValidationError: Si se intenta modificar un registro existente.
        """
        if self.pk:
            raise ValidationError("No se puede modificar un registro del historial.")

        super().save(*args, **kwargs)

    def delete(self, *args: Any, **kwargs: Any) -> None:
        """Evita borrar un registro del historial.

        Raises:
            ValidationError: Siempre, porque los registros se deben conservar.
        """
        raise ValidationError("No se puede eliminar un registro del historial.")

    def __str__(self) -> str:
        """Muestra quién realizó la acción y qué hizo."""
        return f"{self.usuario} - {self.accion}"
