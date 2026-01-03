from django.urls import path
from . import views

urlpatterns = [
    path('menu', views.menu, name='menu'),
    path('crear2/', views.crear_producto2, name='crear_producto2'),
    path('categorias/', views.lista_categorias, name='categorias'),
    path('categoria/<int:id>/', views.productos_categoria, name='productos_categoria'),
    path('editar2/<int:id>/', views.editar_producto2, name='editar_producto2'),
    path('eliminar2/<int:id>/', views.eliminar_producto2, name='eliminar_producto2'),
    path('catalogo/', views.catalogo, name='catalogo'),

    # PDF
    path('catalogo/pdf/', views.preview_pdf, name='preview_pdf'),
]
