import os
from tempfile import TemporaryDirectory

from django.contrib.auth.models import User
from django.test import TestCase, override_settings

from basic.models import Item, Stock


class BuyViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='demo', password='pass12345')
        self.client.force_login(self.user)

    def test_write_pdf_creates_media_directory_when_missing(self):
        with TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                response = self.client.get('/buy/save/')
                pdf_dir = os.path.join(media_root, 'pdf')
                pdf_files = os.listdir(pdf_dir)

        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(pdf_files), 1)
        self.assertTrue(pdf_files[0].endswith('.pdf'))

    def test_adding_item_creates_stock_visible_in_store(self):
        response = self.client.post('/buy/', {
            'action': 'add_item',
            'name': 'Apples',
            'quantity': '5',
            'price': '2.50',
        })

        self.assertRedirects(response, '/buy/')
        item = Item.objects.get(name='Apples')
        self.assertEqual(item.price, 2.5)
        self.assertEqual(item.max_storage_time, 365)
        self.assertEqual(
            Stock.objects.get(master=self.user, item=item).quantity,
            5,
        )

        response = self.client.get('/store/')
        self.assertEqual(response.context['dict'], {'Apples': 5})

    def test_buy_adds_and_sell_subtracts_only_users_stock(self):
        other_user = User.objects.create_user(username='other', password='pass12345')
        item = Item.objects.create(name='Apples', max_storage_time=365, price=2.5)
        Stock.objects.create(
            master=self.user,
            item=item,
            quantity=5,
            stored_date='2026-01-01',
        )
        other_stock = Stock.objects.create(
            master=other_user,
            item=item,
            quantity=8,
            stored_date='2026-01-01',
        )

        self.client.post('/buy/', {
            'action': 'buy',
            'item_id': item.pk,
            'quantity': 2,
        })
        self.client.post('/buy/', {
            'action': 'sell',
            'item_id': item.pk,
            'quantity': 3,
        })

        self.assertEqual(
            sum(Stock.objects.filter(master=self.user, item=item).values_list('quantity', flat=True)),
            4,
        )
        self.assertEqual(Stock.objects.get(pk=other_stock.pk).quantity, 8)

        self.client.post('/buy/', {
            'action': 'sell',
            'item_id': item.pk,
            'quantity': 5,
        })
        self.assertEqual(
            sum(Stock.objects.filter(master=self.user, item=item).values_list('quantity', flat=True)),
            4,
        )
