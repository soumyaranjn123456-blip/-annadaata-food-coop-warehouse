from django.test import TestCase


class MoreViewTests(TestCase):
    def test_post_with_unknown_item_renders(self):
        response = self.client.post('/more/', {'itemform': 'unknown'})

        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.context['item'])
