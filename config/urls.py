from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('contas/', include('django.contrib.auth.urls')),  # login, logout...
    path('', RedirectView.as_view(pattern_name='catalogo'), name='home'),
    path('', include('emprestimos.urls')),
]
