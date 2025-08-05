from pyexpat.errors import messages
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from .models import Producto, Bodega, Inventario, Traslado
from .forms import ProductoForm
from django.contrib import messages
from django import template
from django.shortcuts import get_object_or_404, render
from .models import Producto, Inventario, Bodega
from django.contrib import messages  # Importar messages correctamente
from django.shortcuts import get_object_or_404, render, redirect
from .models import Producto, Inventario, Bodega
from django.http import HttpResponseRedirect
from django.urls import reverse
from productos import models
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import render, redirect
from django.contrib import messages
from .forms import ProductoForm
from .models import Producto
import pandas as pd


def lista_productos(request):
    query = request.GET.get('q', '')  # Capturar el término de búsqueda
    if query:
        # Filtrar productos por coincidencia en código o nombre (insensible a mayúsculas)
        productos = Producto.objects.filter(
            Q(nombre__icontains=query) | Q(codigo__icontains=query)
        )
    else:
        productos = Producto.objects.all()  # Si no hay búsqueda, mostrar todos los productos

    return render(request, 'productos/lista_productos.html', {
        'productos': productos,  # Productos filtrados o todos
    })


def crear_producto(request):
    if request.method == 'POST' and 'archivo_excel' not in request.FILES:
        # Crear producto manualmente
        form = ProductoForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Producto creado exitosamente.")
            return redirect('lista_productos')
    else:
        form = ProductoForm()
    return render(request, 'productos/crear_producto.html', {'form': form})

def cargar_productos(request):
    if request.method == 'POST':
        archivo_excel = request.FILES.get('archivo_excel')
        if archivo_excel:
            try:
                df = pd.read_excel(archivo_excel)
                for _, row in df.iterrows():
                    Producto.objects.create(
                        codigo=row['codigo'],
                        nombre=row['nombre'],
                        precio_costo=row['precio_costo'],
                        cantidad_total=row['cantidad_total']
                    )
                messages.success(request, "Productos cargados exitosamente.")
                return redirect('lista_productos')
            except Exception as e:
                messages.error(request, f"Error al cargar productos: {e}")
                return redirect('crear_producto')
    return redirect('crear_producto')



# Vista para asignar un producto a las bodegas
def asignar_producto(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)
    bodegas = Bodega.objects.all()

    # Crear una lista de tuplas (bodega, cantidad) para facilitar el acceso en la plantilla
    inventario_bodegas = []
    for bodega in bodegas:
        inventario = producto.inventarios.filter(bodega=bodega).first()
        cantidad = inventario.cantidad if inventario else 0
        inventario_bodegas.append((bodega, cantidad))  # Añadir bodega y su cantidad al listado

    if request.method == "POST":
        total_asignado = 0
        asignaciones = {}

        # Procesar las cantidades asignadas por cada bodega
        for bodega in bodegas:
            cantidad = int(request.POST.get(f"bodega_{bodega.id}", 0))
            total_asignado += cantidad
            asignaciones[bodega] = cantidad

        # Validar que no se exceda el total disponible
        if total_asignado > producto.cantidad_no_distribuida:
            error = "La cantidad total asignada excede el stock disponible."
            return render(request, 'productos/asignar_producto.html', {
                'producto': producto,
                'bodegas': bodegas,
                'inventario_bodegas': inventario_bodegas,
                'error': error,
            })

        # Actualizar el inventario en las bodegas
        for bodega, cantidad in asignaciones.items():
            if cantidad > 0:
                inventario, created = producto.inventarios.get_or_create(bodega=bodega)
                inventario.cantidad += cantidad
                inventario.save()

        # Actualizar el total distribuido del producto
        producto.cantidad_no_distribuida -= total_asignado  # Decrementar la cantidad no distribuida
        producto.save()

        # Mensaje de éxito
        messages.success(request, "Asignación realizada correctamente.")
        return HttpResponseRedirect(reverse('productos'))  # Redirigir a la vista de productos

    return render(request, 'productos/asignar_producto.html', {
        'producto': producto,
        'bodegas': bodegas,
        'inventario_bodegas': inventario_bodegas,  # Pasar la lista de tuplas al template
    })



# Vista para crear bodegas
def crear_bodega(request):
    if request.method == 'POST':
        nombre = request.POST['nombre']
        Bodega.objects.create(nombre=nombre)
        return redirect('lista_bodegas')
    return render(request, 'bodegas/crear_bodega.html')

# Vista para listar bodegas
def lista_bodegas(request):
    bodegas = Bodega.objects.all()
    return render(request, 'bodegas/lista_bodegas.html', {'bodegas': bodegas})

# Vista para ver los productos en cada bodega
def productos_en_bodega(request, bodega_id):
    bodega = get_object_or_404(Bodega, id=bodega_id)
    inventarios = Inventario.objects.filter(bodega=bodega)
    return render(request, 'bodegas/productos_en_bodega.html', {'bodega': bodega, 'inventarios': inventarios})

# views.py de la aplicación productos
from django.shortcuts import render
from .models import Traslado

# Vista para listar los traslados
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Producto, Bodega, Inventario, Traslado

def realizar_traslado(request):
    query = request.GET.get('q', '')  # Obtener término de búsqueda
    producto_id = request.GET.get('producto_id')  # Producto seleccionado

    productos = None
    producto_seleccionado = None
    inventarios = []  # Lista de inventarios del producto
    bodegas = Bodega.objects.all()

    if query:
        # Buscar productos por coincidencia en nombre o código
        productos = Producto.objects.filter(
            Q(nombre__icontains=query) | Q(codigo__icontains=query)
        )

    if producto_id:
        # Obtener el producto seleccionado por ID
        producto_seleccionado = get_object_or_404(Producto, id=producto_id)
        # Obtener los inventarios del producto seleccionado en todas las bodegas
        inventarios = Inventario.objects.filter(producto=producto_seleccionado)

    if request.method == 'POST':
        # Manejar el traslado
        producto_id = request.POST.get('producto_id')
        bodega_origen_id = request.POST.get('bodega_origen')
        bodega_destino_id = request.POST.get('bodega_destino')
        cantidad = int(request.POST.get('cantidad'))

        producto = get_object_or_404(Producto, id=producto_id)
        bodega_origen = get_object_or_404(Bodega, id=bodega_origen_id)
        bodega_destino = get_object_or_404(Bodega, id=bodega_destino_id)

        # Verificar inventario en la bodega de origen
        inventario_origen = Inventario.objects.filter(producto=producto, bodega=bodega_origen).first()
        if not inventario_origen or inventario_origen.cantidad < cantidad:
            messages.error(request, "No hay suficiente cantidad en la bodega de origen.")
            return redirect('realizar_traslado')

        # Actualizar inventarios
        inventario_origen.cantidad -= cantidad
        inventario_origen.save()

        inventario_destino, created = Inventario.objects.get_or_create(producto=producto, bodega=bodega_destino)
        inventario_destino.cantidad += cantidad
        inventario_destino.save()

        # Registrar el traslado
        Traslado.objects.create(
            producto=producto,
            bodega_origen=bodega_origen,
            bodega_destino=bodega_destino,
            cantidad=cantidad,
            precio_costo=producto.precio_costo
        )

        # Redirigir a la vista de inventario de la bodega destino
        messages.success(request, "Traslado realizado correctamente.")
        return redirect('productos_en_bodega', bodega_id=bodega_destino.id)

    return render(request, 'traslados/realizar_traslado.html', {
        'productos': productos,
        'producto_seleccionado': producto_seleccionado,
        'inventarios': inventarios,
        'bodegas': bodegas,
    })


def _obtener_distribucion(producto=None):
    """
    Obtiene una tabla con la cantidad de cada producto en cada bodega.
    Si se pasa un producto específico, filtra solo para ese producto.
    """
    distribucion = {}
    bodegas = Bodega.objects.all()

    for bodega in bodegas:
        if producto:
            inventario = Inventario.objects.filter(producto=producto, bodega=bodega).first()
            distribucion[bodega.nombre] = inventario.cantidad if inventario else 0
        else:
            productos = Producto.objects.all()
            distribucion[bodega.nombre] = {
                prod.nombre: inventario.cantidad if (inventario := Inventario.objects.filter(producto=prod, bodega=bodega).first()) else 0
                for prod in productos
            }

    return distribucion

from .models import Traslado

from django.shortcuts import render
from .models import Traslado

from datetime import datetime, time
from django.utils.timezone import make_aware

def traslado_list(request):
    fecha = request.GET.get('fecha')
    traslados = []

    if fecha:
        try:
            fecha_obj = datetime.strptime(fecha, '%Y-%m-%d')
            inicio_dia = make_aware(datetime.combine(fecha_obj, time.min))
            fin_dia = make_aware(datetime.combine(fecha_obj, time.max))
            traslados = Traslado.objects.filter(fecha_traslado__range=(inicio_dia, fin_dia))
        except ValueError:
            traslados = []
            fecha = None
    else:
        traslados = Traslado.objects.all()

    # Calcular total por fila y total general
    for traslado in traslados:
        traslado.total_fila = traslado.precio_costo * traslado.cantidad

    total_general = sum(t.total_fila for t in traslados)

    context = {
        'traslados': traslados,
        'fecha': fecha,
        'total_general': total_general,
    }
    return render(request, 'traslados/traslado_list.html', context)



from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages

# Vista para eliminar un producto
def eliminar_producto(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)
    
    # Eliminar la imagen del sistema de archivos si existe
    if producto.imagen and producto.imagen.path:
        producto.imagen.delete(save=False)
    
    # Eliminar el producto de la base de datos
    producto.delete()
    messages.success(request, "Producto eliminado correctamente.")
    return redirect('lista_productos')


def editar_producto(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)
    inventarios = Inventario.objects.filter(producto=producto)

    if request.method == 'POST':
        # Actualizar los datos básicos del producto
        producto.codigo = request.POST['codigo']
        producto.nombre = request.POST['nombre']
        producto.categoria = request.POST.get('categoria', '')

        if 'imagen' in request.FILES:
            producto.imagen = request.FILES['imagen']

        # Procesar los cambios en las cantidades por bodega
        total_nuevo = 0
        for inventario in inventarios:
            nueva_cantidad = int(request.POST.get(f"bodega_{inventario.bodega.id}", inventario.cantidad))
            inventario.cantidad = nueva_cantidad
            inventario.save()
            total_nuevo += nueva_cantidad

        # Actualizar el total del producto basado en las bodegas
        producto.cantidad_total = total_nuevo
        producto.save()

        messages.success(request, "Producto actualizado correctamente.")
        return redirect('lista_productos')

    return render(request, 'productos/editar_producto.html', {
        'producto': producto,
        'inventarios': inventarios
    })

from django.conf import settings

def verificar_configuracion(request):
    print(f"MEDIA_URL: {settings.MEDIA_URL}")
    print(f"MEDIA_ROOT: {settings.MEDIA_ROOT}")
    return HttpResponse("Configuración verificada en la consola")


import os

def verificar_archivo(request):
    path_imagen = os.path.join(settings.MEDIA_ROOT, 'Captura_de_pantalla_2025-01-09_134528.png')
    existe = os.path.exists(path_imagen)
    print(f"Ruta: {path_imagen}, Existe: {existe}")
    return HttpResponse(f"Archivo {'encontrado' if existe else 'no encontrado'} en la consola")

from .models import VentaBodega

from django.http import JsonResponse
import json

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
import json
from .models import Producto, Bodega, Inventario, VentaBodega
from django.utils.dateparse import parse_date
from django.utils.timezone import localtime

def ventas_bodega(request):
    bodegas = Bodega.objects.exclude(nombre__iexact="Local")
    productos = list(Producto.objects.values('id', 'nombre', 'codigo'))

    if request.method == "POST":
        bodega_id = request.POST.get("bodega_id")
        productos_json = request.POST.get("productos_json")

        try:
            productos_data = json.loads(productos_json)
        except json.JSONDecodeError:
            messages.error(request, "Error en los productos seleccionados.")
            return redirect('ventas_bodega')

        bodega = get_object_or_404(Bodega, id=bodega_id)

        errores = []
        for item in productos_data:
            producto_id = item["id"]
            cantidad = int(item["cantidad"])

            producto = get_object_or_404(Producto, id=producto_id)
            inventario = Inventario.objects.filter(producto=producto, bodega=bodega).first()

            if inventario and inventario.cantidad >= cantidad:
                # Descontar stock
                inventario.cantidad -= cantidad
                inventario.save()

                # Registrar venta con precio_costo actual
                VentaBodega.objects.create(
                    producto=producto,
                    bodega=bodega,
                    cantidad=cantidad,
                    precio_costo=producto.precio_costo
                )
            else:
                errores.append(f"Sin stock suficiente para {producto.nombre}")

        if errores:
            for err in errores:
                messages.error(request, err)
            # Vuelve a la misma página para corregir
            return redirect('ventas_bodega')
        else:
            messages.success(request, "Venta realizada correctamente.")
            # Redirige a la página de logs tras venta exitosa
            return redirect('logs_ventas_bodega')

    return render(request, 'ventas/ventas_bodega.html', {
        'bodegas': bodegas,
        'productos': productos,
    })


def logs_ventas_bodega(request):
    fecha = request.GET.get("fecha")
    ventas = VentaBodega.objects.all().order_by("-fecha_venta")

    if fecha:
        fecha_parsed = parse_date(fecha)
        ventas = [venta for venta in ventas if localtime(venta.fecha_venta).date() == fecha_parsed]

    total_general = sum([venta.total() for venta in ventas])

    return render(request, 'ventas/logs_ventas_bodega.html', {
        'logs': ventas,
        'fecha': fecha,
        'total_general': total_general,
    })





















