from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import logout
from .models import User, Tovar, NameTovar, Supplier, Producer, Category, OrderTovar
from django.db.models import Q
from django.contrib import messages

def login_user(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        try:
            user = User.objects.get(login=username)

            if user.password == password:
                request.session['user_id'] = user.id
                request.session['user_role'] = user.role.title
                request.session['user_role_id'] = user.role_id
                request.session['user_fio'] = user.fio

                if user.role_id == 1:
                    return redirect('admin_page')
                elif user.role_id == 2:
                    return redirect('manager_page')
                elif user.role_id == 3:
                    return redirect('client_page')
                else:
                    return redirect('guest_page')

            else:
                return render(request, 'avt.html', {'error': '❗ Неверный пароль'})

        except User.DoesNotExist:
            return render(request, 'avt.html', {'error': '❗ Пользователь не найден'})

    return render(request, 'avt.html')


def admin_page(request):
    tovars = Tovar.objects.all().order_by('id')
    for tovar in tovars:
        if tovar.discount > 0:
            tovar.discounted_price = tovar.price * (1 - tovar.discount / 100)
        else:
            tovar.discounted_price = tovar.price
    return render(request, 'admin.html', {'tovars': tovars})


def manager_page(request):
    # Получаем параметры из GET запроса
    search_query = request.GET.get('search', '')
    sort_by = request.GET.get('sort', '')
    order = request.GET.get('order', 'asc')

    # Базовый запрос
    tovars = Tovar.objects.all()

    # Применяем поиск если есть запрос
    if search_query:
        tovars = tovars.filter(
            Q(art__icontains=search_query) |
            Q(title__title__icontains=search_query) |
            Q(unit__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(category__title__icontains=search_query) |
            Q(supplier__title__icontains=search_query) |
            Q(producer__title__icontains=search_query)
        ).distinct()

    # Применяем сортировку если указана
    if sort_by == 'amount':
        if order == 'desc':
            tovars = tovars.order_by('-amount')
        else:  # по возрастанию (по умолчанию)
            tovars = tovars.order_by('amount')
    else:
        # Сортировка по умолчанию
        tovars = tovars.order_by('id')

    # Рассчитываем цену со скидкой
    for tovar in tovars:
        if tovar.discount > 0:
            tovar.discounted_price = tovar.price * (1 - tovar.discount / 100)
        else:
            tovar.discounted_price = tovar.price

    return render(request, 'manager.html', {
        'tovars': tovars,
        'search_query': search_query,
        'sort_by': sort_by,
        'order': order
    })




def client_page(request):
    tovars = Tovar.objects.all().order_by('id')
    for tovar in tovars:
        if tovar.discount > 0:
            tovar.discounted_price = tovar.price * (1 - tovar.discount / 100)
        else:
            tovar.discounted_price = tovar.price
    return render(request, 'client.html', {'tovars': tovars})


def guest_page(request):
    tovars = Tovar.objects.all().order_by('id')
    for tovar in tovars:
        if tovar.discount > 0:
            tovar.discounted_price = tovar.price * (1 - tovar.discount / 100)
        else:
            tovar.discounted_price = tovar.price
    return render(request, 'guest.html', {'tovars': tovars})


def logout_user(request):
    logout(request)
    return redirect('home')


def tovar_form(request, tovar_id=None):
    if tovar_id:
        tovar = get_object_or_404(Tovar, id=tovar_id)
    else:
        tovar = None

    # Получаем все записи для выпадающих списков
    name_tovars = NameTovar.objects.all()
    suppliers = Supplier.objects.all()
    producers = Producer.objects.all()
    categories = Category.objects.all()

    if request.method == 'POST':
        if not tovar:
            tovar = Tovar()

        tovar.art = request.POST.get('art')
        tovar.unit = request.POST.get('unit')
        tovar.price = request.POST.get('price')
        tovar.discount = request.POST.get('discount', 0)
        tovar.amount = request.POST.get('amount')
        tovar.description = request.POST.get('description')
        tovar.photo = request.POST.get('photo')

        tovar.title = NameTovar.objects.get(id=request.POST.get('title'))
        tovar.supplier = Supplier.objects.get(id=request.POST.get('supplier'))
        tovar.producer = Producer.objects.get(id=request.POST.get('producer'))
        tovar.category = Category.objects.get(id=request.POST.get('category'))

        tovar.save()

        if request.session.get('user_role_id') == 1:
            return redirect('admin_page')
        else:
            return redirect('manager_page')

    return render(request, 'tovar_form.html', {
        'tovar': tovar,
        'name_tovars': name_tovars,
        'suppliers': suppliers,
        'producers': producers,
        'categories': categories
    })


def tovar_delete(request, tovar_id):
    # Проверка прав (только админ)
    if request.session.get('user_role_id') != 1:
        return redirect('home')

    tovar = get_object_or_404(Tovar, id=tovar_id)

    # Проверяем, есть ли товар в заказах
    if OrderTovar.objects.filter(tovar=tovar).exists():
        # Товар есть в заказах - нельзя удалить
        messages.error(request, 'Этот товар нельзя удалить, так как он присутствует в заказах')
        return redirect('admin_page')

    # Товара нет в заказах - удаляем
    tovar.delete()
    messages.success(request, 'Товар успешно удален')
    return redirect('admin_page')