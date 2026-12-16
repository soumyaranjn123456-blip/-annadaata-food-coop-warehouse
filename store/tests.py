from django.contrib.auth.models import User
from django.test import TestCase

from basic.models import Item, Stock


class StoreViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='farmer', password='pass12345')
        self.client.force_login(self.user)

    def test_empty_inventory_renders(self):
        response = self.client.get('/store/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['dict'], {})
        self.assertFalse(response.context['dict2'].exists())

    def test_inventory_sums_stocks_and_includes_zero_stock_items(self):
        item = Item.objects.create(name='Apples', max_storage_time=10)
        Item.objects.create(name='Oranges', max_storage_time=10)
        Stock.objects.create(
            master=self.user,
            item=item,
            quantity=2,
            stored_date='2026-01-01',
        )
        Stock.objects.create(
            master=self.user,
            item=item,
            quantity=3,
            stored_date='2026-01-02',
        )

        response = self.client.get('/store/')

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context['dict'], {'Apples': 5, 'Oranges': 0})
        self.assertEqual(response.context['dict2'].count(), 2)
