from django import forms
from .models import Producto

class ProductoForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = ['codigo', 'codigo_barra', 'nombre', 'precio_costo', 'precio_detalle', 'precio_mayor', 'cantidad_total']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Campos que el usuario puede ignorar al crear manualmente
        self.fields['codigo_barra'].required = False
        self.fields['precio_costo'].required = False
        self.fields['precio_detalle'].required = False
        self.fields['precio_mayor'].required = False
        self.fields['cantidad_total'].required = False