from tempfile import TemporaryDirectory

from django.test import TestCase, override_settings


class SellViewTests(TestCase):
    def test_sell_renders_when_pdf_directory_does_not_exist(self):
        with TemporaryDirectory() as media_root:
            with override_settings(MEDIA_ROOT=media_root):
                response = self.client.get('/sell/')

        self.assertEqual(response.status_code, 200)
