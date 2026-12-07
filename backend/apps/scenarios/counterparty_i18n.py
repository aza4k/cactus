"""
Counterparty name and role per language. ScenarioTemplate stores them once (in Uzbek), which
leaked Uzbek into the Russian and English UI. The template's own value stays the Uzbek text and
the key for the caller's voice.
"""

COUNTERPARTY_I18N: dict[str, dict[str, tuple[str, str]]] = {
    "u1-sms-prize": {
        "ru": ("Призовой центр", "+998 93 812-44-19"),
        "en": ("Prize Centre", "+998 93 812-44-19"),
    },
    "u1-friend-loan": {
        "ru": ("Джамшид (новый номер)", "@user_994812"),
        "en": ("Jamshid (new number)", "@user_994812"),
    },
    "u1-real-lunch": {
        "ru": ("Дильдора (офис-менеджер)", "dildora@kompaniya.uz"),
        "en": ("Dildora (office manager)", "dildora@kompaniya.uz"),
    },
    "u1-parcel-fee": {
        "ru": ("Служба доставки", "info@uzpost-manzil.top"),
        "en": ("Delivery service", "info@uzpost-manzil.top"),
    },
    "u2-call-sms-code": {
        "ru": ("Сардор (сотрудник банка)", "Входящий звонок"),
        "en": ("Sardor (bank employee)", "Incoming call"),
    },
    "u2-call-real-courier": {
        "ru": ("Акмал (курьер доставки воды)", "Заказ №408"),
        "en": ("Akmal (water delivery courier)", "Order #408"),
    },
    "u2-call-relatives-panic": {
        "ru": ("Неизвестный (следователь)", "Скрытый номер"),
        "en": ("Unknown (investigator)", "Hidden number"),
    },
    "u2-call-safe-account": {
        "ru": ("Алишер (Центральный банк)", "Подменённый номер"),
        "en": ("Alisher (Central Bank)", "Spoofed number"),
    },
    "u3-olx-fake-link": {
        "ru": ("Покупатель (оплата доставки)", "Сделка по объявлению"),
        "en": ("Buyer (delivery payment)", "Online listing sale"),
    },
    "u3-fake-screenshot-pay": {
        "ru": ("Покупатель Ботир", "Оплата в магазине"),
        "en": ("Buyer Botir", "Shop payment"),
    },
    "u3-real-salary-slip": {
        "ru": ("Бухгалтерия", "Официальная зарплата"),
        "en": ("Accounting department", "Official salary"),
    },
    "u3-ceo-urgent-wire": {
        "ru": ("Генеральный директор (чужая почта)", "direktor.ofis77@gmail.com"),
        "en": ("CEO (outside mailbox)", "direktor.ofis77@gmail.com"),
    },
    "u4-lookalike-domain": {
        "ru": ("Почтовая служба", "support@kapita1bank.uz"),
        "en": ("Mail service", "support@kapita1bank.uz"),
    },
    "u4-changed-iban": {
        "ru": ("ООО «Поставщик»", "Счёт-фактура №88"),
        "en": ("Supplier LLC", "Invoice #88"),
    },
    "u4-real-it-notice": {
        "ru": ("Внутренний ИТ-отдел", "it@kompaniya.uz"),
        "en": ("Internal IT department", "it@kompaniya.uz"),
    },
    "u4-fake-tax-fine": {
        "ru": ("Налоговая проверка", "shtraf-uz@mail-box99.ru"),
        "en": ("Tax inspection", "shtraf-uz@mail-box99.ru"),
    },
    "u5-hr-bonus-trap": {
        "ru": ("Отдел кадров", "hr-mukofot@company-bonus.net"),
        "en": ("HR department", "hr-mukofot@company-bonus.net"),
    },
    "u5-qr-wifi-swap": {
        "ru": ("Неизвестное QR-объявление", "Листовка в лифте офиса"),
        "en": ("Unknown QR notice", "Flyer in the office lift"),
    },
    "u5-legit-escrow-audit": {
        "ru": ("Казначейство (двойное подтверждение)", "Договор №2026-09"),
        "en": ("Treasury (dual approval)", "Contract #2026-09"),
    },
    "u5-deepfake-boss": {
        "ru": ("ФИНАЛ РАЗДЕЛА: поддельный голос + тайный платёж", "Комбинированная атака"),
        "en": ("UNIT FINALE: fake voice + secret payment", "Combined attack"),
    },
    "boss-operation-chimera": {
        "ru": ("Синдикат «Химера»", "Многовекторная атака: дипфейк + SWIFT-эскроу"),
        "en": ("Operation Chimera Syndicate", "Multi-vector deepfake + SWIFT escrow attack"),
    },
}


def counterparty_for(template, lang: str) -> tuple[str, str]:
    """(name, role) for the UI in `lang`; Uzbek and unknown slugs use the template's own text."""
    loc = (template.translations or {}).get(lang) or {}
    if loc.get("counterparty_name"):
        return loc["counterparty_name"], loc.get("counterparty_role", template.counterparty_role)
    pair = COUNTERPARTY_I18N.get(template.slug, {}).get(lang)
    if pair:
        return pair
    return template.counterparty_name, template.counterparty_role
