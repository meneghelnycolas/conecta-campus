from functools import wraps

from django.contrib.auth.views import redirect_to_login
from django.core.exceptions import PermissionDenied


def perfil_requerido(*perfis):
    """So deixa passar quem esta logado e tem um dos perfis informados."""
    def decorador(view):
        @wraps(view)
        def interna(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect_to_login(request.get_full_path())
            if request.user.perfil not in perfis:
                raise PermissionDenied  # erro 403
            return view(request, *args, **kwargs)
        return interna
    return decorador
