from django.urls import path,include
from . import views

urlpatterns = [
    path('',views.register,name='register'),
    path('login/',views.user_login,name='login'),
    path('logout/',views.user_logout,name='logout'),
    path('dashboard/',views.dashboard,name='dashboard'),
    path('books/',views.book_list,name='book_list'),
    path('add_book/',views.add_book,name='add_book'),
    path('edit_book/<str:book_id>/',views.edit_book,name='edit_book'),
    path('delete_book/<str:book_id>/',views.delete_book,name='delete_book'),
]
