"""Mafia-style anti-fraud deduction cases, alibis, and cross-examination responses."""
import random

MAFIA_CASES = [
    {
        "code": "swift_heist",
        "title": {
            "uz": "Tungi SWIFT o'tkazmasi",
            "ru": "Ночной перевод SWIFT",
            "en": "Midnight SWIFT Wire",
        },
        "incident": {
            "uz": "Soat 02:14 da tranzit hisobga 45 000 dollar chiqarilgan. O'tkazma faqat 3-qavatdagi ichki terminaldan tasdiqlanishi mumkin edi.",
            "ru": "В 02:14 на транзитный счёт ушло 45 000 долларов. Подтвердить перевод можно было только с терминала на 3-м этаже.",
            "en": "At 02:14, $45,000 moved to a transit account. Only a terminal on the 3rd floor could authorize the wire.",
        },
        "innocent_alibis": [
            {
                "uz": "Soat 21:00 da ofisdan chiqqanman, turniket jurnalida vaqti bor.",
                "ru": "Я вышел из офиса в 21:00, отметка есть в журнале турникета.",
                "en": "I badged out at 21:00. Turnstile logs confirm my exit.",
            },
            {
                "uz": "Tungi navbatchilikda 1-qavat server xonasida edim, 3-qavatga chiqmadim.",
                "ru": "На ночной смене дежурил в серверной на 1-м этаже, на 3-й не поднимался.",
                "en": "I worked night shift in the 1st-floor server room and stayed downstairs.",
            },
            {
                "uz": "Uyda edim, soat 02:00 da VPN ulanishim uzilgan edi.",
                "ru": "Был дома, моё VPN-соединение закрылось ещё в 02:00.",
                "en": "I was home. My VPN session closed at 02:00.",
            },
        ],
        "fraudster_alibis": [
            {
                "uz": "Kechasi uyda hisobot yozdim, ofisga umuman kelmadim (lekin kartasi 01:50 da 3-qavat eshigini ochgan).",
                "ru": "Ночью писал отчёт из дома, в офис не приезжал (но пропуск открыл дверь 3-го этажа в 01:50).",
                "en": "I wrote reports from home all night (yet badge logs show 3rd-floor entry at 01:50).",
            },
            {
                "uz": "3-qavatga faqat choy olishga kirdim, kompyuterga tegmadim (lekin sessiya 18 daqiqa ochiq turgan).",
                "ru": "Зашёл на 3-й этаж только за чаем, компьютер не трогал (но сессия была активна 18 минут).",
                "en": "I only stopped by the 3rd floor for tea and touched no PC (yet a terminal stayed active 18 minutes).",
            },
        ],
    },
    {
        "code": "vendor_iban",
        "title": {
            "uz": "Almashtirilgan IBAN",
            "ru": "Подмена счёта поставщика",
            "en": "Swapped Vendor IBAN",
        },
        "incident": {
            "uz": "Tushlik payti (13:20) qurilish pudratchisining IBAN raqami begona hisobga o'zgartirilgan. O'zgarish ichki ERP kaliti bilan imzolangan.",
            "ru": "В обед (13:20) IBAN подрядчика заменили на чужой счёт. Изменение подписано внутренним ключом ERP.",
            "en": "During lunch (13:20), a contractor's IBAN changed to an outside account using an internal ERP key.",
        },
        "innocent_alibis": [
            {
                "uz": "13:00 dan 14:00 gacha mijoz bilan Zoom uchrashuvida edim, yozuvi saqlangan.",
                "ru": "С 13:00 до 14:00 вёл звонок с клиентом в Zoom, запись сохранена.",
                "en": "From 13:00 to 14:00 I hosted a recorded Zoom call with a client.",
            },
            {
                "uz": "Menda ERP rekvizitlarini tahrirlash huquqi yo'q, faqat ko'rish rejimida ishlayman.",
                "ru": "У меня нет прав на изменение реквизитов в ERP, доступ только на чтение.",
                "en": "My ERP account has read-only permissions and cannot edit bank details.",
            },
            {
                "uz": "Tushlikda hamkasblar bilan oshxonada edim, noutbukim qulflangan holatda qolgan.",
                "ru": "В обед сидел с коллегами в столовой, ноутбук оставался заблокированным.",
                "en": "I ate lunch in the cafeteria with two colleagues while my laptop stayed locked.",
            },
        ],
        "fraudster_alibis": [
            {
                "uz": "13:20 da tizim yangilanishini tekshirdim, rekvizitlar bo'limiga kirmadim (lekin ERP logida 2 ta tahrir bor).",
                "ru": "В 13:20 проверял обновление системы, в реквизиты не заходил (но в логе ERP зафиксировано 2 правки).",
                "en": "At 13:20 I only checked a system update (yet ERP logs show two edits to vendor fields).",
            },
        ],
    },
    {
        "code": "db_export",
        "title": {
            "uz": "Mijozlar bazasi sizib chiqishi",
            "ru": "Выгрузка базы клиентов",
            "en": "Client Database Leak",
        },
        "incident": {
            "uz": "Kechki 19:40 da 4 200 ta VIP mijoz telefon raqami CSV faylda yuklab olingan va tashqi pochtaga jo'natilgan.",
            "ru": "В 19:40 список из 4 200 VIP-клиентов выгрузили в CSV и отправили на внешнюю почту.",
            "en": "At 19:40, 4,200 VIP phone records exported to CSV and went to an external mailbox.",
        },
        "innocent_alibis": [
            {
                "uz": "18:30 da ish vaqtim tugab, hisobimdan chiqib ketganman.",
                "ru": "В 18:30 завершил смену и вышел из учётной записи.",
                "en": "My shift ended at 18:30 and I signed out of my workstation.",
            },
            {
                "uz": "CRM bazasiga kirishim faqat kredit bo'limi bilan cheklangan, VIP ro'yxat menga yopiq.",
                "ru": "Мой доступ к CRM ограничен кредитным отделом, VIP-база для меня закрыта.",
                "en": "My CRM profile only covers retail loans and blocks VIP client tables.",
            },
            {
                "uz": "19:30 dan 20:15 gacha xavfsizlik yig'ilishida qatnashdim.",
                "ru": "С 19:30 до 20:15 присутствовал на планёрке службы безопасности.",
                "en": "Between 19:30 and 20:15 I attended the weekly security briefing.",
            },
        ],
        "fraudster_alibis": [
            {
                "uz": "19:40 da oylik statistika uchun kichik jadval oldim, tashqariga hech narsa yubormadim (pochta shlyuzida 14 MB fayl ko'ringan).",
                "ru": "В 19:40 скачал малую таблицу для отчёта, наружу ничего не слал (на почтовом шлюзе виден файл 14 МБ).",
                "en": "At 19:40 I pulled a small summary sheet and sent nothing externally (mail gateway logged a 14 MB attachment).",
            },
        ],
    },
]

SYSTEM_LINES = {
    "room_created": {
        "uz": "Stol {code} ochildi. Kodni jamoaga yuboring yoki o'yinni boshlang.",
        "ru": "Стол {code} открыт. Отправьте код коллегам или начните игру.",
        "en": "Table {code} is open. Share the code or start the round.",
    },
    "match_started": {
        "uz": "Ish ochildi. Ishtirokchilarning ko'rsatmasini o'qing, savol bering va firibgarga ovoz bering.",
        "ru": "Дело открыто. Изучите показания участников, задайте вопросы и проголосуйте.",
        "en": "Case opened. Read everyone's alibi, question suspects, and cast your vote.",
    },
    "inspect_clean": {
        "uz": "Terminal tekshiruvi: {target} TOZA. Kirish jurnali va ruxsatlar ko'rsatmasiga mos.",
        "ru": "Проверка терминала: {target} ЧИСТ. Журнал входов совпадает с показаниями.",
        "en": "Terminal check: {target} is CLEAN. Access logs match their statement.",
    },
    "inspect_dirty": {
        "uz": "Terminal tekshiruvi: {target} FOSH BO'LDI! Jinoyat vaqtida aynan shu xodimning kaliti ishlatilgan.",
        "ru": "Проверка терминала: {target} УЛИКА НАЙДЕНА! В момент инцидента использован его ключ.",
        "en": "Terminal check: {target} FLAGGED! Their security key signed the unauthorized action.",
    },
    "question_asked": {
        "uz": "{asker} -> {target}: Hodisa vaqtida nimani tasdiqlay olasiz?",
        "ru": "{asker} -> {target}: Чем подтвердите свои действия в момент инцидента?",
        "en": "{asker} -> {target}: How do you verify your whereabouts during the incident?",
    },
}


def pick_case(seed_str: str = "") -> dict:
    if seed_str:
        for c in MAFIA_CASES:
            if c["code"] == seed_str:
                return c
    return random.choice(MAFIA_CASES)


def system_line(key: str, lang: str, **fmt) -> str:
    texts = SYSTEM_LINES[key]
    return texts.get(lang, texts["uz"]).format(**fmt)


def build_alibi_for_participant(case: dict, index: int, is_fraudster: bool, lang: str) -> str:
    if is_fraudster:
        pool = case["fraudster_alibis"]
        entry = pool[index % len(pool)]
    else:
        pool = case["innocent_alibis"]
        entry = pool[index % len(pool)]
    return entry.get(lang, entry["uz"])


def cross_examine_reply(
    *,
    target_name: str,
    is_fraudster: bool,
    other_name: str,
    lang: str,
) -> str:
    if is_fraudster:
        lines = {
            "uz": [
                f"Mening sessiyam avtomatik ochiq qolgan bo'lishi mumkin. Nega {other_name} ni tekshirmayapsizlar?",
                f"Men hech qanday o'tkazma qilmadim! Tizimda xatolik bo'lgan, {other_name} ham o'sha paytda onlayn edi.",
            ],
            "ru": [
                f"Моя сессия могла остаться открытой случайно. Почему вы не проверяете {other_name}?",
                f"Я ничего не переводил! Это сбой журнала, {other_name} тоже был в сети.",
            ],
            "en": [
                f"My terminal must have stayed logged in by mistake. Why aren't you checking {other_name}?",
                f"I didn't authorize anything! Check {other_name}, they were online around then too.",
            ],
        }
    else:
        lines = {
            "uz": [
                "Mening barcha kirish vaqtlarim xavfsizlik kamerasi va turniket bilan tasdiqlangan, bemalol tekshiring.",
                f"Men o'z joyimda edim, lekin {other_name} ning ko'rsatmasida vaqtlar bir-biriga to'g'ri kelmayapti.",
            ],
            "ru": [
                "Моё время полностью подтверждается турникетом и камерами, можете сверить.",
                f"У меня всё сходится по логам, а вот в словах {other_name} есть нестыковка по времени.",
            ],
            "en": [
                "Turnstile and camera timestamps back up my statement. Feel free to run a check on me.",
                f"My logs line up cleanly, whereas {other_name}'s timeline doesn't add up.",
            ],
        }
    opts = lines.get(lang, lines["uz"])
    return random.choice(opts)
