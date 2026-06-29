from auth_app.utils import decode_token
from auth_app.models import User


class JWTAuthMiddleware:
    """
    Svoy middleware - do obrabotki lyubogo zaprosa opredelyaem polzovatelya.
    Smotrim v header Authorization: Bearer <token>
    Prisvaivayem request.current_user
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        request.current_user = None  # po umolchaniyu - anonimnyy

        auth_header = request.headers.get('Authorization', '')

        if auth_header.startswith('Bearer '):
            token = auth_header.split(' ')[1]
            payload = decode_token(token)

            if payload:
                try:
                    user = User.objects.get(id=payload['user_id'], is_active=True)
                    request.current_user = user
                except User.DoesNotExist:
                    pass  # polzovatel ne nayden ili udalyon

        response = self.get_response(request)
        return response
