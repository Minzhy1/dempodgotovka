from django.urls import path
from proj import views

urlpatterns = [
    path('', views.login_user, name='home'),
    path('login/', views.login_user, name='login'),
    path('logout/', views.logout_user, name='logout'),
    path('client/', views.client_page, name='client_page'),
    path('guest/', views.guest_page, name='guest_page'),
    path('admin/', views.admin_page, name='admin_page'),
    path('manager/', views.manager_page, name='manager_page'),
    path('tovar/add/', views.tovar_form, name='tovar_add'),
    path('tovar/edit/<int:tovar_id>/', views.tovar_form, name='tovar_edit'),
    path('tovar/delete/<int:tovar_id>/', views.tovar_delete, name='tovar_delete'),
]

