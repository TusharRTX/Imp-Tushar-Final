from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.db.models import Sum
from .models import Inventario  # Asegúrate de que el import sea correcto

@receiver(post_save, sender=Inventario)
@receiver(post_delete, sender=Inventario)
def actualizar_stock_total_producto(sender, instance, **kwargs):
    """
    Se ejecuta automáticamente después de guardar o borrar en Inventario.
    """
    producto = instance.producto
    # Suma todas las existencias en todas las bodegas
    nuevo_total = Inventario.objects.filter(producto=producto).aggregate(
        total=Sum('cantidad')
    )['total'] or 0
    
    # Actualiza el campo cantidad_total en el Producto
    producto.cantidad_total = nuevo_total
    producto.save(update_fields=['cantidad_total'])