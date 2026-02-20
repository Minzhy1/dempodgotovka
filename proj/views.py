from django.shortcuts import render, redirect
from django.contrib.auth import logout
from .models import User, Tovar
from django.db.models import Q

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