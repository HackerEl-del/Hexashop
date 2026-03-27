from django.urls import path
from .views import *

urlpatterns = [
    path('', home, name='home'),
    path('signup/', signup, name='signup'),
    path('signin/', signin, name='signin'),
    path('signout/', signout, name='signout'),
    path('products/', products, name='products'),
    path('about/', about, name='about'),
    path('contact/', contact, name='contact'),
    path('basket/', basket, name='basket'),
    path("success/", success, name="success"),
    path("cancel/", cancel, name="cancel"),
    path("likes/", likes, name="likes"),
    path('likes/<int:pk>/', like_toggle, name='like_toggle'),
    path('product/<int:pk>/', single_product, name='product'),
    path("basket_update/<int:pk>/", basket_update, name="basket_update"),
    path("basket_remove/<int:pk>/", basket_remove, name="basket_remove"),
    path("basket_add/<int:pk>/", basket_add, name="basket_add"),
]
