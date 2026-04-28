from pyexpat.errors import messages
from django.http import HttpResponse, HttpResponseRedirect
from django.shortcuts import render, get_object_or_404, redirect
from django.urls import reverse
from .models import Producto, Bodega, Inventario, Traslado, VentaLocal, VentaLocalDetalle
from .forms import ProductoForm
from django.contrib import messages
from django import template
from django.shortcuts import get_object_or_404, render
from .models import Producto, Inventario, Bodega
from django.contrib import messages  # Importar messages correctamente
# Busca esta línea al principio del archivo views.py
from .models import VentaLocal, VentaLocalDetalle, Producto, Bodega, Inventario, LogMovimientoStock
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
import pandas as pd
from django.shortcuts import redirect
from django.contrib import messages
from django.db import transaction
from .models import Producto, Bodega, Inventario


def lista_productos(request):
    query = request.GET.get('q', '')  # Capturar el término de búsqueda
    if query:
        # Filtrar productos por coincidencia en código o nombre (insensible a mayúsculas)
        productos = Producto.objects.filter(
            Q(nombre__icontains=query) |
            Q(codigo__icontains=query) |
            Q(codigo_barra__icontains=query)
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

# def cargar_productos(request):
#     if request.method == 'POST':
#         archivo_excel = request.FILES.get('archivo_excel')
#         if archivo_excel:
#             try:
#                 df = pd.read_excel(archivo_excel)
#                 for _, row in df.iterrows():
#                     Producto.objects.create(
#                         codigo=row['codigo'],
#                         nombre=row['nombre'],
#                         precio_costo=row['precio_costo'],
#                         cantidad_total=row['cantidad_total']
#                     )
#                 messages.success(request, "Productos cargados exitosamente.")
#                 return redirect('lista_productos')
#             except Exception as e:
#                 messages.error(request, f"Error al cargar productos: {e}")
#                 return redirect('crear_producto')
#     return redirect('crear_producto')

@transaction.atomic
def cargar_productos(request):
    if request.method == 'POST':
        archivo_excel = request.FILES.get('archivo_excel')

        if not archivo_excel:
            messages.error(request, "No se seleccionó ningún archivo.")
            return redirect('crear_producto')

        try:
            df = pd.read_excel(archivo_excel)
            bodegas = Bodega.objects.all()

            for _, row in df.iterrows():
                if pd.isna(row.get('codigo')):
                    continue
                
                # --- ARREGLO 1: Limpiar el Código (SKU) ---
                raw_codigo = row['codigo']
                # Si es un número (float o int), lo pasamos a int antes de hacerlo string
                if isinstance(raw_codigo, (int, float)):
                    codigo = str(int(raw_codigo))
                else:
                    codigo = str(raw_codigo).strip()

                def limpiar_num(valor, defecto=0):
                    return valor if not pd.isna(valor) else defecto

                # 3️⃣ Producto: crear o actualizar
                # --- ARREGLO 2: Limpiar el Código de Barras en el defaults ---
                raw_cb = row.get('codigo_barra')
                cb_limpio = None
                if not pd.isna(raw_cb):
                    cb_limpio = str(int(raw_cb)) if isinstance(raw_cb, (int, float)) else str(raw_cb).strip()

                producto, creado = Producto.objects.get_or_create(
                    codigo=codigo,
                    defaults={
                        'nombre': row.get('nombre', 'Sin Nombre'),
                        'precio_costo': limpiar_num(row.get('precio_costo')),
                        'precio_detalle': limpiar_num(row.get('precio_detalle')),
                        'precio_mayor': limpiar_num(row.get('precio_mayor')),
                        'codigo_barra': cb_limpio,
                        'cantidad_total': limpiar_num(row.get('cantidad_total'))
                    }
                )

                # Si ya existía → actualizar datos base
                if not creado:
                    producto.nombre = row.get('nombre', producto.nombre)
                    producto.precio_costo = limpiar_num(row.get('precio_costo'), producto.precio_costo)
                    producto.precio_detalle = limpiar_num(row.get('precio_detalle'), producto.precio_detalle)
                    producto.precio_mayor = limpiar_num(row.get('precio_mayor'), producto.precio_mayor)
                    producto.cantidad_total = limpiar_num(row.get('cantidad_total'), producto.cantidad_total)

                    # --- ARREGLO 3: Limpiar el Código de Barras en la actualización ---
                    if not pd.isna(raw_cb):
                        producto.codigo_barra = str(int(raw_cb)) if isinstance(raw_cb, (int, float)) else str(raw_cb).strip()

                    producto.save()

                # 4️⃣ Inventarios por bodega
                for bodega in bodegas:
                    if bodega.nombre in df.columns:
                        cantidad = row[bodega.nombre]
                        cantidad = int(limpiar_num(cantidad))

                        inventario, _ = Inventario.objects.get_or_create(
                            producto=producto,
                            bodega=bodega,
                            defaults={'cantidad': cantidad}
                        )

                        inventario.cantidad = cantidad
                        inventario.save()

                # 5️⃣ Recalcular cantidad total
                producto.cantidad_total = producto.stock_total()
                producto.save()

            messages.success(request, "Productos e inventarios cargados correctamente.")
            return redirect('lista_productos')

        except Exception as e:
            messages.error(request, f"Error al cargar productos: {e}")
            return redirect('crear_producto')

    return redirect('crear_producto')

from django.shortcuts import get_object_or_404, render
from django.http import HttpResponseRedirect
from django.urls import reverse
from django.contrib import messages

def asignar_producto(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)
    bodegas = Bodega.objects.all()

    # Cargar inventarios actuales
    inventario_bodegas = []
    inventarios_dict = {}  # Guardamos para acceso rápido
    for bodega in bodegas:
        inventario = producto.inventarios.filter(bodega=bodega).first()
        cantidad_actual = inventario.cantidad if inventario else 0
        inventario_bodegas.append((bodega, cantidad_actual))
        inventarios_dict[bodega.id] = inventario

    stock_total = producto.stock_total()  # 🔹 Stock real actual

    if request.method == "POST":
        total_nuevo = 0
        nuevas_cantidades = {}

        # Capturar nuevas cantidades
        for bodega in bodegas:
            cantidad_nueva = int(request.POST.get(f"bodega_{bodega.id}", 0))
            nuevas_cantidades[bodega.id] = cantidad_nueva
            total_nuevo += cantidad_nueva

        # 🔹 Validar que el total no cambie
        if total_nuevo != stock_total:
            error = (
                f"La suma de las cantidades ({total_nuevo}) debe ser exactamente "
                f"igual al stock total disponible ({stock_total})."
            )
            return render(request, 'productos/asignar_producto.html', {
                'producto': producto,
                'inventario_bodegas': inventario_bodegas,
                'stock_total': stock_total,
                'error': error,
            })

        # ✅ Actualizar inventarios (SE REEMPLAZA, NO SE SUMA)
        for bodega in bodegas:
            cantidad = nuevas_cantidades[bodega.id]
            inventario = inventarios_dict.get(bodega.id)

            if inventario:
                inventario.cantidad = cantidad
                inventario.save()
            else:
                if cantidad > 0:
                    producto.inventarios.create(bodega=bodega, cantidad=cantidad)

        messages.success(request, "Distribución de stock actualizada correctamente.")
        return HttpResponseRedirect(reverse('productos'))

    return render(request, 'productos/asignar_producto.html', {
        'producto': producto,
        'inventario_bodegas': inventario_bodegas,
        'stock_total': stock_total,
    })


# Vista para crear bodegas
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import Bodega  # Asegúrate de que la ruta del modelo sea correcta

def crear_bodega(request):
    if request.method == 'POST':
        # Usamos .get() para evitar errores si el campo viene vacío y .strip() para quitar espacios extra
        nombre = request.POST.get('nombre', '').strip()

        # 1. Validar que no esté vacío (por si el usuario borró el texto)
        if not nombre:
            messages.warning(request, "Por favor, ingresa un nombre para la bodega.")
            return render(request, 'bodegas/crear_bodega.html')

        # 2. Validar duplicados (__iexact hace que no importe si es mayúscula o minúscula)
        if Bodega.objects.filter(nombre__iexact=nombre).exists():
            messages.error(request, f"Error: La bodega '{nombre}' ya existe en el sistema.")
            return render(request, 'bodegas/crear_bodega.html')

        # 3. Si pasa las validaciones, se crea
        try:
            Bodega.objects.create(nombre=nombre)
            messages.success(request, f"Bodega '{nombre}' creada exitosamente.")
            return redirect('lista_bodegas')
        except Exception as e:
            messages.error(request, f"Ocurrió un error inesperado: {e}")
            return render(request, 'bodegas/crear_bodega.html')

    # Si es GET, simplemente mostramos el formulario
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

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Q
from .models import Producto, Bodega, Inventario, Traslado

def realizar_traslado(request):
    query = request.GET.get('q', '').strip()  # Término de búsqueda
    producto_id = request.GET.get('producto_id')  # Producto seleccionado

    productos = None
    producto_seleccionado = None
    inventarios = []
    bodegas = Bodega.objects.all()

    # 1. Lógica de Búsqueda (Mejorada para incluir código de barras)
    if query:
        productos = Producto.objects.filter(
            Q(nombre__icontains=query) | 
            Q(codigo__icontains=query) |
            Q(codigo_barra__icontains=query)
        )[:15]  # Limitamos a 15 para no saturar la UI

    # 2. Selección de Producto
    if producto_id:
        producto_seleccionado = get_object_or_404(Producto, id=producto_id)
        inventarios = Inventario.objects.filter(producto=producto_seleccionado)

    # 3. Procesar el Traslado (POST)
    if request.method == 'POST':
        p_id = request.POST.get('producto_id')
        bodega_origen_id = request.POST.get('bodega_origen')
        bodega_destino_id = request.POST.get('bodega_destino')
        cantidad_str = request.POST.get('cantidad', '0')
        
        # Validaciones básicas de integridad
        if bodega_origen_id == bodega_destino_id:
            messages.error(request, "La bodega de origen y destino no pueden ser la misma.")
            return redirect(f"{request.path}?producto_id={p_id}")

        try:
            cantidad = int(cantidad_str)
            if cantidad <= 0:
                raise ValueError()
        except ValueError:
            messages.error(request, "Ingrese una cantidad válida mayor a cero.")
            return redirect(f"{request.path}?producto_id={p_id}")

        producto = get_object_or_404(Producto, id=p_id)
        bodega_origen = get_object_or_404(Bodega, id=bodega_origen_id)
        bodega_destino = get_object_or_404(Bodega, id=bodega_destino_id)

        # Verificar stock disponible
        inv_origen = Inventario.objects.filter(producto=producto, bodega=bodega_origen).first()
        if not inv_origen or inv_origen.cantidad < cantidad:
            messages.error(request, f"Stock insuficiente en {bodega_origen.nombre}. Disponible: {inv_origen.cantidad if inv_origen else 0}")
            return redirect(f"{request.path}?producto_id={p_id}")

        # Ejecutar movimiento de inventario
        inv_origen.cantidad -= cantidad
        inv_origen.save()

        inv_destino, created = Inventario.objects.get_or_create(producto=producto, bodega=bodega_destino)
        inv_destino.cantidad += cantidad
        inv_destino.save()

        # Registrar historial de traslado
        Traslado.objects.create(
            producto=producto,
            producto_nombre=producto.nombre,
            producto_codigo=producto.codigo,
            producto_codigo_barra=producto.codigo_barra,
            bodega_origen=bodega_origen,
            bodega_destino=bodega_destino,
            cantidad=cantidad,
            precio_costo=producto.precio_costo
        )

        messages.success(request, f"Traslado exitoso: {cantidad} unidades de '{producto.nombre}' enviadas a {bodega_destino.nombre}.")
        return redirect('productos_en_bodega', bodega_id=bodega_destino.id)

    return render(request, 'traslados/realizar_traslado.html', {
        'productos': productos,
        'producto_seleccionado': producto_seleccionado,
        'inventarios': inventarios,
        'bodegas': bodegas,
        'query': query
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

from django.shortcuts import render
from .models import Traslado, Bodega
from django.db.models import Q, Sum, F
from datetime import datetime, time
from django.utils.timezone import make_aware

from django.shortcuts import render
from .models import Traslado, Bodega
from django.db.models import Q
from datetime import datetime, time
from django.utils.timezone import make_aware

def traslado_list(request):
    # 1. Obtener parámetros de los filtros
    fecha_inicio = request.GET.get('fecha_inicio')
    fecha_fin = request.GET.get('fecha_fin')
    origen_id = request.GET.get('origen')
    destino_id = request.GET.get('destino')
    query = request.GET.get('q', '').strip()

    # 2. Queryset base (Corregido order_by)
    traslados = Traslado.objects.all().select_related('bodega_origen', 'bodega_destino').order_by('-fecha_traslado')

    # 3. Filtro por Rango de Fechas
    if fecha_inicio and fecha_fin:
        try:
            inicio_obj = datetime.strptime(fecha_inicio, '%Y-%m-%d')
            fin_obj = datetime.strptime(fecha_fin, '%Y-%m-%d')
            
            inicio_aware = make_aware(datetime.combine(inicio_obj, time.min))
            fin_aware = make_aware(datetime.combine(fin_obj, time.max))
            
            traslados = traslados.filter(fecha_traslado__range=(inicio_aware, fin_aware))
        except ValueError:
            pass

    # 4. Filtro por Bodega Origen
    if origen_id:
        traslados = traslados.filter(bodega_origen_id=origen_id)

    # 5. Filtro por Bodega Destino
    if destino_id:
        traslados = traslados.filter(bodega_destino_id=destino_id)

    # 6. Filtro por Búsqueda de Texto
    if query:
        traslados = traslados.filter(
            Q(producto_nombre__icontains=query) | 
            Q(producto_codigo__icontains=query) | 
            Q(producto_codigo_barra__icontains=query)
        )

    # 7. Calcular Totales para la vista
    for traslado in traslados:
        traslado.total_fila = traslado.precio_costo * traslado.cantidad

    total_general = sum(t.total_fila for t in traslados)

    # Datos para los selectores
    bodegas = Bodega.objects.all()

    context = {
        'traslados': traslados,
        'bodegas': bodegas,
        'total_general': total_general,
        'query': query,
        'fecha_inicio': fecha_inicio,
        'fecha_fin': fecha_fin,
    }
    return render(request, 'traslados/traslado_list.html', context)


from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages

# Vista para eliminar un producto
def eliminar_producto(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)
    
    # Eliminar el producto de la base de datos
    producto.delete()
    messages.success(request, "Producto eliminado correctamente.")
    return redirect('lista_productos')


def editar_producto(request, producto_id):
    producto = get_object_or_404(Producto, id=producto_id)
    bodegas = Bodega.objects.all()
    inventarios_dict = {inv.bodega.id: inv for inv in Inventario.objects.filter(producto=producto)}

    if request.method == 'POST':
        # ✅ Actualizar datos básicos
        producto.codigo = request.POST['codigo']
        producto.nombre = request.POST['nombre']
        producto.precio_costo = request.POST['precio_costo']

        producto.precio_detalle = request.POST.get('precio_detalle') or None
        producto.precio_mayor = request.POST.get('precio_mayor') or None
        producto.codigo_barra = request.POST.get('codigo_barra') or None

        producto.save()

        total_nuevo = 0

        # ✅ Procesar nuevas cantidades para cada bodega
        for bodega in bodegas:
            nueva_cantidad = int(request.POST.get(f"bodega_{bodega.id}", 0))
            total_nuevo += nueva_cantidad

            inventario = inventarios_dict.get(bodega.id)
            if inventario:
                inventario.cantidad = nueva_cantidad
                inventario.save()
            else:
                if nueva_cantidad > 0:
                    Inventario.objects.create(producto=producto, bodega=bodega, cantidad=nueva_cantidad)

        # ✅ Actualizar el total del producto
        producto.cantidad_total = total_nuevo
        producto.save()

        messages.success(request, "Producto actualizado correctamente.")
        return redirect('lista_productos')

    return render(request, 'productos/editar_producto.html', {
        'producto': producto,
        'bodegas': bodegas,
        'inventarios_dict': inventarios_dict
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

import json

import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages

import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.serializers.json import DjangoJSONEncoder # <--- Importante para los precios
from .models import Bodega, Inventario, Producto, VentaBodega # Asegúrate que los nombres coincidan

import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.serializers.json import DjangoJSONEncoder
from .models import Bodega, Inventario, Producto, VentaBodega 

import json
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.serializers.json import DjangoJSONEncoder
from django.utils.dateparse import parse_date
from django.utils.timezone import localtime
from .models import Producto, Bodega, Inventario, VentaBodega

def ventas_bodega(request):
    # 1. Preparar datos
    bodegas = Bodega.objects.exclude(nombre__iexact="Local")
    inventarios = Inventario.objects.select_related('producto').values(
        'producto__id',
        'producto__nombre',
        'producto__codigo',
        'producto__codigo_barra',
        'producto__precio_detalle',
        'producto__precio_mayor',
        'bodega_id',
        'cantidad'
    )

    productos = list(inventarios)
    
    for p in productos:
        p['producto__nombre'] = p['producto__nombre'] or ''
        p['producto__codigo'] = p['producto__codigo'] or ''
        p['producto__codigo_barra'] = p['producto__codigo_barra'] or ''

    # 2. PROCESAR EL POST
    if request.method == "POST":
        bodega_id = request.POST.get("bodega_id")
        productos_json = request.POST.get("productos_json")

        try:
            productos_data = json.loads(productos_json)
        except (json.JSONDecodeError, TypeError):
            messages.error(request, "Error en el formato de los productos.")
            return redirect('ventas_bodega')

        if not bodega_id or not productos_data:
            messages.error(request, "Seleccione bodega y productos.")
            return redirect('ventas_bodega')

        bodega = get_object_or_404(Bodega, id=bodega_id)

        for item in productos_data:
            producto_id = item.get("id")
            cantidad_vender = int(item.get("cantidad", 0))
            precio_venda = float(item.get("precio", 0))
            
            producto = get_object_or_404(Producto, id=producto_id)
            
            # Actualización de Stock (Permite negativos)
            inventario, created = Inventario.objects.get_or_create(
                producto=producto, 
                bodega=bodega,
                defaults={'cantidad': 0}
            )

            inventario.cantidad -= cantidad_vender
            inventario.save()

            if producto.cantidad_total is not None:
                producto.cantidad_total -= cantidad_vender
            else:
                producto.cantidad_total = -cantidad_vender
            producto.save()

            # Registro de Log
            VentaBodega.objects.create(
                producto=producto,
                producto_nombre=producto.nombre,
                producto_codigo=producto.codigo,
                bodega=bodega,
                cantidad=cantidad_vender,
                precio_costo=precio_venda
            )

        messages.success(request, "Venta procesada exitosamente.")
        return redirect('logs_ventas_bodega')

    return render(request, 'ventas/ventas_bodega.html', {
        'bodegas': bodegas,
        'productos_json': json.dumps(productos, cls=DjangoJSONEncoder), 
    })

# def logs_ventas_bodega(request):
#     fecha = request.GET.get("fecha")
#     ventas = VentaBodega.objects.all().order_by("-fecha_venta")

#     if fecha:
#         fecha_parsed = parse_date(fecha)
#         ventas = [venta for venta in ventas if localtime(venta.fecha_venta).date() == fecha_parsed]

#     total_general = sum([venta.total() for venta in ventas])

#     return render(request, 'ventas/logs_ventas_bodega.html', {
#         'logs': ventas,
#         'fecha': fecha,
#         'total_general': total_general,
#     })

from django.utils.timezone import make_aware
from datetime import datetime, time

def logs_ventas_bodega(request):
    fecha_inicio = request.GET.get("fecha_inicio")
    fecha_fin = request.GET.get("fecha_fin")
    bodega_id = request.GET.get("bodega")
    query = request.GET.get("q")

    ventas = VentaBodega.objects.all().select_related('bodega', 'producto').order_by("-fecha_venta")

    # 1. Filtro por Rango de Fechas (Copiando la lógica que sí te funciona en Traslados)
    if fecha_inicio and fecha_fin:
        try:
            inicio_obj = datetime.strptime(fecha_inicio, '%Y-%m-%d')
            fin_obj = datetime.strptime(fecha_fin, '%Y-%m-%d')
            
            # Esto convierte la fecha a "Hoy a las 00:00" y "Hoy a las 23:59" 
            # con la zona horaria correcta de Chile (Aware)
            inicio_aware = make_aware(datetime.combine(inicio_obj, time.min))
            fin_aware = make_aware(datetime.combine(fin_obj, time.max))
            
            ventas = ventas.filter(fecha_venta__range=(inicio_aware, fin_aware))
        except ValueError:
            pass

    # 2. Filtro por Bodega
    if bodega_id and bodega_id.strip():
        ventas = ventas.filter(bodega_id=bodega_id)

    # 3. Búsqueda por Texto (Nombre, Código o Barra)
    if query and query.strip():
        ventas = ventas.filter(
            Q(producto_nombre__icontains=query) | 
            Q(producto_codigo__icontains=query) |
            Q(producto__codigo_barra__icontains=query)
        )

    # Cálculo del total
    total_general = sum(venta.total() for venta in ventas)
    bodegas = Bodega.objects.exclude(nombre__iexact="Local")

    return render(request, 'ventas/logs_ventas_bodega.html', {
        'logs': ventas,
        'bodegas': bodegas,
        'total_general': total_general,
    })

from django.db import transaction
import json

from django.db import transaction
from django.shortcuts import render, redirect
from django.contrib import messages
import json

from django.shortcuts import render, redirect
from django.contrib import messages
from django.db import transaction
from django.db.models import Max
import json

from django.db import transaction
from django.db.models import Max
import json

from django.db import transaction
from django.db.models import Max
import json

import json
from django.db import transaction
from django.shortcuts import render, redirect
from django.contrib import messages
from django.db.models import Max
from .models import VentaLocal, VentaLocalDetalle, Producto, Bodega, Inventario

@transaction.atomic
def ventas_local(request):
    try:
        bodega_local = Bodega.objects.get(nombre__iexact="Local")
    except Bodega.DoesNotExist:
        messages.error(request, "No existe la bodega 'Local'.")
        return redirect('admin:index')

    if request.method == "POST":
        productos_json = request.POST.get("productos_json")
        tipo_pago = request.POST.get("tipo_pago")
        v_subtotal = float(request.POST.get("v_subtotal", 0))
        v_total = float(request.POST.get("v_total", 0))
        v_descuento = float(request.POST.get("v_descuento", 0))

        try:
            productos_data = json.loads(productos_json)
            if not productos_data:
                raise Exception("El carrito está vacío.")

            # Crear la venta con los nuevos campos
            venta = VentaLocal.objects.create(
                tipo_pago=tipo_pago,
                subtotal=v_subtotal,
                descuento=v_descuento,
                total=v_total
            )

            for item in productos_data:
                producto = Producto.objects.get(id=item["id"])
                cantidad = int(item["cantidad"])
                precio = float(item["precio"])

                # Descontar stock (aunque sea negativo)
                inv, _ = Inventario.objects.get_or_create(
                    producto=producto, bodega=bodega_local, defaults={'cantidad': 0}
                )
                inv.cantidad -= cantidad
                inv.save()

                VentaLocalDetalle.objects.create(
                    venta=venta,
                    producto=producto,
                    producto_nombre=producto.nombre,
                    producto_codigo=producto.codigo,
                    producto_codigo_barra=producto.codigo_barra,
                    cantidad=cantidad,
                    precio_unitario=precio
                )

            messages.success(request, f"Venta #{venta.id} finalizada por ${venta.total}")
            return redirect('ventas_local')

        except Exception as e:
            messages.error(request, f"Error: {str(e)}")
            return redirect('ventas_local')

    # Preparar datos para el frontend
    inventarios_qs = Inventario.objects.filter(bodega=bodega_local).select_related('producto')
    inventarios = [{
        "id": p.producto.id,
        "nombre": p.producto.nombre,
        "codigo": p.producto.codigo,
        "barra": p.producto.codigo_barra,
        "precio_detalle": float(p.producto.precio_detalle or 0),
        "precio_mayor": float(p.producto.precio_mayor or 0),
        "stock": p.cantidad,
    } for p in inventarios_qs]

    last_id = VentaLocal.objects.aggregate(Max('id'))['id__max'] or 0
    
    return render(request, 'ventas/ventas_local.html', {
        'productos_json': json.dumps(inventarios),
        'siguiente_id': last_id + 1
    })

from django.shortcuts import render
from .models import VentaLocal  # Asegúrate de que este sea el nombre de tu modelo
from django.db.models import Sum
from datetime import datetime

from django.shortcuts import render
from .models import VentaLocal, VentaLocalDetalle
from django.db.models import Sum, Q
from datetime import datetime

from django.shortcuts import render
from .models import VentaLocal, VentaLocalDetalle
from django.db.models import Sum, Q
from django.utils.timezone import make_aware
from datetime import datetime, time

def logs_venta_local(request):
    # 1. Obtener parámetros
    venta_id = request.GET.get('venta_id')
    q = request.GET.get('q')
    fecha_inicio = request.GET.get('fecha_inicio')
    fecha_fin = request.GET.get('fecha_fin')
    tipo_pago = request.GET.get('tipo_pago')

    # 2. Query inicial optimizada
    ventas = VentaLocal.objects.all().prefetch_related('detalles').order_by('-fecha')

    # 3. Filtro por ID exacto
    if venta_id:
        ventas = ventas.filter(id=venta_id)

    # 4. Búsqueda por Producto (Nombre, Código o Barra)
    if q:
        ventas = ventas.filter(
            Q(detalles__producto_nombre__icontains=q) |
            Q(detalles__producto_codigo__icontains=q) |
            Q(detalles__producto_codigo_barra__icontains=q)
        ).distinct()

    # 5. Filtrar por fechas con el método Robusto (Aware)
    if fecha_inicio and fecha_fin:
        try:
            inicio_obj = datetime.strptime(fecha_inicio, '%Y-%m-%d')
            fin_obj = datetime.strptime(fecha_fin, '%Y-%m-%d')
            
            # Convierte a rango completo del día con zona horaria
            inicio_aware = make_aware(datetime.combine(inicio_obj, time.min))
            fin_aware = make_aware(datetime.combine(fin_obj, time.max))
            
            # Importante: el campo en tu modelo se llama 'fecha', no 'fecha_venta'
            ventas = ventas.filter(fecha__range=(inicio_aware, fin_aware))
        except ValueError:
            pass
    elif fecha_inicio: # Por si solo ponen una fecha
        try:
            inicio_obj = datetime.strptime(fecha_inicio, '%Y-%m-%d')
            inicio_aware = make_aware(datetime.combine(inicio_obj, time.min))
            ventas = ventas.filter(fecha__gte=inicio_aware)
        except ValueError:
            pass
    elif fecha_fin:
        try:
            fin_obj = datetime.strptime(fecha_fin, '%Y-%m-%d')
            fin_aware = make_aware(datetime.combine(fin_obj, time.max))
            ventas = ventas.filter(fecha__lte=fin_aware)
        except ValueError:
            pass
    
    # 6. Filtrar por tipo de pago
    if tipo_pago:
        ventas = ventas.filter(tipo_pago=tipo_pago)

    # 7. Cálculos de resumen
    total_recaudado = ventas.aggregate(Sum('total'))['total__sum'] or 0
    cantidad_ventas = ventas.count()

    context = {
        'ventas': ventas,
        'total_recaudado': total_recaudado,
        'cantidad_ventas': cantidad_ventas,
        'filtros': {
            'venta_id': venta_id,
            'q': q,
            'fecha_inicio': fecha_inicio,
            'fecha_fin': fecha_fin,
            'tipo_pago': tipo_pago,
        }
    }
    return render(request, 'ventas/logs_venta_local.html', context)

from django.utils import timezone
from .models import Producto, Bodega, Inventario, LogMovimientoStock

from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.serializers.json import DjangoJSONEncoder
import json
from .models import Producto, Bodega, Inventario, LogMovimientoStock

# Nueva función para el buscador dinámico
def obtener_stock_producto(request, producto_id):
    inventarios = Inventario.objects.filter(producto_id=producto_id).values('bodega_id', 'cantidad')
    return JsonResponse(list(inventarios), safe=False)

def agregar_stock(request):
    bodegas = Bodega.objects.all()
    if request.method == "POST":
        producto_id = request.POST.get("producto_id")
        producto = get_object_or_404(Producto, id=producto_id)
        
        for bodega in bodegas:
            cantidad_input = request.POST.get(f"bodega_{bodega.id}")
            if cantidad_input and int(cantidad_input) != 0:
                cantidad_neta = int(cantidad_input)
                inv, created = Inventario.objects.get_or_create(
                    producto=producto, bodega=bodega, defaults={'cantidad': 0}
                )
                stock_previo = inv.cantidad
                inv.cantidad += cantidad_neta
                inv.save()
                
                producto.cantidad_total += cantidad_neta
                producto.save()
                
                LogMovimientoStock.objects.create(
                    producto_nombre=producto.nombre,
                    producto_codigo=producto.codigo,
                    bodega_nombre=bodega.nombre,
                    cantidad_añadida=cantidad_neta,
                    stock_antes=stock_previo,
                    stock_despues=inv.cantidad,
                    tipo='INGRESO'
                )
        messages.success(request, f"Stock de {producto.nombre} actualizado.")
        return redirect('historial_stock')

    productos_json = list(Producto.objects.values('id', 'nombre', 'codigo', 'codigo_barra'))
    return render(request, 'productos/agregar_stock.html', {
        'bodegas': bodegas,
        'productos_json': json.dumps(productos_json, cls=DjangoJSONEncoder)
    })

def historial_stock(request):
    logs = LogMovimientoStock.objects.all().order_by('-fecha')
    return render(request, 'productos/historial_stock.html', {'logs': logs})



from django.shortcuts import render, get_object_or_404, redirect
from django.db import transaction
from django.contrib import messages
from django.db.models import Q
from decimal import Decimal
from .models import (
    VentaLocal, VentaBodega, Traslado, LogMovimientoStock, 
    Inventario, Bodega, Producto
)

# --- VISTA CENTRAL DE ADMINISTRACIÓN ---
from django.core.paginator import Paginator # Importar esto al principio
from django.db.models import Sum

from django.db.models import Q, Sum
from django.core.paginator import Paginator

# def admin_central(request):
#     # 1. Capturar los datos exactamente como están en el HTML
#     q = request.GET.get('q', '')
#     venta_id = request.GET.get('venta_id', '')
#     f_inicio = request.GET.get('fecha_inicio', '')
#     f_fin = request.GET.get('fecha_fin', '')
#     t_pago = request.GET.get('tipo_pago', '')

#     # DEBUG: Descomenta la siguiente línea para ver en tu consola si llegan los datos
#     # print(f"DEBUG: id={venta_id}, q={q}, inicio={f_inicio}, fin={f_fin}")

#     ventas_list = VentaLocal.objects.prefetch_related('detalles').all().order_by('-fecha')

#     # 2. Aplicar Filtros
#     if venta_id:
#         ventas_list = ventas_list.filter(id=venta_id)
    
#     if q:
#         ventas_list = ventas_list.filter(
#             Q(detalles__producto_nombre__icontains=q) | 
#             Q(detalles__producto_codigo__icontains=q) |
#             Q(detalles__producto_codigo_barra__icontains=q)
#         ).distinct()

#     # FILTRO DE FECHAS MEJORADO
#     if f_inicio:
#         # Filtra desde el comienzo del día (00:00:00)
#         ventas_list = ventas_list.filter(fecha__gte=f_inicio)
    
#     if f_fin:
#         # IMPORTANTE: Si filtras por "2026-04-20", Django busca hasta las 00:00:00 
#         # de ese día, ignorando todas las ventas del resto del día. 
#         # Por eso le sumamos el final del día manualmente:
#         ventas_list = ventas_list.filter(fecha__lte=f"{f_fin} 23:59:59")
        
#     if t_pago:
#         ventas_list = ventas_list.filter(tipo_pago=t_pago)

#     # 3. Estadísticas
#     total_recaudado = ventas_list.aggregate(Sum('total'))['total__sum'] or 0
#     cantidad_ventas = ventas_list.count()

#     # 4. Paginación de 20
#     paginator = Paginator(ventas_list, 5)
#     page_number = request.GET.get('page')
#     ventas_paginadas = paginator.get_page(page_number)

#     # Resto de módulos
#     ventas_bodega = VentaBodega.objects.all().order_by('-fecha_venta')[:10]
#     traslados = Traslado.objects.all().order_by('-fecha_traslado')[:10]
#     ingresos = LogMovimientoStock.objects.filter(tipo='INGRESO').order_by('-fecha')[:10]

#     context = {
#         'ventas': ventas_paginadas,
#         'cantidad_ventas': cantidad_ventas,
#         'total_recaudado': total_recaudado,
#         'ventas_bodega': ventas_bodega,
#         'traslados': traslados,
#         'ingresos': ingresos,
#         'filtros': request.GET, # Esto es vital para que el HTML no se limpie solo
#     }
#     return render(request, 'admin/admin_central.html', context)


def admin_central(request):
    # Esta vista es solo el "Home" del administrador donde están los 4 botones
    return render(request, 'admin/admin_central.html')

from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q, Sum
from django.core.paginator import Paginator
from django.contrib import messages
# Importa tus modelos (VentaLocal, etc.)

def admin_ventas_local(request):
    # 1. Capturar los datos del GET (Filtros)
    q = request.GET.get('q', '')
    venta_id = request.GET.get('venta_id', '')
    f_inicio = request.GET.get('fecha_inicio', '')
    f_fin = request.GET.get('fecha_fin', '')
    t_pago = request.GET.get('tipo_pago', '')

    # Queryset base: traemos detalles para evitar muchas consultas a la DB
    ventas_list = VentaLocal.objects.prefetch_related('detalles').all().order_by('-fecha')

    # 2. Aplicar Filtros (Tu lógica exacta)
    if venta_id:
        ventas_list = ventas_list.filter(id=venta_id)
    
    if q:
        ventas_list = ventas_list.filter(
            Q(detalles__producto_nombre__icontains=q) | 
            Q(detalles__producto_codigo__icontains=q) |
            Q(detalles__producto_codigo_barra__icontains=q)
        ).distinct()

    if f_inicio:
        ventas_list = ventas_list.filter(fecha__gte=f_inicio)
    
    if f_fin:
        # El truco de las 23:59:59 para no perder ventas del último día
        ventas_list = ventas_list.filter(fecha__lte=f"{f_fin} 23:59:59")
        
    if t_pago:
        ventas_list = ventas_list.filter(tipo_pago=t_pago)

    # 3. Estadísticas para los cuadros informativos
    total_recaudado = ventas_list.aggregate(Sum('total'))['total__sum'] or 0
    cantidad_ventas = ventas_list.count()

    # 4. Paginación (ajustada a 20 para que sea una lista cómoda)
    paginator = Paginator(ventas_list, 5) 
    page_number = request.GET.get('page')
    ventas_paginadas = paginator.get_page(page_number)

    context = {
        'ventas': ventas_paginadas,
        'cantidad_ventas': cantidad_ventas,
        'total_recaudado': total_recaudado,
        'filtros': request.GET, # Vital para que los inputs mantengan el valor al filtrar
    }
    
    # IMPORTANTE: El template debe ser el nuevo que vamos a crear
    return render(request, 'admin/ventas_local.html', context)


# 2. ADMIN VENTAS BODEGA
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db import transaction
from django.db.models import Q
from django.utils.timezone import make_aware
from django.core.paginator import Paginator
from datetime import datetime, time
from .models import VentaBodega, Bodega, Inventario

def admin_ventas_bodega(request):
    # Captura de filtros desde el GET
    fecha_inicio = request.GET.get("fecha_inicio")
    fecha_fin = request.GET.get("fecha_fin")
    bodega_id = request.GET.get("bodega")
    query = request.GET.get("q")

    # Queryset base con select_related para que no sufra la base de datos
    ventas_list = VentaBodega.objects.all().select_related('bodega', 'producto').order_by('-fecha_venta')

    # 1. Filtro por Rango de Fechas (Lógica Aware para Chile)
    if fecha_inicio and fecha_fin:
        try:
            inicio_obj = datetime.strptime(fecha_inicio, '%Y-%m-%d')
            fin_obj = datetime.strptime(fecha_fin, '%Y-%m-%d')
            
            inicio_aware = make_aware(datetime.combine(inicio_obj, time.min))
            fin_aware = make_aware(datetime.combine(fin_obj, time.max))
            
            ventas_list = ventas_list.filter(fecha_venta__range=(inicio_aware, fin_aware))
        except ValueError:
            pass

    # 2. Filtro por Bodega específica
    if bodega_id and bodega_id.strip():
        ventas_list = ventas_list.filter(bodega_id=bodega_id)

    # 3. Búsqueda por Texto (Nombre, Código o Barra)
    if query and query.strip():
        ventas_list = ventas_list.filter(
            Q(producto_nombre__icontains=query) | 
            Q(producto_codigo__icontains=query) |
            Q(producto__codigo_barra__icontains=query)
        )

    # Cálculo del total de los resultados que quedaron tras filtrar
    # Se usa una lista/generador porque 'total' suele ser un método en VentaBodega
    total_general = sum(v.total() if callable(v.total) else v.total for v in ventas_list)

    # Listado de bodegas para el select del filtro
    bodegas = Bodega.objects.exclude(nombre__iexact="Local")

    # Paginación de 15 en 15
    paginator = Paginator(ventas_list, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # El context debe coincidir con lo que el HTML usa: 'logs', 'bodegas', etc.
    return render(request, 'admin/ventas_bodega.html', {
        'logs': page_obj, 
        'bodegas': bodegas,
        'total_general': total_general,
        'filtros': request.GET # Para mantener los valores en los campos del form
    })

# 3. ADMIN TRASLADOS
def admin_traslados(request):
    traslados_list = Traslado.objects.all().order_by('-fecha_traslado')
    paginator = Paginator(traslados_list, 15)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'admin/traslados.html', {'traslados': page_obj})

# 4. ADMIN HISTORIAL STOCK
def admin_historial_stock(request):
    ingresos_list = LogMovimientoStock.objects.filter(tipo='INGRESO').order_by('-fecha')
    paginator = Paginator(ingresos_list, 15)
    page_obj = paginator.get_page(request.GET.get('page'))
    return render(request, 'admin/historial_stock.html', {'ingresos': page_obj})

# --- FUNCIONES DE ACCIÓN (BACKEND) ---

@transaction.atomic
def anular_venta_local(request, pk):
    venta = get_object_or_404(VentaLocal, pk=pk)
    bodega_local = Bodega.objects.get(nombre__iexact="Local")
    
    for d in venta.detalles.all():
        # Si el producto no existe, lo recreamos con sus 3 identificadores
        producto = d.producto
        if not producto:
            producto, _ = Producto.objects.get_or_create(
                codigo=d.producto_codigo,
                defaults={
                    'nombre': d.producto_nombre,
                    'codigo_barra': d.producto_codigo_barra,
                    'precio_costo': 0,
                    'precio_detalle': d.precio_unitario, # Usamos el de la venta como referencia
                    'precio_mayor': 0,
                }
            )
        
        # Devolver stock al local
        inv, _ = Inventario.objects.get_or_create(
            producto=producto, 
            bodega=bodega_local,
            defaults={'cantidad': 0}
        )
        inv.cantidad += d.cantidad
        inv.save()
        
    venta.delete()
    messages.success(request, f"Venta Local #{pk} anulada y stock devuelto.")
    return redirect('admin_central')

@transaction.atomic
def anular_venta_bodega(request, pk):
    venta = get_object_or_404(VentaBodega, pk=pk)
    
    producto = venta.producto
    if not producto:
        producto, _ = Producto.objects.get_or_create(
            codigo=venta.producto_codigo,
            defaults={
                'nombre': venta.producto_nombre,
                'precio_costo': venta.precio_costo,
                'precio_detalle': 0,
                'precio_mayor': 0,
            }
        )
    
    inv, _ = Inventario.objects.get_or_create(
        producto=producto, 
        bodega=venta.bodega,
        defaults={'cantidad': 0}
    )
    inv.cantidad += venta.cantidad
    inv.save()
    
    venta.delete()
    messages.success(request, f"Venta Bodega eliminada. Stock devuelto a {venta.bodega.nombre}.")
    return redirect('admin_central')

@transaction.atomic
def anular_traslado(request, pk):
    tr = get_object_or_404(Traslado, pk=pk)
    
    producto = tr.producto
    if not producto:
        producto, _ = Producto.objects.get_or_create(
            codigo=tr.producto_codigo,
            defaults={
                'nombre': tr.producto_nombre,
                'codigo_barra': tr.producto_codigo_barra,
                'precio_costo': tr.precio_costo,
                'precio_detalle': 0,
                'precio_mayor': 0,
            }
        )

    # Restar del destino (donde llegó)
    inv_dest, _ = Inventario.objects.get_or_create(
        producto=producto, 
        bodega=tr.bodega_destino,
        defaults={'cantidad': 0}
    )
    inv_dest.cantidad -= tr.cantidad
    inv_dest.save()

    # Sumar al origen (de donde salió)
    inv_orig, _ = Inventario.objects.get_or_create(
        producto=producto, 
        bodega=tr.bodega_origen,
        defaults={'cantidad': 0}
    )
    inv_orig.cantidad += tr.cantidad
    inv_orig.save()

    tr.delete()
    messages.success(request, "Traslado revertido exitosamente.")
    return redirect('admin_central')

@transaction.atomic
def anular_ingreso(request, pk):
    log = get_object_or_404(LogMovimientoStock, pk=pk)
    
    # En el LogMovimientoStock no guardas el código de barra, solo nombre y código
    producto = Producto.objects.filter(codigo=log.producto_codigo).first()
    
    if not producto:
        producto = Producto.objects.create(
            codigo=log.producto_codigo,
            nombre=log.producto_nombre,
            precio_costo=0,
            precio_detalle=0,
            precio_mayor=0,
        )
    
    bodega = Bodega.objects.filter(nombre=log.bodega_nombre).first()
    
    if bodega:
        inv, _ = Inventario.objects.get_or_create(
            producto=producto, 
            bodega=bodega,
            defaults={'cantidad': 0}
        )
        inv.cantidad -= log.cantidad_añadida
        inv.save()
        
    log.delete()
    messages.success(request, "Ingreso de stock eliminado y cantidad restada.")
    return redirect('admin_central')


from django.db import transaction
from decimal import Decimal
import json

@transaction.atomic
def editar_venta_local(request, pk):
    venta = get_object_or_404(VentaLocal, pk=pk)
    bodega_local = Bodega.objects.get(nombre__iexact="Local")
    todos_los_productos = Producto.objects.all()

    if request.method == "POST":
        detalle_ids_enviados = request.POST.getlist('detalle_id')
        productos_nuevos_ids = request.POST.getlist('nuevo_producto_id')
        descuento = Decimal(request.POST.get('descuento', 0) or 0)
        
        # --- PASO A: PROCESAR DETALLES EXISTENTES ---
        detalles_actuales = venta.detalles.all()
        
        for detalle in detalles_actuales:
            # 1. Recuperar o recrear el producto del detalle por si fue borrado
            prod_obj = detalle.producto
            if not prod_obj:
                prod_obj, _ = Producto.objects.get_or_create(
                    codigo=detalle.producto_codigo,
                    defaults={
                        'nombre': detalle.producto_nombre,
                        'codigo_barra': detalle.producto_codigo_barra,
                        'precio_costo': 0, 'precio_detalle': detalle.precio_unitario, 'precio_mayor': 0
                    }
                )

            if str(detalle.id) not in detalle_ids_enviados:
                # DEVOLVER STOCK (Si se eliminó la fila del HTML)
                inv, _ = Inventario.objects.get_or_create(producto=prod_obj, bodega=bodega_local, defaults={'cantidad': 0})
                inv.cantidad += detalle.cantidad
                inv.save()
                detalle.delete()
            else:
                # ACTUALIZAR EXISTENTE
                nueva_cant = int(request.POST.get(f'cant_{detalle.id}'))
                nuevo_precio = Decimal(request.POST.get(f'precio_{detalle.id}'))
                
                diferencia = detalle.cantidad - nueva_cant
                if diferencia != 0:
                    inv, _ = Inventario.objects.get_or_create(producto=prod_obj, bodega=bodega_local, defaults={'cantidad': 0})
                    inv.cantidad += diferencia
                    inv.save()
                
                detalle.cantidad = nueva_cant
                detalle.precio_unitario = nuevo_precio
                detalle.save()

        # --- PASO B: AGREGAR PRODUCTOS NUEVOS ---
        for p_id in productos_nuevos_ids:
            cantidad_n = int(request.POST.get(f'nuevo_cant_{p_id}'))
            precio_n = Decimal(request.POST.get(f'nuevo_precio_{p_id}'))
            prod_obj = Producto.objects.get(id=p_id)
            
            VentaLocalDetalle.objects.create(
                venta=venta,
                producto=prod_obj,
                producto_nombre=prod_obj.nombre,
                producto_codigo=prod_obj.codigo,
                producto_codigo_barra=prod_obj.codigo_barra,
                cantidad=cantidad_n,
                precio_unitario=precio_n
            )
            
            inv, _ = Inventario.objects.get_or_create(producto=prod_obj, bodega=bodega_local, defaults={'cantidad': 0})
            inv.cantidad -= cantidad_n
            inv.save()

        # --- PASO C: RECALCULAR TOTALES ---
        venta.refresh_from_db()
        venta.subtotal = sum(d.cantidad * d.precio_unitario for d in venta.detalles.all())
        venta.descuento = descuento
        venta.total = venta.subtotal - venta.descuento
        venta.save()

        messages.success(request, f"Venta #{venta.id} actualizada.")
        return redirect('admin_ventas_local')

    return render(request, 'admin/editar_venta_local.html', {'venta': venta, 'productos': todos_los_productos})











