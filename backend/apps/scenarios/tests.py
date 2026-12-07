from django.test import SimpleTestCase

from .counterparty_i18n import COUNTERPARTY_I18N, counterparty_for
from .curriculum_data import PROGRESSIVE_CURRICULUM


class _T:
    def __init__(self, slug, name="Sardor (Bank xodimi)", role="Kiruvchi qo'ng'iroq", translations=None):
        self.slug = slug
        self.counterparty_name = name
        self.counterparty_role = role
        self.translations = translations or {}


class CounterpartyI18nTests(SimpleTestCase):
    def test_every_curriculum_case_has_ru_and_en_names(self):
        for case in PROGRESSIVE_CURRICULUM:
            for lang in ("ru", "en"):
                self.assertIn(lang, COUNTERPARTY_I18N.get(case["slug"], {}), case["slug"])

    def test_uzbek_keeps_original_and_others_are_translated(self):
        t = _T("u2-call-sms-code")
        self.assertEqual(counterparty_for(t, "uz"), ("Sardor (Bank xodimi)", "Kiruvchi qo'ng'iroq"))
        self.assertEqual(counterparty_for(t, "en"), ("Sardor (bank employee)", "Incoming call"))

    def test_template_translation_wins(self):
        t = _T("u2-call-sms-code", translations={"ru": {"counterparty_name": "X", "counterparty_role": "Y"}})
        self.assertEqual(counterparty_for(t, "ru"), ("X", "Y"))
