from django.db import models

class Bodega(models.Model):
    nombre = models.CharField(max_length=100)

    def __str__(self):
        return self.nombre


from django.db import models

from django.db import models

class Producto(models.Model):
    codigo = models.CharField(max_length=50, unique=True)  # interno (SKU)
    codigo_barra = models.CharField(max_length=50, unique=True, null=True, blank=True)

    nombre = models.CharField(max_length=200)

    # Añadimos null=True, blank=True y default=0 para que el Excel y el Form manual no den error
    precio_costo = models.DecimalField(max_digits=10, decimal_places=2, default=0, null=True, blank=True)
    precio_detalle = models.DecimalField(max_digits=10, decimal_places=2, default=0, null=True, blank=True)
    precio_mayor = models.DecimalField(max_digits=10, decimal_places=2, default=0, null=True, blank=True)

    cantidad_total = models.IntegerField(default=0, blank=True)

    def stock_total(self):
        # Suma lo que hay físicamente en todas las bodegas
        return sum(inv.cantidad for inv in self.inventarios.all())

    def distribuido_en_bodegas(self):
        # Mantenemos este método para claridad en los templates
        return self.stock_total()

    def __str__(self):
        return self.nombre


class Inventario(models.Model):
    producto = models.ForeignKey(Producto, on_delete=models.CASCADE, related_name='inventarios')
    bodega = models.ForeignKey(Bodega, on_delete=models.CASCADE)
    cantidad = models.IntegerField(default=0)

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
    producto_codigo_barra = models.CharField(max_length=100, null=True, blank=True)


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

from django.db import models

from decimal import Decimal

from django.db import models
from decimal import Decimal

class VentaLocal(models.Model):
    TIPOS_PAGO = [
        ('efectivo_boleta', 'Efectivo Boleta'),
        ('tarjeta', 'Tarjeta'),
        ('efectivo_sin_boleta', 'Efectivo Sin Boleta'),
        ('factura_tarjeta', 'Factura Tarjeta'),
        ('factura_efectivo', 'Factura Efectivo'),
        ('transferencia', 'Transferencia'),
    ]

    fecha = models.DateTimeField(auto_now_add=True, db_index=True)
    
    # Precios para control de descuentos
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0, help_text="Suma de productos sin descuento")
    descuento = models.DecimalField(max_digits=12, decimal_places=2, default=0, help_text="Monto descontado manualmente")
    total = models.DecimalField(max_digits=12, decimal_places=2, default=0, help_text="Monto final pagado")

    tipo_pago = models.CharField(max_length=30, choices=TIPOS_PAGO, default='efectivo_boleta')

    def __str__(self):
        return f"Venta #{self.id} - Total: ${self.total}"

    def folio(self):
        return f"V-{self.fecha.strftime('%Y%m%d')}-{self.id}"

    class Meta:
        ordering = ['-fecha']

class VentaLocalDetalle(models.Model):
    venta = models.ForeignKey(VentaLocal, related_name='detalles', on_delete=models.CASCADE)
    producto = models.ForeignKey('Producto', on_delete=models.SET_NULL, null=True, blank=True)
    producto_nombre = models.CharField(max_length=200)
    producto_codigo = models.CharField(max_length=50)
    producto_codigo_barra = models.CharField(max_length=100, null=True, blank=True)
    cantidad = models.PositiveIntegerField()
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)

# En models.py, dentro de VentaLocalDetalle
    def subtotal(self):
        from decimal import Decimal
        return Decimal(self.cantidad) * self.precio_unitario


class LogMovimientoStock(models.Model):
    TIPO_MOVIMIENTO = [
        ('INGRESO', 'Ingreso de Stock'),
        ('VENTA', 'Venta de Bodega'), # Podemos usarlo para lo anterior también
    ]
    
    fecha = models.DateTimeField(auto_now_add=True)
    producto_nombre = models.CharField(max_length=255) # Snapshot del nombre
    producto_codigo = models.CharField(max_length=100) # Snapshot del código
    bodega_nombre = models.CharField(max_length=255)   # Snapshot de la bodega
    cantidad_añadida = models.IntegerField()
    stock_antes = models.IntegerField()
    stock_despues = models.IntegerField()
    tipo = models.CharField(max_length=20, choices=TIPO_MOVIMIENTO, default='INGRESO')
    usuario = models.CharField(max_length=100, null=True, blank=True) # Opcional: quién lo hizo

    def __str__(self):
        return f"{self.fecha.strftime('%d/%m/%Y')} - {self.producto_nombre} (+{self.cantidad_añadida})"
