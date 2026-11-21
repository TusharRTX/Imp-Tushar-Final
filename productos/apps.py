from django.apps import AppConfig

class ProductosConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'productos'

    def ready(self):
        # Este import es el que "activa" el archivo signals.py 
        # cuando se inicia el servidor de Django.
        import productos.signals
