from auth_app.models import AccessRoleRule
from rest_framework.response import Response
from rest_framework import status


def check_permission(user, element_name: str, permission: str) -> bool:
    """
    Proveryaem imeet li polzovatel nuzhnoe pravo k resursu.
    
    element_name - nazvanie resursa (products, orders, users...)
    permission - nazvanie prava (read, create, update_all i t.d.)
    """
    if user is None:
        return False

    try:
        rule = AccessRoleRule.objects.select_related('element', 'role').get(
            role=user.role,
            element__name=element_name
        )
        return getattr(rule, f'{permission}_permission', False)
    except AccessRoleRule.DoesNotExist:
        return False


def require_auth(view_func):
    """Dekorator - proverit chto polzovatel avtorizovan"""
    def wrapper(self, request, *args, **kwargs):
        if request.current_user is None:
            return Response(
                {'error': 'Neobhodima avtorizaciya'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        return view_func(self, request, *args, **kwargs)
    return wrapper


def require_permission(element_name: str, permission: str):
    """Dekorator - proverit konkretnoye pravo"""
    def decorator(view_func):
        def wrapper(self, request, *args, **kwargs):
            if request.current_user is None:
                return Response(
                    {'error': 'Neobhodima avtorizaciya'},
                    status=status.HTTP_401_UNAUTHORIZED
                )
            if not check_permission(request.current_user, element_name, permission):
                return Response(
                    {'error': 'Dostup zapreshchen'},
                    status=status.HTTP_403_FORBIDDEN
                )
            return view_func(self, request, *args, **kwargs)
        return wrapper
    return decorator
