from django.urls import path
from . import views
from .views import cargar_imagenes, abrir_carpeta_output

urlpatterns = [
    path('menu', views.menu, name='menu'),
    path('crear2/', views.crear_producto2, name='crear_producto2'),
    path('categorias/', views.lista_categorias, name='categorias'),
    path('categoria/<int:id>/', views.productos_categoria, name='productos_categoria'),
    path('editar2/<int:id>/', views.editar_producto2, name='editar_producto2'),
    path('eliminar2/<int:id>/', views.eliminar_producto2, name='eliminar_producto2'),
    path('catalogo/', views.catalogo, name='catalogo'),
    path("categoriasadmin/", views.categorias_list, name="categorias_list"),
    path("categorias/eliminar/<int:categoria_id>/", views.eliminar_categoria, name="eliminar_categoria"),
    path("cargar-imagenes/", cargar_imagenes, name="cargar_imagenes"),
    path("abrir-output/", abrir_carpeta_output, name="abrir_output"),

    # PDF
    path('catalogo/pdf/', views.preview_pdf, name='preview_pdf'),
]
