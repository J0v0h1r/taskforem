"""
Mock-views dlya biznes-obyektov.
Tablicy v BD ne sozdayu - vozvращаyu testovye dannye.
Sistema avtorizacii zdes rabotaet polnostyu.
"""
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from auth_app.permissions import require_auth, require_permission, check_permission


# --- FEYKOVYE DANNYE ---

MOCK_PRODUCTS = [
    {'id': 1, 'name': 'Noutbuk Lenovo IdeaPad', 'price': 45000, 'stock': 12, 'owner_id': 2},
    {'id': 2, 'name': 'Mysh besprovodnaya Logitech', 'price': 2500, 'stock': 50, 'owner_id': 2},
    {'id': 3, 'name': 'Klaviatura mekhanicheskaya', 'price': 8900, 'stock': 8, 'owner_id': 2},
    {'id': 4, 'name': 'Monitor 27 dyuymov', 'price': 32000, 'stock': 5, 'owner_id': 3},
]

MOCK_ORDERS = [
    {'id': 1, 'product_id': 1, 'quantity': 2, 'status': 'oformlen', 'owner_id': 3},
    {'id': 2, 'product_id': 3, 'quantity': 1, 'status': 'dostavlyaetsya', 'owner_id': 3},
    {'id': 3, 'product_id': 2, 'quantity': 5, 'status': 'oformlen', 'owner_id': 1},
]

MOCK_SHOPS = [
    {'id': 1, 'name': 'Technopark Tsentr', 'city': 'Moskva', 'address': 'ul. Lenina 12'},
    {'id': 2, 'name': 'Electromir', 'city': 'SPb', 'address': 'Nevskiy pr. 45'},
]


class ProductListView(APIView):
    """
    Tovary - mock view
    GET /api/products/ - spisok tovarov (nuzhno pravo read)
    POST /api/products/ - sozdat tovar (nuzhno pravo create)
    """

    def get(self, request):
        if request.current_user is None:
            return Response({'error': 'Neobhodima avtorizaciya'}, status=401)

        can_read_all = check_permission(request.current_user, 'products', 'read_all')
        can_read = check_permission(request.current_user, 'products', 'read')

        if not can_read and not can_read_all:
            return Response({'error': 'Dostup zapreshchen'}, status=403)

        # gost i user vidyat vse tovary (read_all=True u oboikh)
        return Response(MOCK_PRODUCTS)

    def post(self, request):
        if request.current_user is None:
            return Response({'error': 'Neobhodima avtorizaciya'}, status=401)

        if not check_permission(request.current_user, 'products', 'create'):
            return Response({'error': 'Dostup zapreshchen - nelzya sozdavat tovary'}, status=403)

        # imituruem sozdanie
        new_product = {
            'id': len(MOCK_PRODUCTS) + 1,
            **request.data,
            'owner_id': request.current_user.id,
        }
        return Response(new_product, status=201)


class ProductDetailView(APIView):
    """Konkretnyy tovar"""

    def get(self, request, pk):
        if request.current_user is None:
            return Response({'error': 'Neobhodima avtorizaciya'}, status=401)

        if not check_permission(request.current_user, 'products', 'read'):
            return Response({'error': 'Dostup zapreshchen'}, status=403)

        product = next((p for p in MOCK_PRODUCTS if p['id'] == pk), None)
        if not product:
            return Response({'error': 'Tovar ne nayden'}, status=404)
        return Response(product)

    def patch(self, request, pk):
        if request.current_user is None:
            return Response({'error': 'Neobhodima avtorizaciya'}, status=401)

        product = next((p for p in MOCK_PRODUCTS if p['id'] == pk), None)
        if not product:
            return Response({'error': 'Tovar ne nayden'}, status=404)

        can_update_all = check_permission(request.current_user, 'products', 'update_all')
        can_update_own = check_permission(request.current_user, 'products', 'update')
        is_owner = product['owner_id'] == request.current_user.id

        if not can_update_all and not (can_update_own and is_owner):
            return Response({'error': 'Dostup zapreshchen - nelzya redaktirovat chuzhoy tovar'}, status=403)

        return Response({**product, **request.data, 'message': 'Tovar obnovlen (mock)'})

    def delete(self, request, pk):
        if request.current_user is None:
            return Response({'error': 'Neobhodima avtorizaciya'}, status=401)

        product = next((p for p in MOCK_PRODUCTS if p['id'] == pk), None)
        if not product:
            return Response({'error': 'Tovar ne nayden'}, status=404)

        can_delete_all = check_permission(request.current_user, 'products', 'delete_all')
        can_delete_own = check_permission(request.current_user, 'products', 'delete')
        is_owner = product['owner_id'] == request.current_user.id

        if not can_delete_all and not (can_delete_own and is_owner):
            return Response({'error': 'Dostup zapreshchen'}, status=403)

        return Response({'message': f'Tovar {pk} udalen (mock)'})


class OrderListView(APIView):
    """Zakazy"""

    def get(self, request):
        if request.current_user is None:
            return Response({'error': 'Neobhodima avtorizaciya'}, status=401)

        can_read_all = check_permission(request.current_user, 'orders', 'read_all')
        can_read = check_permission(request.current_user, 'orders', 'read')

        if not can_read and not can_read_all:
            return Response({'error': 'Dostup zapreshchen'}, status=403)

        if can_read_all:
            # admin i manager vidyat vse zakazy
            return Response(MOCK_ORDERS)
        else:
            # obychnyy user vidit tolko svoi
            my_orders = [o for o in MOCK_ORDERS if o['owner_id'] == request.current_user.id]
            return Response(my_orders)

    def post(self, request):
        if request.current_user is None:
            return Response({'error': 'Neobhodima avtorizaciya'}, status=401)

        if not check_permission(request.current_user, 'orders', 'create'):
            return Response({'error': 'Dostup zapreshchen'}, status=403)

        new_order = {
            'id': len(MOCK_ORDERS) + 1,
            **request.data,
            'status': 'oformlen',
            'owner_id': request.current_user.id,
        }
        return Response(new_order, status=201)


class ShopListView(APIView):
    """Magaziny - dostupny vsem vklyuchaya gostey"""

    def get(self, request):
        if request.current_user is None:
            return Response({'error': 'Neobhodima avtorizaciya'}, status=401)

        if not check_permission(request.current_user, 'shops', 'read'):
            return Response({'error': 'Dostup zapreshchen'}, status=403)

        return Response(MOCK_SHOPS)
