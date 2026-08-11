from django.shortcuts import render, redirect, get_object_or_404
from .models import Categoria, Producto
from .forms import ProductoForm
from django.http import HttpResponse
from django.template.loader import render_to_string
import io
from django.http import HttpResponse
from django.template.loader import get_template
from xhtml2pdf import pisa
from .models import Categoria


def preview_pdf(request):
    categorias_ids = request.GET.getlist('categorias')

    categorias = Categoria.objects.filter(
        id__in=categorias_ids,
        activa=True
    ).prefetch_related('producto_set')


    for categoria in categorias:
        for producto in categoria.producto_set.all():
            if producto.imagen:
                producto.imagen_url = request.build_absolute_uri(producto.imagen.url)
            else:
                producto.imagen_url = ''

    template = get_template('catalogo_pdf.html')
    html = template.render({
        'categorias': categorias
    })

    result = io.BytesIO()
    pisa_status = pisa.CreatePDF(html, dest=result)

    if pisa_status.err:
        return HttpResponse('Error al generar PDF', status=500)

    response = HttpResponse(
        result.getvalue(),
        content_type='application/pdf'
    )
    response['Content-Disposition'] = 'inline; filename="catalogo.pdf"'
    return response



def menu(request):
    return render(request, 'menu.html')

def crear_producto2(request):
    form = ProductoForm(request.POST or None, request.FILES or None)
    if form.is_valid():
        producto = form.save()
        return redirect('productos_categoria', producto.categoria.id)

    return render(request, 'crear_producto2.html', {'form': form})


def editar_producto2(request, id):
    producto = get_object_or_404(Producto, id=id)
    form = ProductoForm(request.POST or None, request.FILES or None, instance=producto)

    if form.is_valid():
        form.save()
        return redirect('productos_categoria', producto.categoria.id)

    return render(request, 'crear_producto2.html', {
        'form': form,
        'editar': True
    })


def eliminar_producto2(request, id):
    producto = get_object_or_404(Producto, id=id)
    categoria_id = producto.categoria.id
    producto.delete()
    return redirect('productos_categoria', categoria_id)


def lista_categorias(request):
    categorias = Categoria.objects.all()
    return render(request, 'categorias.html', {'categorias': categorias})


def productos_categoria(request, id):
    categoria = get_object_or_404(Categoria, id=id)
    productos = Producto.objects.filter(categoria=categoria)

    return render(request, 'productos_categoria.html', {
        'categoria': categoria,
        'productos': productos
    })


def catalogo(request):
    categorias = Categoria.objects.filter(activa=True)
    return render(request, 'catalogo.html', {'categorias': categorias})


def categorias_list(request):
    categorias = Categoria.objects.all()

    if request.method == "POST":
        nombre = request.POST.get("nombre")
        if nombre:
            Categoria.objects.create(nombre=nombre)

        return redirect("categorias_list")

    return render(request, "categoriasadmin.html", {
        "categorias": categorias
    })


def eliminar_categoria(request, categoria_id):
    categoria = get_object_or_404(Categoria, id=categoria_id)
    categoria.delete()
    return redirect("categorias_list")



from django.shortcuts import render
from django.http import JsonResponse
from PIL import Image
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

INPUT_FOLDER = os.path.join(BASE_DIR, "input")
OUTPUT_FOLDER = os.path.join(BASE_DIR, "output")

def cargar_imagenes(request):
    if request.method == "POST":
        try:
            os.makedirs(INPUT_FOLDER, exist_ok=True)
            os.makedirs(OUTPUT_FOLDER, exist_ok=True)

            archivos = request.FILES.getlist("imagenes")
            if not archivos:
                return JsonResponse({"ok": False, "error": "No se recibieron archivos."}, status=400)

            canvas_size = (1024, 1024)
            scale_factor = 0.7
            procesados = []

            for file in archivos:
                if not file.name.lower().endswith(".png"):
                    continue

                input_path = os.path.join(INPUT_FOLDER, file.name)

                with open(input_path, "wb+") as destination:
                    for chunk in file.chunks():
                        destination.write(chunk)

                image_path = input_path
                image = Image.open(image_path).convert("RGBA")

                max_width = int(canvas_size[0] * scale_factor)
                max_height = int(canvas_size[1] * scale_factor)

                ratio = min(max_width / image.width, max_height / image.height)
                new_size = (int(image.width * ratio), int(image.height * ratio))
                resized_image = image.resize(new_size, Image.Resampling.LANCZOS)

                canvas = Image.new("RGBA", canvas_size, (0, 0, 0, 0))
                pos = (
                    (canvas_size[0] - new_size[0]) // 2,
                    (canvas_size[1] - new_size[1]) // 2,
                )

                canvas.paste(resized_image, pos, resized_image)
                canvas.save(os.path.join(OUTPUT_FOLDER, file.name))
                procesados.append(file.name)

                os.remove(input_path)

            if not procesados:
                return JsonResponse({"ok": False, "error": "Solo se aceptan archivos .png."}, status=400)

            return JsonResponse({"ok": True, "procesados": procesados})
        except Exception as e:
            return JsonResponse({"ok": False, "error": str(e)}, status=500)

    return render(request, "cargar_imagenes.html")


def abrir_carpeta_output(request):
    if not os.path.isdir(OUTPUT_FOLDER):
        os.makedirs(OUTPUT_FOLDER, exist_ok=True)
    return JsonResponse({"ok": True, "carpeta": OUTPUT_FOLDER})

