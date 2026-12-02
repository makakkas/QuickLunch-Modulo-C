from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError


class Producto(models.Model):
    nombre = models.CharField(max_length=100)
    precio = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    activo = models.BooleanField(default=True)

    def clean(self):
        self.nombre = self.nombre.strip()
        if not self.nombre:
            raise ValidationError("El nombre del producto es obligatorio.")

    def __str__(self):
        return self.nombre


class Pedido(models.Model):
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
    estado = models.CharField(max_length=20, choices=ESTADOS_PEDIDO, default="confirmado")
    estado_preparacion = models.CharField(
        max_length=20,
        choices=ESTADOS_PREPARACION,
        default="pendiente"
    )

    def __str__(self):
        return f"Pedido {self.id} - {self.usuario} - {self.fecha_servicio}"


class DetallePedido(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.PROTECT, related_name="detalles")
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT, related_name="detalles")
    cantidad = models.PositiveIntegerField(validators=[MinValueValidator(1)])

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["pedido", "producto"],
                name="producto_unico_por_pedido"
            )
        ]

    def __str__(self):
        return f"{self.cantidad} x {self.producto}"


class EstadoPreparacion(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.PROTECT, related_name="historial_estados")
    estado_anterior = models.CharField(max_length=20, choices=Pedido.ESTADOS_PREPARACION)
    estado_nuevo = models.CharField(max_length=20, choices=Pedido.ESTADOS_PREPARACION)
    usuario = models.ForeignKey(User, on_delete=models.PROTECT)
    fecha_hora = models.DateTimeField(auto_now_add=True)
    justificacion = models.TextField(blank=True)

    def save(self, *args, **kwargs):
        if self.pk:
            raise ValidationError("No se puede modificar un cambio guardado.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("No se puede eliminar el historial de estados.")

    def __str__(self):
        return f"Pedido {self.pedido_id}: {self.estado_anterior} -> {self.estado_nuevo}"


class Historial(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.PROTECT, null=True, blank=True)
    entidad = models.CharField(max_length=100)
    accion = models.CharField(max_length=100)
    fecha_hora = models.DateTimeField(auto_now_add=True)

    def save(self, *args, **kwargs):
        if self.pk:
            raise ValidationError("No se puede modificar un registro del historial.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("No se puede eliminar un registro del historial.")

    def __str__(self):
        return f"{self.usuario} - {self.accion}"
