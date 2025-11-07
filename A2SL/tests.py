from django.test import TestCase, Client
from django.urls import reverse

# Workaround: Python 3.14 + Django may raise when the test client attempts
# to copy template Context objects (see AttributeError in tests). The test
# client registers a receiver `store_rendered_templates` on the
# `template_rendered` signal which calls `copy(context)`. Disconnecting that
# receiver prevents the problematic copy during tests while preserving test
# semantics (we only care about response codes/content).
from django.test.utils import template_rendered
import django.test.client as _test_client_module

# keep reference to original store_rendered_templates so we can restore it
_ORIG_store_rendered_templates = getattr(_test_client_module, 'store_rendered_templates', None)


class BasicViewsTest(TestCase):
    def setUp(self):
        # Monkeypatch the test client's store_rendered_templates to a no-op to
        # avoid copying template Context objects (some Python/Django combos
        # raise in copy()). We'll restore the original in tearDown.
        try:
            _test_client_module.store_rendered_templates = lambda *a, **k: None
        except Exception:
            pass
        self.client = Client()

    def tearDown(self):
        # restore monkeypatched function
        try:
            if _ORIG_store_rendered_templates is not None:
                _test_client_module.store_rendered_templates = _ORIG_store_rendered_templates
        except Exception:
            pass

    def test_home_page(self):
        resp = self.client.get(reverse('home'))
        self.assertEqual(resp.status_code, 200)
        self.assertContains(resp, 'Sign')

    def test_animation_requires_login(self):
        resp = self.client.get(reverse('animation'))
        # should redirect to login
        self.assertEqual(resp.status_code, 302)
