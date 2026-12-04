from django.urls import path

from . import views

urlpatterns = [
    path('catalogo/', views.catalogo, name='catalogo'),
    path('materiais/novo/', views.material_novo, name='material_novo'),
    path('pedidos/', views.pedido_lista, name='pedido_lista'),
    path('pedidos/novo/', views.pedido_novo, name='pedido_novo'),
    path('pedidos/<int:pk>/', views.pedido_detalhe, name='pedido_detalhe'),
    path('pedidos/<int:pk>/aprovar/', views.pedido_aprovar, name='pedido_aprovar'),
    path('pedidos/<int:pk>/recusar/', views.pedido_recusar, name='pedido_recusar'),
    path('pedidos/<int:pk>/retirar/', views.pedido_retirar, name='pedido_retirar'),
    path('pedidos/<int:pk>/devolver/', views.pedido_devolver, name='pedido_devolver'),
]
