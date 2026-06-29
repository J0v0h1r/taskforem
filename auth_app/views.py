from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from auth_app.models import User, Role
from auth_app.utils import hash_password, check_password, generate_token
from auth_app.permissions import require_auth, require_permission


class RegisterView(APIView):
    """Registraciya novogo polzovatelya"""

    def post(self, request):
        data = request.data

        # proverka obyazatelnyh poley
        required = ['first_name', 'last_name', 'email', 'password', 'password_confirm']
        for field in required:
            if not data.get(field):
                return Response(
                    {'error': f'Pole {field} obyazatelno'},
                    status=status.HTTP_400_BAD_REQUEST
                )

        if data['password'] != data['password_confirm']:
            return Response(
                {'error': 'Paroli ne sovpadayut'},
                status=status.HTTP_400_BAD_REQUEST
            )

        if User.objects.filter(email=data['email']).exists():
            return Response(
                {'error': 'Polzovatel s takim email uzhe sushchestvuet'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # po umolchaniyu daem rol 'user'
        try:
            default_role = Role.objects.get(name='user')
        except Role.DoesNotExist:
            return Response(
                {'error': 'Roli ne nastroeny, obratictes k administratoru'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

        user = User.objects.create(
            first_name=data['first_name'],
            last_name=data['last_name'],
            middle_name=data.get('middle_name', ''),
            email=data['email'],
            password_hash=hash_password(data['password']),
            role=default_role,
        )

        return Response(
            {
                'message': 'Polzovatel uspeshno sozdan',
                'user_id': user.id,
                'email': user.email,
            },
            status=status.HTTP_201_CREATED
        )


class LoginView(APIView):
    """Vhod v sistemu - vozvraschaem JWT token"""

    def post(self, request):
        email = request.data.get('email')
        password = request.data.get('password')

        if not email or not password:
            return Response(
                {'error': 'Ukazite email i parol'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            # ne govorim chto polzovatl ne nayden - bezopasnost
            return Response(
                {'error': 'Neverno ukazan email ili parol'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        if not user.is_active:
            return Response(
                {'error': 'Uchetnaya zapis' + "' " + 'udalena'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        if not check_password(password, user.password_hash):
            return Response(
                {'error': 'Neverno ukazan email ili parol'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        token = generate_token(user.id)

        return Response({
            'token': token,
            'user': {
                'id': user.id,
                'email': user.email,
                'first_name': user.first_name,
                'last_name': user.last_name,
                'role': user.role.name if user.role else None,
            }
        })


class LogoutView(APIView):
    """
    Logout - na storone servera s JWT nichego ne hrаnim.
    Klient dolzhen udalit token na svoej storone.
    (v realnom proekte mozhno dobavit blacklist tokenov v Redis)
    """

    @require_auth
    def post(self, request):
        # prosto govorim chto vse ok - token invalidiruyetsya na storone klienta
        return Response({'message': 'Vy uspeshno vyshli iz sistemy'})


class ProfileView(APIView):
    """Prosmotr i obnovlenie profilya"""

    @require_auth
    def get(self, request):
        user = request.current_user
        return Response({
            'id': user.id,
            'first_name': user.first_name,
            'last_name': user.last_name,
            'middle_name': user.middle_name,
            'email': user.email,
            'role': user.role.name if user.role else None,
            'created_at': user.created_at,
        })

    @require_auth
    def patch(self, request):
        user = request.current_user
        data = request.data

        # razreshaem menyat tolko eti polya
        allowed_fields = ['first_name', 'last_name', 'middle_name']
        for field in allowed_fields:
            if field in data:
                setattr(user, field, data[field])

        # smena parolya otdelno
        if 'new_password' in data:
            if not data.get('current_password'):
                return Response(
                    {'error': 'Ukazite tekushchiy parol'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            if not check_password(data['current_password'], user.password_hash):
                return Response(
                    {'error': 'Neverno ukazan tekushchiy parol'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            user.password_hash = hash_password(data['new_password'])

        user.save()
        return Response({'message': 'Profil obnovlen'})

    @require_auth
    def delete(self, request):
        """Myagkoe udalenie - is_active=False, vosstanovit nelzya"""
        user = request.current_user
        user.is_active = False
        user.save()
        return Response({'message': 'Akkaunt udalyen. Do svidaniya!'})


class UserListView(APIView):
    """Spisok vseh polzovateley - tolko dlya admina"""

    @require_permission('users', 'read_all')
    def get(self, request):
        users = User.objects.select_related('role').filter(is_active=True)
        data = [
            {
                'id': u.id,
                'email': u.email,
                'first_name': u.first_name,
                'last_name': u.last_name,
                'role': u.role.name if u.role else None,
                'created_at': u.created_at,
            }
            for u in users
        ]
        return Response(data)


class AccessRulesView(APIView):
    """Upravlenie pravilami dostupa - tolko admin"""

    @require_permission('access_rules', 'read_all')
    def get(self, request):
        from auth_app.models import AccessRoleRule
        rules = AccessRoleRule.objects.select_related('role', 'element').all()
        data = [
            {
                'id': r.id,
                'role': r.role.name,
                'element': r.element.name,
                'read': r.read_permission,
                'read_all': r.read_all_permission,
                'create': r.create_permission,
                'update': r.update_permission,
                'update_all': r.update_all_permission,
                'delete': r.delete_permission,
                'delete_all': r.delete_all_permission,
            }
            for r in rules
        ]
        return Response(data)

    @require_permission('access_rules', 'update_all')
    def patch(self, request, rule_id):
        from auth_app.models import AccessRoleRule
        try:
            rule = AccessRoleRule.objects.get(id=rule_id)
        except AccessRoleRule.DoesNotExist:
            return Response({'error': 'Pravilo ne naydeno'}, status=404)

        permission_fields = [
            'read_permission', 'read_all_permission', 'create_permission',
            'update_permission', 'update_all_permission',
            'delete_permission', 'delete_all_permission',
        ]
        for field in permission_fields:
            if field in request.data:
                setattr(rule, field, bool(request.data[field]))

        rule.save()
        return Response({'message': 'Pravilo obnovleno'})
