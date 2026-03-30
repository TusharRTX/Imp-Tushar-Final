from django import forms
from .models import Producto

class ProductoForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = [
            'codigo',
            'codigo_barra',
            'nombre',
            'precio_costo',
            'precio_detalle',
            'precio_mayor',
            'cantidad_total'
        ]