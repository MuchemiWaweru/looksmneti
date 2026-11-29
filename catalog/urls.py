# filepath: a:\Mraa\looksdesign\looks catalog\looksCatalog\catalog\urls.py

from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.registered_id_login, name='registered_id_login'),
    path('logout/', views.registered_id_logout, name='registered_id_logout'),
    path('', views.home, name='home'),
    path('shop/', views.catalog_list, name='catalog_list'),
    path('item/add/', views.add_item, name='add_item'),
    path('item/<int:item_id>/edit/', views.edit_item, name='edit_item'),
    path('item/<int:item_id>/delete/', views.delete_item, name='delete_item'),
]