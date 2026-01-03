from django.db import models

class Bodega(models.Model):
    nombre = models.CharField(max_length=100)

    def __str__(self):
        return self.nombre


from django.db import models

from django.db import models

class Producto(models.Model):
    codigo = models.CharField(max_length=50, unique=True)
    nombre = models.CharField(max_length=200)
    precio_costo = models.DecimalField(max_digits=10, decimal_places=2)
    cantidad_total = models.PositiveIntegerField(default=0)  

    def save(self, *args, **kwargs):
        """Guardado simple, sin lógica de stock disponible."""
        super().save(*args, **kwargs)

    def stock_total(self):
        """Stock actual sumando todo el inventario en bodegas."""
        return sum(inv.cantidad for inv in self.inventarios.all())
    
    def distribuido_en_bodegas(self):
        """Alias para compatibilidad, suma de inventarios."""
        return self.stock_total()

    def __str__(self):
        return self.nombre


class Inventario(models.Model):
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, related_name='inventarios')
    bodega = models.ForeignKey(Bodega, on_delete=models.CASCADE)
    cantidad = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.producto.nombre} en {self.bodega.nombre}"


class Traslado(models.Model):
    producto = models.ForeignKey(
        Producto,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )


    # snapshot (duplicado controlado)
    producto_nombre = models.CharField(max_length=200, null=True, blank=True)
    producto_codigo = models.CharField(max_length=50, null=True, blank=True)


    bodega_origen = models.ForeignKey(
        Bodega, related_name='traslados_origen', on_delete=models.CASCADE
    )
    bodega_destino = models.ForeignKey(
        Bodega, related_name='traslados_destino', on_delete=models.CASCADE
    )

    cantidad = models.PositiveIntegerField()
    precio_costo = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    fecha_traslado = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return (
            f"Traslado {self.cantidad} unidades de {self.producto_nombre} "
            f"de {self.bodega_origen.nombre} a {self.bodega_destino.nombre}"
        )


class VentaBodega(models.Model):
    producto = models.ForeignKey(
        Producto,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )


    # snapshot (duplicado controlado)
    producto_nombre = models.CharField(max_length=200, null=True, blank=True)
    producto_codigo = models.CharField(max_length=50, null=True, blank=True)


    bodega = models.ForeignKey(Bodega, on_delete=models.CASCADE)
    cantidad = models.PositiveIntegerField()
    precio_costo = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    fecha_venta = models.DateTimeField(auto_now_add=True)

    def total(self):
        return self.precio_costo * self.cantidad

    def __str__(self):
        return (
            f"{self.cantidad} unidades de {self.producto_nombre} "
            f"vendidas desde {self.bodega.nombre} "
            f"el {self.fecha_venta.strftime('%Y-%m-%d')}"
        )


