from django.db import models

class Bodega(models.Model):
    nombre = models.CharField(max_length=100)

    def __str__(self):
        return self.nombre


class Producto(models.Model):
    codigo = models.CharField(max_length=50, unique=True)
    nombre = models.CharField(max_length=200)
    precio_costo = models.DecimalField(max_digits=10, decimal_places=2)
    cantidad_total = models.PositiveIntegerField(default=0)
    cantidad_no_distribuida = models.PositiveIntegerField(default=0)

    def save(self, *args, **kwargs):
        if not self.pk or self.cantidad_no_distribuida == 0:
            self.cantidad_no_distribuida = self.cantidad_total - self.distribuido_en_bodegas()
        super().save(*args, **kwargs)

    def distribuido_en_bodegas(self):
        if not self.pk:
            return 0
        return sum(inventario.cantidad for inventario in self.inventarios.all())

    def __str__(self):
        return self.nombre





class Inventario(models.Model):
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, related_name='inventarios')
    bodega = models.ForeignKey(Bodega, on_delete=models.CASCADE)
    cantidad = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.producto.nombre} en {self.bodega.nombre}"


class Traslado(models.Model):
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE)
    bodega_origen = models.ForeignKey(Bodega, related_name='traslados_origen', on_delete=models.CASCADE)
    bodega_destino = models.ForeignKey(Bodega, related_name='traslados_destino', on_delete=models.CASCADE)
    cantidad = models.PositiveIntegerField()
    precio_costo = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    fecha_traslado = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Traslado {self.cantidad} unidades de {self.producto.nombre} de {self.bodega_origen.nombre} a {self.bodega_destino.nombre}"

class VentaBodega(models.Model):
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE)
    bodega = models.ForeignKey(Bodega, on_delete=models.CASCADE)
    cantidad = models.PositiveIntegerField()
    precio_costo = models.DecimalField(max_digits=10, decimal_places=2, default=0)  # 👈 Añadir este campo
    fecha_venta = models.DateTimeField(auto_now_add=True)

    def total(self):
        return self.precio_costo * self.cantidad

    def __str__(self):
        return f"{self.cantidad} unidades de {self.producto.nombre} vendidas desde {self.bodega.nombre} el {self.fecha_venta.strftime('%Y-%m-%d')}"

