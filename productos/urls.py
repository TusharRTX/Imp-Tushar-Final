from django.urls import path
from . import views
from django.conf import settings
from django.conf.urls.static import static
from django.conf import settings
from django.conf.urls.static import static
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path
from . import views

urlpatterns = [
    path('', views.lista_productos, name='lista_productos'),  # Vista para listar productos
    path('', views.lista_productos, name='productos'),  # Aquí el nombre debe coincidir con el usado en reverse
    path('crear/', views.crear_producto, name='crear_producto'),  # Vista para crear un nuevo producto
    path('cargar_productos/', views.cargar_productos, name='cargar_productos'),
    path('<int:producto_id>/asignar/', views.asignar_producto, name='asignar_producto'),  # Asignar producto a bodegas
    path('ventas-local/', views.ventas_local, name='ventas_local'),

    # Rutas para bodegas
    path('bodegas/', views.lista_bodegas, name='lista_bodegas'),  # Vista para listar bodegas
    path('bodegas/crear/', views.crear_bodega, name='crear_bodega'),  # Vista para crear una nueva bodega
    path('bodegas/<int:bodega_id>/', views.productos_en_bodega, name='productos_en_bodega'),  # Vista para ver productos en bodega

    # Rutas para traslados
    path('traslados/', views.traslado_list, name='traslado_list'),  # Vista para listar traslados
    path('traslados/nuevo/', views.realizar_traslado, name='realizar_traslado'),  # Vista para realizar un traslado entre bodegas

    path('productos/<int:producto_id>/eliminar/', views.eliminar_producto, name='eliminar_producto'),
    path('productos/<int:producto_id>/editar/', views.editar_producto, name='editar_producto'),

    path('verificar-configuracion/', views.verificar_configuracion, name='verificar_configuracion'),
    path('verificar-archivo/', views.verificar_archivo, name='verificar_archivo'),

    path('ventas/bodega/', views.ventas_bodega, name='ventas_bodega'),
    path('ventas/bodega/logs/', views.logs_ventas_bodega, name='logs_ventas_bodega'),

    path('ventas/logs-local/', views.logs_venta_local, name='logs_venta_local'),

    path('stock/agregar/', views.agregar_stock, name='agregar_stock'),
    path('stock/historial/', views.historial_stock, name='historial_stock'),
    path('api/obtener-stock/<int:producto_id>/', views.obtener_stock_producto, name='obtener_stock_producto'),


    # path('panel-admin/', views.admin_central, name='admin_central'),
    path('panel-admin/', views.admin_central, name='admin_central'),
    
    # Acciones de anulación
    path('panel-admin/anular-local/<int:pk>/', views.anular_venta_local, name='anular_venta_local'),
    path('panel-admin/anular-bodega/<int:pk>/', views.anular_venta_bodega, name='anular_venta_bodega'),
    path('panel-admin/anular-traslado/<int:pk>/', views.anular_traslado, name='anular_traslado'),
    path('panel-admin/anular-ingreso/<int:pk>/', views.anular_ingreso, name='anular_ingreso'),
    
    # Edición
    path('panel-admin/editar-local/<int:pk>/', views.editar_venta_local, name='editar_venta_local'),
    # --- RUTAS DE ADMINISTRACIÓN SEPARADAS ---
    path('panel-admin/ventas-local/', views.admin_ventas_local, name='admin_ventas_local'),
    path('panel-admin/ventas-bodega/', views.admin_ventas_bodega, name='admin_ventas_bodega'),
    path('panel-admin/traslados/', views.admin_traslados, name='admin_traslados'),
    path('panel-admin/historial-stock/', views.admin_historial_stock, name='admin_historial_stock'),


] 

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)



