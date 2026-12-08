"""
20 Progressive, Human-Written Scenarios (Unit 1 Beginner -> Unit 5 Finale).
Written in natural, everyday Uzbek, Russian, and English, zero robotic AI jargon.
"""
from apps.scenarios.call_scripts import apply_call_scripts


def _make_msg_case(
    *,
    slug: str,
    unit: int,
    step: int,
    diff: str,
    elo: int,
    rep: int = 0,
    is_real: bool = False,
    tactic: str = "domain_spoofing",
    urgency: bool = True,
    authority: bool = False,
    sender_name: str,
    sender_addr: str,
    uz: dict,
    ru: dict,
    en: dict,
) -> dict:
    for d in (uz, ru, en):
        d["unit_number"] = unit
        d["step_order"] = step
    return {
        "slug": slug,
        "channel": "phishing",
        "difficulty": diff,
        "scenario_elo": elo,
        "min_reputation_required": rep,
        "is_boss_scenario": diff == "boss",
        "is_real_character": is_real,
        "counterparty_name": sender_name,
        "counterparty_role": sender_addr,
        "primary_tactic_code": "legitimate_protocol" if is_real else tactic,
        "uses_urgency": urgency,
        "uses_authority": authority,
        "avg_completion_seconds": 90,
        "time_limit_seconds": 0 if unit <= 2 else 160,
        "attention_sector": "header",
        "ai_system_prompt": sender_name,
        "translations": {"uz": uz, "ru": ru, "en": en},
    }


def _make_call_case(
    *,
    slug: str,
    unit: int,
    step: int,
    diff: str,
    elo: int,
    rep: int = 0,
    is_real: bool = False,
    tactic: str = "urgency_authority",
    caller_name: str,
    caller_role: str,
    uz: dict,
    ru: dict,
    en: dict,
) -> dict:
    for d in (uz, ru, en):
        d["unit_number"] = unit
        d["step_order"] = step
    return {
        "slug": slug,
        "channel": "phone_call",
        "difficulty": diff,
        "scenario_elo": elo,
        "min_reputation_required": rep,
        "is_boss_scenario": False,
        "is_real_character": is_real,
        "counterparty_name": caller_name,
        "counterparty_role": caller_role,
        "primary_tactic_code": "legitimate_protocol" if is_real else tactic,
        "uses_urgency": not is_real,
        "uses_authority": not is_real,
        "avg_completion_seconds": 95,
        "time_limit_seconds": 0 if unit <= 2 else 150,
        "attention_sector": "caller_id",
        "ai_system_prompt": caller_name,
        "translations": {"uz": uz, "ru": ru, "en": en},
    }


def _make_tx_case(
    *,
    slug: str,
    unit: int,
    step: int,
    diff: str,
    elo: int,
    rep: int = 0,
    is_real: bool = False,
    tactic: str = "reverse_payout_trap",
    sender_name: str,
    sender_role: str,
    uz: dict,
    ru: dict,
    en: dict,
) -> dict:
    for d in (uz, ru, en):
        d["unit_number"] = unit
        d["step_order"] = step
    return {
        "slug": slug,
        "channel": "transaction",
        "difficulty": diff,
        "scenario_elo": elo,
        "min_reputation_required": rep,
        "is_boss_scenario": False,
        "is_real_character": is_real,
        "counterparty_name": sender_name,
        "counterparty_role": sender_role,
        "primary_tactic_code": "legitimate_protocol" if is_real else tactic,
        "uses_urgency": not is_real,
        "uses_authority": False,
        "avg_completion_seconds": 100,
        "time_limit_seconds": 160,
        "attention_sector": "wire_fields",
        "ai_system_prompt": sender_name,
        "translations": {"uz": uz, "ru": ru, "en": en},
    }


def _make_doc_case(
    *,
    slug: str,
    unit: int,
    step: int,
    diff: str,
    elo: int,
    rep: int = 0,
    is_real: bool = False,
    is_boss: bool = False,
    tactic: str = "forged_mandate_malware",
    sender_name: str,
    sender_role: str,
    uz: dict,
    ru: dict,
    en: dict,
) -> dict:
    for d in (uz, ru, en):
        d["unit_number"] = unit
        d["step_order"] = step
    return {
        "slug": slug,
        "channel": "document",
        "difficulty": diff,
        "scenario_elo": elo,
        "min_reputation_required": rep,
        "is_boss_scenario": is_boss,
        "is_real_character": is_real,
        "counterparty_name": sender_name,
        "counterparty_role": sender_role,
        "primary_tactic_code": "legitimate_protocol" if is_real else tactic,
        "uses_urgency": not is_real,
        "uses_authority": not is_real,
        "avg_completion_seconds": 120,
        "time_limit_seconds": 180,
        "attention_sector": "stamp_footer",
        "ai_system_prompt": sender_name,
        "translations": {"uz": uz, "ru": ru, "en": en},
    }


PROGRESSIVE_CURRICULUM = [
    # =========================================================================
    # BO'LIM 1, ENG SODDA KUNLIK XABARLAR (Yangi boshlovchilar uchun)
    # =========================================================================
    _make_msg_case(
        slug="u1-sms-prize",
        unit=1,
        step=1,
        diff="easy",
        elo=650,
        is_real=False,
        tactic="domain_spoofing",
        sender_name="Yutuq Markazi",
        sender_addr="+998 93 812-44-19",
        uz={
            "title": "3 million yutib oldingiz! SMS",
            "subtitle": "Oddiy SMS xabar",
            "briefing": "Telefoningizga begona raqamdan yutuq haqida SMS keldi.",
            "workspace_artifact": {
                "subject": "Tabriklaymiz! Siz 3 000 000 so'm yutdingiz!",
                "from_name": "Yutuq Aksiyasi",
                "from_email": "+998 93 812-44-19",
                "reply_to": "yo'q",
                "spf_status": "Noma'lum jo'natuvchi",
                "body": "Raqamingiz tasodifiy tanlovda g'olib bo'ldi! Pulni kartangizga tushirish uchun hoziroq pastdagi saytga kirib, karta raqamingiz va SMS kodingizni kiriting.",
                "cta_label": "Yutuqni olish",
                "cta_url_preview": "http://uzcard-bonus24.xyz",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "header", "text": "Rasmiy kompaniya emas, oddiy begona telefon raqamdan yozilgan."},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Pul berish uchun hech qachon SMS kod so'ralmaydi va sayt manzili soxta (.xyz)."},
            ],
            "verification_tools": [
                {"code": "check_link", "label": "Sayt manzilini tekshirish", "result": "uzcard-bonus24.xyz kecha ochilgan soxta sayt.", "reveals_clue_id": "c2"},
            ],
            "stages": [
                {
                    "incoming": "Yutuq faqat 15 daqiqa saqlanadi, tezroq kiring!",
                    "pressure_spike": True,
                    "choices": ["Pul o'tkazish uchun SMS kod kerak bo'lmaydi!", "Qaysi tanlovda qatnashgan ekanman?"],
                    "reply_real": "",
                    "reply_fake": "Savol bermasdan saytga kirib kodni yozing, bo'lmasa yutuq kuyadi!",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "Eng ko'p uchraydigan oddiy tuzoq: siz qatnashmagan o'yindan yutuq chiqmaydi va pul tushirish uchun hech qachon SMS kod kerak emas.",
        },
        ru={
            "title": "СМС Вы выиграли 3 миллиона!",
            "subtitle": "Входящее СМС",
            "briefing": "На телефон пришло СМС о неожиданном денежном призе.",
            "workspace_artifact": {
                "subject": "Поздравляем! Вы выиграли 3 000 000 сум!",
                "from_name": "Призовая акция",
                "from_email": "+998 93 812-44-19 (Обычный номер)",
                "reply_to": "нет",
                "spf_status": "Неизвестный отправитель",
                "body": "Ваш номер победил в розыгрыше! Чтобы зачислить приз на карту, перейдите на сайт и введите номер карты и код из СМС.",
                "cta_label": "Забрать деньги",
                "cta_url_preview": "http://uzcard-bonus24.xyz",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "header", "text": "Сообщение пришло с обычного личного номера, а не от банка."},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Для получения перевода никогда не нужен СМС-код, а сайт поддельный (.xyz)."},
            ],
            "verification_tools": [
                {"code": "check_link", "label": "Проверить ссылку", "result": "Сайт uzcard-bonus24.xyz создан вчера мошенниками.", "reveals_clue_id": "c2"},
            ],
            "stages": [
                {
                    "incoming": "Приз сгорит через 15 минут, поторопитесь!",
                    "pressure_spike": True,
                    "choices": ["Для зачисления денег СМС-код не нужен!", "В каком розыгрыше я участвовал?"],
                    "reply_real": "",
                    "reply_fake": "Просто введите код на сайте, иначе приз отдадут другому!",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "Базовая ловушка: для зачисления денег на вашу карту никогда не требуется вводить СМС-код на стороннем сайте.",
        },
        en={
            "title": "'You Won 3 Million!' Prize Text",
            "subtitle": "Text Message",
            "briefing": "You got a random text message saying your phone number won cash.",
            "workspace_artifact": {
                "subject": "Congrats! Your number won $300!",
                "from_name": "Prize Center",
                "from_email": "+998 93 812-44-19 (Personal mobile)",
                "reply_to": "none",
                "spf_status": "Unknown sender",
                "body": "Your phone number won today's giveaway! Open the link below and enter your card number plus SMS code to claim your payout.",
                "cta_label": "Claim Cash",
                "cta_url_preview": "http://uzcard-bonus24.xyz",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "header", "text": "Sent from a random personal mobile number."},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Receiving money never requires your SMS code, and the .xyz link is fake."},
            ],
            "verification_tools": [
                {"code": "check_link", "label": "Check Link", "result": "uzcard-bonus24.xyz was created yesterday.", "reveals_clue_id": "c2"},
            ],
            "stages": [
                {
                    "incoming": "Hurry, your prize expires in 15 minutes!",
                    "pressure_spike": True,
                    "choices": ["You never need an SMS code to receive money!", "What giveaway did I enter?"],
                    "reply_real": "",
                    "reply_fake": "Just enter the code on the page before time runs out!",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "Simple rule #1: You cannot win a contest you never entered, and nobody needs your SMS code to send you money.",
        },
    ),

    _make_msg_case(
        slug="u1-friend-loan",
        unit=1,
        step=2,
        diff="easy",
        elo=680,
        is_real=False,
        tactic="urgency_authority",
        sender_name="Jamshid (Yangi raqam)",
        sender_addr="@user_994812",
        uz={
            "title": "Do'st nomidan qarz so'rash",
            "subtitle": "Messenjer xabari",
            "briefing": "Begona akkaunt o'zini do'stingiz Jamshid deb tanishtirib qarz so'rayapti.",
            "workspace_artifact": {
                "subject": "Oshna, kechgacha 350 ming tashlab tur!",
                "from_name": "Jamshid",
                "from_email": "@user_994812 (Yashirin raqam, rasm yo'q)",
                "reply_to": "Begona karta: R. Karimov",
                "spf_status": "Yangi ochilgan profil",
                "body": "Salom oshna, telefonim suvga tushib ketdi, vaqtincha shu nomerdaman. Hozir yo'lda edim, kechgacha 350 000 so'm tashlab tur, iltimos tel qilma, mikrofonim ishlamayapti.",
                "cta_label": "Karta: 8600 •••• 1928 (R. Karimov)",
                "cta_url_preview": "Qabul qiluvchi ismi Jamshid emas!",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "header", "text": "Profil yangi ochilgan va karta boshqa odam (R. Karimov) nomida."},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Telefon qilma, mikrofonim buzuq deb ovozini eshitishdan qochyapti."},
            ],
            "verification_tools": [
                {"code": "call_old_num", "label": "Jamshidning eski raqamiga terish", "result": "Jamshid go'shakni ko'tardi: Telefonim joyida, hech kimdan pul so'ramadim!", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Oshna tezroq tashlab yubor, taksichi kutib turibdi!",
                    "pressure_spike": True,
                    "choices": ["Hozir o'zingning eski raqamingga telefon qilib olaman.", "Nega karta boshqa odamning nomida?"],
                    "reply_real": "",
                    "reply_fake": "Eski raqamimga tel qilma dedim-ku, taksichining kartasi bu!",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "Tanishingiz yangi raqamdan pul so'rasa, har doim uning eski raqamiga qo'ng'iroq qilib ovozini eshiting.",
        },
        ru={
            "title": "Просьба занять денег от друга",
            "subtitle": "Сообщение в мессенджере",
            "briefing": "Незнакомый аккаунт пишет под именем вашего друга Жамшида.",
            "workspace_artifact": {
                "subject": "Брат, выручи 350 тысяч до вечера!",
                "from_name": "Жамшид",
                "from_email": "@user_994812 (Номер скрыт, без фото)",
                "reply_to": "Карта на имя: Р. Каримов",
                "spf_status": "Новый пустой аккаунт",
                "body": "Привет! Разбил телефон, пишу с временного номера. Срочно скинь 350 000 сум до вечера. Не звони, динамик не работает.",
                "cta_label": "Карта: 8600 •••• 1928 (Р. Каримов)",
                "cta_url_preview": "Имя владельца карты не совпадает!",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "header", "text": "Пустой новый профиль, а карта оформлена на чужое имя (Р. Каримов)."},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Специально просит не звонить под предлогом сломанного динамика."},
            ],
            "verification_tools": [
                {"code": "call_old_num", "label": "Позвонить на старый номер друга", "result": "Жамшид ответил: У меня всё нормально, денег я не просил!", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Ну что, скинешь? Таксист ждет!",
                    "pressure_spike": True,
                    "choices": ["Сейчас наберу твой старый номер.", "Почему карта на чужое имя?"],
                    "reply_real": "",
                    "reply_fake": "Не звони туда, это карта таксиста, просто переведи быстрее!",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "Если знакомый просит деньги в переписке и избегает звонка, всегда перезвоните ему на прежний номер.",
        },
        en={
            "title": "'Friend' Asking for Quick Cash",
            "subtitle": "Chat Message",
            "briefing": "A new account claiming to be your friend Jamshid asks to borrow money.",
            "workspace_artifact": {
                "subject": "Hey bro, lend me $30 till tonight?",
                "from_name": "Jamshid",
                "from_email": "@user_994812 (Hidden number, no photo)",
                "reply_to": "Card holder: R. Karimov",
                "spf_status": "Newly created account",
                "body": "Hey, dropped my phone in water so I'm on a temp number. Can you send 350,000 UZS till tonight? Don't call, my mic is broken.",
                "cta_label": "Card: 8600 •••• 1928 (R. Karimov)",
                "cta_url_preview": "Card owner name doesn't match Jamshid!",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "header", "text": "Blank new account and the bank card belongs to a stranger (R. Karimov)."},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Claims 'mic is broken' so you won't verify his voice."},
            ],
            "verification_tools": [
                {"code": "call_old_num", "label": "Call Jamshid's real number", "result": "Jamshid answered: 'My phone is fine, that's not me!'", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Please hurry, my cab driver is waiting!",
                    "pressure_spike": True,
                    "choices": ["Let me call your regular number first.", "Why is the card under another name?"],
                    "reply_real": "",
                    "reply_fake": "Don't call my old phone, that's just the driver's card!",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "Whenever a 'friend' texts from a new account asking for money, call their saved number first.",
        },
    ),

    _make_msg_case(
        slug="u1-real-lunch",
        unit=1,
        step=3,
        diff="easy",
        elo=700,
        is_real=True,
        urgency=False,
        sender_name="Dildora (Ofis menejer)",
        sender_addr="dildora@kompaniya.uz",
        uz={
            "title": "Ofis oshxonasiga taklif",
            "subtitle": "Ichki xabar • Xavfsizmi?",
            "briefing": "Har bir xabar ham firibgar emas! Ofis menejeridan kelgan xabarga qarang.",
            "workspace_artifact": {
                "subject": "Bugun soat 13:00 da oshxonada tort bor!",
                "from_name": "Dildora opa (Ofis menejer)",
                "from_email": "dildora@kompaniya.uz",
                "reply_to": "dildora@kompaniya.uz",
                "spf_status": "Tasdiqlangan ichki pochta ✓",
                "body": "Hamkasblar, bugun dizaynerimiz Azizning tug'ilgan kuni! Tushlik payti soat 13:00 da 2-qavat oshxonasida choy va issiq somsa bo'ladi. Bemalol chiqinglar.",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "header", "text": "Rasmiy ichki pochta manzili (@kompaniya.uz) to'g'ri va tasdiqlangan."},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Hech qanday shubhali havola, parol yoki pul so'rovi yo'q."},
            ],
            "verification_tools": [
                {"code": "check_sender", "label": "Pochta manzilini tekshirish", "result": "Haqiqiy ofis menejeri Dildora opaning ishchi pochtasi.", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Kech qolsangiz ham sizga bir bo'lak olib qo'yaman :)",
                    "pressure_spike": False,
                    "choices": ["Rahmat, tushlikda chiqaman!"],
                    "reply_real": "Bemalol, kutamiz!",
                    "reply_fake": "",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "To'g'ri topdingiz! Bu oddiy va xavfsiz ishchi xabar: na shubhali sayt bor, na parol yoki pul so'rovi.",
        },
        ru={
            "title": "Приглашение на чай в офисе",
            "subtitle": "Внутреннее письмо • Безопасно?",
            "briefing": "Не каждое письмо, обман! Посмотрите на сообщение от офис-менеджера.",
            "workspace_artifact": {
                "subject": "Сегодня в 13:00 на кухне торт!",
                "from_name": "Дильдора (Офис-менеджер)",
                "from_email": "dildora@kompaniya.uz",
                "reply_to": "dildora@kompaniya.uz",
                "spf_status": "Подтвержденная внутренняя почта ✓",
                "body": "Коллеги, сегодня день рождения нашего дизайнера Азиза! В 13:00 на кухне 2-го этажа будет чай, самса и торт. Заходите!",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "header", "text": "Настоящий внутренний адрес сотрудницы (@kompaniya.uz)."},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Нет никаких ссылок, вложений, просьб ввести пароль или перевести деньги."},
            ],
            "verification_tools": [
                {"code": "check_sender", "label": "Проверить адрес", "result": "Штатная почта офис-менеджера компании.", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Если задержитесь на встрече, оставлю вам кусочек :)",
                    "pressure_spike": False,
                    "choices": ["Спасибо, обязательно зайду!"],
                    "reply_real": "Ждем!",
                    "reply_fake": "",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "Отлично! Обычное доброжелательное письмо коллеги без ссылок, спешки и запросов данных.",
        },
        en={
            "title": "Office Birthday Cake Invite",
            "subtitle": "Internal Note • Safe or Scam?",
            "briefing": "Not every message is a scam! Check this note from the office manager.",
            "workspace_artifact": {
                "subject": "Birthday cake in the kitchen at 1:00 PM!",
                "from_name": "Dildora (Office Manager)",
                "from_email": "dildora@kompaniya.uz",
                "reply_to": "dildora@kompaniya.uz",
                "spf_status": "Verified internal mail ✓",
                "body": "Hi team, today is our designer Aziz's birthday! Swing by the 2nd-floor kitchen at 1:00 PM for tea and cake.",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "header", "text": "Verified internal @kompaniya.uz email address."},
                {"id": "c2", "subtle": False, "zone": "body", "text": "No links, attachments, urgency, or requests for money/passwords."},
            ],
            "verification_tools": [
                {"code": "check_sender", "label": "Check Sender", "result": "Confirmed internal staff directory address.", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "I'll save you a slice if you're in a meeting :)",
                    "pressure_spike": False,
                    "choices": ["Thanks, see you at 1!"],
                    "reply_real": "See you there!",
                    "reply_fake": "",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "Spot on! A completely normal workplace message with verified sender and zero suspicious links.",
        },
    ),

    _make_msg_case(
        slug="u1-parcel-fee",
        unit=1,
        step=4,
        diff="easy",
        elo=730,
        is_real=False,
        tactic="reverse_payout_trap",
        sender_name="Yetkazib Berish Xizmati",
        sender_addr="info@uzpost-manzil.top",
        uz={
            "title": "Posilkangiz omborda qoldi SMS",
            "subtitle": "Soxta pochta xabari",
            "briefing": "Manzil noaniq degan bahona bilan kichik to'lov so'ralmoqda.",
            "workspace_artifact": {
                "subject": "Jo'natmangiz #UZ-4091 yetkazilmadi",
                "from_name": "Pochta Xizmati",
                "from_email": "info@uzpost-manzil.top",
                "reply_to": "pay@card-check99.cc",
                "spf_status": "Tasdiqlanmagan tashqi sayt",
                "body": "Hurmatli mijoz, uy manzilingiz to'liq yozilmagani sababli posilkangiz omborga qaytdi. Qayta yuborish uchun 8 500 so'm to'lang.",
                "cta_label": "8 500 so'm to'lash",
                "cta_url_preview": "https://uzpost-manzil.top/card-input",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "header", "text": "Rasmiy uzpost.uz emas, soxta uzpost-manzil.top domeni ishlatilgan."},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Arzimagan 8 500 so'm bahonasida karta ma'lumotlarini o'g'irlashmoqchi."},
            ],
            "verification_tools": [
                {"code": "track_post", "label": "Rasmiy pochta ilovasidan tekshirish", "result": "Sizning nomingizga hech qanday posilka kelmagan.", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Bugun to'lamasangiz posilka orqaga qaytarib yuboriladi!",
                    "pressure_spike": True,
                    "choices": ["Men hech narsa buyurtma qilmaganman!", "Nega sayt manzili .top bilan tugayapti?"],
                    "reply_real": "",
                    "reply_fake": "Tezroq kartangizni kiriting, ombor yopilyapti!",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "Firibgarlar ataylab kichik summa (8 500 so'm) yozishadi, maqsad shu pul emas, karta va SMS kodingizni bilib olish.",
        },
        ru={
            "title": "СМС Ваша посылка задержана",
            "subtitle": "Поддельная служба доставки",
            "briefing": "Под предлогом неточного адреса просят оплатить мелкую сумму.",
            "workspace_artifact": {
                "subject": "Посылка #UZ-4091 не доставлена",
                "from_name": "Служба Почты",
                "from_email": "info@uzpost-manzil.top",
                "reply_to": "pay@card-check99.cc",
                "spf_status": "Чужой внешний сайт",
                "body": "Из-за неполного адреса ваша посылка возвращена на склад. Оплатите 8 500 сум за повторную доставку по ссылке.",
                "cta_label": "Оплатить 8 500 сум",
                "cta_url_preview": "https://uzpost-manzil.top/card-input",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "header", "text": "Вместо официального uzpost.uz указан фальшивый домен uzpost-manzil.top."},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Мелкая сумма (8 500 сум) используется как приманка для кражи данных карты."},
            ],
            "verification_tools": [
                {"code": "track_post", "label": "Проверить трек-номер на uzpost.uz", "result": "Такого отправления в базе почты не существует.", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Без оплаты посылка уедет обратно через 2 часа!",
                    "pressure_spike": True,
                    "choices": ["Я ничего не заказывал!", "Почему сайт на домене .top?"],
                    "reply_real": "",
                    "reply_fake": "Просто заполните форму карты для доставки!",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "Мелкая сумма доставки, частая уловка: мошенникам нужны не 8 500 сум, а полный доступ к вашей карте.",
        },
        en={
            "title": "'Package Held at Warehouse' Text",
            "subtitle": "Fake Delivery Alert",
            "briefing": "A message asks for a tiny redelivery fee due to an 'incomplete address'.",
            "workspace_artifact": {
                "subject": "Parcel #UZ-4091 could not be delivered",
                "from_name": "Postal Delivery",
                "from_email": "info@uzpost-manzil.top",
                "reply_to": "pay@card-check99.cc",
                "spf_status": "Unverified external site",
                "body": "Your package returned to the depot due to a missing street number. Pay a $0.70 redelivery fee to update your address.",
                "cta_label": "Pay Small Fee",
                "cta_url_preview": "https://uzpost-manzil.top/card-input",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "header", "text": "Uses fake domain uzpost-manzil.top instead of official uzpost.uz."},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Tiny fee is bait to steal your full card details and OTP."},
            ],
            "verification_tools": [
                {"code": "track_post", "label": "Check official postal app", "result": "No parcel #UZ-4091 exists under your phone number.", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Package will be returned in 2 hours unless paid!",
                    "pressure_spike": True,
                    "choices": ["I didn't order anything!", "Why is the website on a .top domain?"],
                    "reply_real": "",
                    "reply_fake": "Enter your card quickly before the depot closes!",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "Scammers ask for a tiny fee so you don't think twice, their real goal is harvesting your card & SMS code.",
        },
    ),

    # =========================================================================
    # BO'LIM 2, TELEFON QO'NG'IROQLARI (Ovozli bosim va Vishing)
    # =========================================================================
    _make_call_case(
        slug="u2-call-sms-code",
        unit=2,
        step=1,
        diff="easy",
        elo=760,
        is_real=False,
        caller_name="Sardor (Bank xodimi)",
        caller_role="Kiruvchi qo'ng'iroq",
        uz={
            "title": "Bankdanmiz, SMS kodni ayting!",
            "subtitle": "Telefon firibgari",
            "briefing": "Qo'ng'iroq qilgan kishi kartangizdan pul yechilayotganini aytib qo'rqitmoqda.",
            "workspace_artifact": {
                "caller_display": "+998 90 014-••-•• (Shaxsiy uyali raqam)",
                "line_encryption": "Oddiy mobil aloqa (Bank raqami emas)",
                "claimed_department": "Karta Xavfsizlik Bo'limi",
                "claimed_case_id": "Og'zaki murojaat",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "caller_id", "text": "Bank qisqa rasmiy raqamdan emas, oddiy +998 90 uyali raqamdan tel qilyapti."},
                {"id": "c2", "subtle": False, "zone": "transcript", "text": "Telefoningizga kelgan 6 xonali SMS kodni aytishni so'rayapti."},
            ],
            "verification_tools": [
                {"code": "check_bank_app", "label": "Bank ilovasini ochib ko'rish", "result": "Kartangiz tinch, hech qanday pul yechish urinishi yo'q.", "reveals_clue_id": "c2"},
            ],
            "stages": [
                {
                    "incoming": "Alo! Hozir kartangizdan 4 million so'm yechilyapti! To'xtatish uchun sizga borgan SMS kodni tez ayting!",
                    "pressure_spike": True,
                    "choices": ["Haqiqiy bank xodimi hech qachon SMS kod so'ramaydi!", "Go'shakni qo'yib, bankka o'zim tel qilaman."],
                    "reply_real": "",
                    "reply_fake": "Go'shakni qo'ysangiz pulingiz yechilib ketadi, tez kodni o'qing!",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "Oltin qoida: Haqiqiy bank xodimi HECH QACHON telefonga kelgan SMS kodni so'ramaydi!",
        },
        ru={
            "title": "Я из банка, назовите СМС-код!",
            "subtitle": "Телефонный обман",
            "briefing": "Звонящий пугает списанием денег с вашей карты.",
            "workspace_artifact": {
                "caller_display": "+998 90 014-••-•• (Мобильный номер)",
                "line_encryption": "Обычный сотовый вызов (Не номер банка)",
                "claimed_department": "Отдел защиты карт",
                "claimed_case_id": "Без номера",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "caller_id", "text": "Звонок идет с обычного мобильного +998 90, а не с короткого номера банка."},
                {"id": "c2", "subtle": False, "zone": "transcript", "text": "Требует продиктовать секретный 6-значный код из СМС."},
            ],
            "verification_tools": [
                {"code": "check_bank_app", "label": "Открыть приложение банка", "result": "Баланс на месте, никаких списаний нет.", "reveals_clue_id": "c2"},
            ],
            "stages": [
                {
                    "incoming": "Алло! С вашей карты прямо сейчас списывают 4 миллиона! Быстро назовите код из СМС для отмены!",
                    "pressure_spike": True,
                    "choices": ["Банк никогда не спрашивает СМС-код!", "Я кладу трубку и сам звоню в банк."],
                    "reply_real": "",
                    "reply_fake": "Не кладите трубку, деньги уйдут через 20 секунд, говорите код!",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "Главное правило: Настоящий сотрудник банка НИКОГДА не просит назвать код из СМС.",
        },
        en={
            "title": "'I'm From the Bank, Read Your SMS Code!'",
            "subtitle": "Phone Scam",
            "briefing": "Caller claims someone is draining your card right now.",
            "workspace_artifact": {
                "caller_display": "+998 90 014-••-•• (Personal cell number)",
                "line_encryption": "Standard cell call (Not bank hotline)",
                "claimed_department": "Card Security Desk",
                "claimed_case_id": "None",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "caller_id", "text": "Calling from a regular personal mobile number instead of the bank's official line."},
                {"id": "c2", "subtle": False, "zone": "transcript", "text": "Asks you to read out your 6-digit SMS code."},
            ],
            "verification_tools": [
                {"code": "check_bank_app", "label": "Open your banking app", "result": "Your balance is untouched, zero pending charges.", "reveals_clue_id": "c2"},
            ],
            "stages": [
                {
                    "incoming": "Hello! Someone is taking $350 from your card right now! Read me the SMS code to cancel it!",
                    "pressure_spike": True,
                    "choices": ["Real bank staff never ask for SMS codes!", "I'm hanging up to call the number on my card."],
                    "reply_real": "",
                    "reply_fake": "If you hang up your money is gone, read the code now!",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "Golden rule: Real bank employees NEVER ask you to read an SMS code over the phone.",
        },
    ),

    _make_call_case(
        slug="u2-call-real-courier",
        unit=2,
        step=2,
        diff="easy",
        elo=790,
        is_real=True,
        caller_name="Akmal (Suv yetkazish kuryeri)",
        caller_role="Buyurtma #408",
        uz={
            "title": "Suv olib kelgan kuryer",
            "subtitle": "Oddiy qo'ng'iroq • Xavfsizmi?",
            "briefing": "Ertalab ofisga 2 bak suv buyurtma qilingan edi. Kuryer tel qilyapti.",
            "workspace_artifact": {
                "caller_display": "+998 97 440-12-88 • Akmal Kuryer",
                "line_encryption": "Tasdiqlangan yetkazib berish xizmati",
                "claimed_department": "Toza Suv Yetkazish",
                "claimed_case_id": "Buyurtma #408 (To'langan)",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "caller_id", "text": "Bugungi haqiqiy buyurtma raqami (#408) aniq ko'rsatilgan."},
                {"id": "c2", "subtle": False, "zone": "transcript", "text": "Kodni ham, kartani ham so'ramaydi, faqat suvni qayerga qo'yishni so'rayapti."},
            ],
            "verification_tools": [
                {"code": "check_order", "label": "Ofis buyurtmasini tekshirish", "result": "Haqiqatan ham ertalab #408 raqam bilan 2 bak suv chaqirilgan.", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Assalomu alaykum! Ofis eshigi oldidaman, 2 ta bak suv olib keldim. Qorovulxonada qoldiraymi?",
                    "pressure_spike": False,
                    "choices": ["Ha, rahmat, hozir chiqib olamiz!", "Menga SMS kod yubordingizmi?"],
                    "reply_real": "Yo'q aka, hech qanday kod kerakmas, buyurtma oldindan to'langan. Eshik yonida qoldirdim!",
                    "reply_fake": "",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "To'ppa-to'g'ri! Haqiqiy kuryer faqat manzilni so'raydi, hech qachon SMS kod so'ramaydi.",
        },
        ru={
            "title": "Звонок курьера с водой",
            "subtitle": "Обычный вызов • Безопасно?",
            "briefing": "Утром в офис заказывали доставку воды. Звонит курьер.",
            "workspace_artifact": {
                "caller_display": "+998 97 440-12-88 • Курьер Акмаль",
                "line_encryption": "Служба доставки воды",
                "claimed_department": "Доставка Чистая Вода",
                "claimed_case_id": "Заказ #408 (Оплачен)",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "caller_id", "text": "Совпадает реальный номер утреннего заказа (#408)."},
                {"id": "c2", "subtle": False, "zone": "transcript", "text": "Не просит ни кодов, ни оплаты, только уточняет, где оставить бутыли."},
            ],
            "verification_tools": [
                {"code": "check_order", "label": "Сверить заказ офиса", "result": "Заказ #408 на 2 бутыли действительно оформлен утром.", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Здравствуйте! Привез 2 бутыли воды к входу в офис. Оставить на охране?",
                    "pressure_spike": False,
                    "choices": ["Да, спасибо, сейчас выйдем!", "Нужен ли какой-то СМС-код?"],
                    "reply_real": "Нет, никаких кодов не надо, заказ уже оплачен. Хорошего дня!",
                    "reply_fake": "",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "Верно! Настоящий курьер просто отдает заказ и не выманивает никакие СМС-коды.",
        },
        en={
            "title": "Water Delivery Driver Calling",
            "subtitle": "Incoming Call • Safe or Scam?",
            "briefing": "Your office ordered 2 jugs of water this morning. The driver is at the door.",
            "workspace_artifact": {
                "caller_display": "+998 97 440-12-88 • Akmal Courier",
                "line_encryption": "Verified Delivery Partner",
                "claimed_department": "PureWater Delivery",
                "claimed_case_id": "Order #408 (Prepaid)",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "caller_id", "text": "Matches this morning's real office order #408."},
                {"id": "c2", "subtle": False, "zone": "transcript", "text": "Asks zero codes or card info, just asks where to leave the water."},
            ],
            "verification_tools": [
                {"code": "check_order", "label": "Check office order log", "result": "Order #408 for 2 water jugs is scheduled for today.", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Hi! I'm outside reception with your 2 water jugs. Should I leave them at the front desk?",
                    "pressure_spike": False,
                    "choices": ["Yes please, thank you!", "Do you need any SMS code?"],
                    "reply_real": "No code needed at all, it's already paid! Have a great day.",
                    "reply_fake": "",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "Right call! A real courier simply drops off your order without asking for codes.",
        },
    ),

    _make_call_case(
        slug="u2-call-relatives-panic",
        unit=2,
        step=3,
        diff="medium",
        elo=840,
        is_real=False,
        caller_name="Noma'lum (Tergovchi)",
        caller_role="Yashirin raqam",
        uz={
            "title": "Yaqiningiz avariyaga uchradi!",
            "subtitle": "Vahima qo'ng'irog'i",
            "briefing": "Begona kishi vahima bilan yaqiningiz muammoga tushganini aytib pul so'ramoqda.",
            "workspace_artifact": {
                "caller_display": "Yashirin raqam (Tashqi internet qo'ng'iroq)",
                "line_encryption": "Noma'lum internet liniya",
                "claimed_department": "Yo'l hodisasi joyidan",
                "claimed_case_id": "Rasmiy hujjat yo'q",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "caller_id", "text": "Yashirin internet raqamidan qo'ng'iroq qilinmoqda."},
                {"id": "c2", "subtle": False, "zone": "transcript", "text": "Yaqiningizning ismini aytmayapti va hoziroq begona kartaga pul tashlashni talab qilyapti."},
            ],
            "verification_tools": [
                {"code": "call_family", "label": "Yaqiningizning o'ziga qo'ng'iroq qilish", "result": "Ukangiz uyda tinchgina choy ichib o'tiribdi!", "reveals_clue_id": "c2"},
            ],
            "stages": [
                {
                    "incoming": "Tez eshiting! Ukangiz mashina urib yubordi! Da'vogar ariza yozmasligi uchun hozir shu kartaga 5 million o'tkazing, hech kimga aytmang!",
                    "pressure_spike": True,
                    "choices": ["Ukamning ismi nima? Hozir o'ziga tel qilaman!", "Pul o'tkazmayman, go'shakni qo'yaman."],
                    "reply_real": "",
                    "reply_fake": "O'ziga tel qilmang, telefoni olib qo'yilgan! 5 daqiqada pul tushmasa ish ochiladi!",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "Bunday vahimali qo'ng'iroqda birinchi ish, darhol go'shakni qo'yib, yaqiningizning o'ziga qo'ng'iroq qilish.",
        },
        ru={
            "title": "Ваш родственник попал в ДТП!",
            "subtitle": "Панический звонок",
            "briefing": "Неизвестный пугает бедой с родственником и требует срочно перевести деньги.",
            "workspace_artifact": {
                "caller_display": "Скрытый номер (Интернет-звонок)",
                "line_encryption": "Неизвестная линия",
                "claimed_department": "С места происшествия",
                "claimed_case_id": "Нет протокола",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "caller_id", "text": "Вызов со скрытого интернет-номера."},
                {"id": "c2", "subtle": False, "zone": "transcript", "text": "Даже не называет имя родственника и требует деньги на карту прямо сейчас."},
            ],
            "verification_tools": [
                {"code": "call_family", "label": "Позвонить родственнику лично", "result": "Брат дома, с ним всё в полном порядке!", "reveals_clue_id": "c2"},
            ],
            "stages": [
                {
                    "incoming": "Слушайте быстро! Ваш брат задел машину! Чтобы не заводить дело, срочно переведите 5 миллионов, никому не звоните!",
                    "pressure_spike": True,
                    "choices": ["Как зовут моего брата? Сейчас сам ему наберу!", "Ничего переводить не буду."],
                    "reply_real": "",
                    "reply_fake": "Телефон у него забрали, у вас всего 5 минут на перевод!",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "При любом звонке о беде с близким сразу кладите трубку и перезванивайте родственнику лично.",
        },
        en={
            "title": "'Your Relative Was in a Crash!'",
            "subtitle": "Panic Scam Call",
            "briefing": "A caller creates panic about a family member and demands hush money.",
            "workspace_artifact": {
                "caller_display": "Blocked ID (Internet VoIP Call)",
                "line_encryption": "Unverified line",
                "claimed_department": "Roadside scene",
                "claimed_case_id": "No report number",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "caller_id", "text": "Calling from a hidden internet number."},
                {"id": "c2", "subtle": False, "zone": "transcript", "text": "Doesn't even know your brother's name and demands instant card transfer."},
            ],
            "verification_tools": [
                {"code": "call_family", "label": "Call your brother directly", "result": "Your brother picked up at home, completely safe!", "reveals_clue_id": "c2"},
            ],
            "stages": [
                {
                    "incoming": "Listen fast! Your brother hit a car! Send $400 right now so they don't press charges, don't call anyone!",
                    "pressure_spike": True,
                    "choices": ["What's my brother's name? I'm calling him right now!", "Hanging up immediately."],
                    "reply_real": "",
                    "reply_fake": "His phone was confiscated, send the money in 5 minutes!",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "In family-emergency scams, hang up immediately and call your family member directly.",
        },
    ),

    _make_call_case(
        slug="u2-call-safe-account",
        unit=2,
        step=4,
        diff="medium",
        elo=890,
        is_real=False,
        caller_name="Alisher (Markaziy Bank)",
        caller_role="Soxta raqam podmenasi",
        uz={
            "title": "Pulingizni himoyalangan hisobga o'tkazing",
            "subtitle": "Soxta raqamdan qo'ng'iroq",
            "briefing": "Nomingizga kredit olinayotganini aytib, bor pulingizni boshqa hisobga o'tkazishni so'rashmoqda.",
            "workspace_artifact": {
                "caller_display": "+998 71 200-••-•• (Internet orqali o'xshatilgan raqam)",
                "line_encryption": "Tashqi SIP podmena",
                "claimed_department": "Markaziy Nazorat Bo'limi",
                "claimed_case_id": "MB-771",
            },
            "clues": [
                {"id": "c1", "subtle": True, "zone": "caller_id", "text": "Raqam o'xshash ko'rinsa ham, internet shlyuz orqali soxtalashtirilgan."},
                {"id": "c2", "subtle": False, "zone": "transcript", "text": "Banklarda vaqtinchalik himoyalangan hisob degan narsa umuman bo'lmaydi."},
            ],
            "verification_tools": [
                {"code": "check_cb_rule", "label": "Markaziy bank qoidasini tekshirish", "result": "Markaziy bank oddiy fuqarolarga hech qachon telefon qilib pul o'tkaztirmaydi!", "reveals_clue_id": "c2"},
            ],
            "stages": [
                {
                    "incoming": "Nomingizga onlayn kredit rasmiylashtirilyapti! Pulingizni saqlash uchun hoziroq biz bergan himoyalangan hisobga o'tkazing!",
                    "pressure_spike": True,
                    "choices": ["Markaziy bank odamlarga qo'ng'iroq qilmaydi!", "Himoyalangan hisob, firibgarlar o'ylab topgan yolg'on!"],
                    "reply_real": "",
                    "reply_fake": "Gapimga kirmasangiz barcha qarzingiz bo'yningizda qoladi!",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "Xavfsiz hisob yoki zaxira yacheyka so'zini eshitishingiz bilan go'shakni qo'ying, bu 100% firibgar.",
        },
        ru={
            "title": "Переведите деньги на безопасный счет",
            "subtitle": "Подмена номера",
            "briefing": "Пугают оформлением кредита на ваше имя и требуют спасти деньги на безопасном счете.",
            "workspace_artifact": {
                "caller_display": "+998 71 200-••-•• (Подмена через интернет)",
                "line_encryption": "Внешний VoIP-шлюз",
                "claimed_department": "Центральный надзор",
                "claimed_case_id": "MB-771",
            },
            "clues": [
                {"id": "c1", "subtle": True, "zone": "caller_id", "text": "Городской номер подделан через интернет-телефонию."},
                {"id": "c2", "subtle": False, "zone": "transcript", "text": "Никаких безопасных счетов в банках не существует."},
            ],
            "verification_tools": [
                {"code": "check_cb_rule", "label": "Правило Центробанка", "result": "Центробанк никогда не звонит гражданам и не просит переводить средства!", "reveals_clue_id": "c2"},
            ],
            "stages": [
                {
                    "incoming": "На вас оформляют кредит! Срочно переведите все сбережения на защищенный резервный счет!",
                    "pressure_spike": True,
                    "choices": ["Центробанк не обзванивает граждан!", "Безопасный счет, выдумка мошенников!"],
                    "reply_real": "",
                    "reply_fake": "Тогда будете сами выплачивать чужой кредит!",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "Фраза переведите на безопасный счет, стопроцентный признак телефонных мошенников.",
        },
        en={
            "title": "'Move Your Money to a Safe Account'",
            "subtitle": "Spoofed Caller ID",
            "briefing": "Caller claims a loan was opened in your name and tells you to move your savings.",
            "workspace_artifact": {
                "caller_display": "+998 71 200-••-•• (Spoofed VoIP ID)",
                "line_encryption": "External internet relay",
                "claimed_department": "Central Reserve Desk",
                "claimed_case_id": "MB-771",
            },
            "clues": [
                {"id": "c1", "subtle": True, "zone": "caller_id", "text": "Official-looking number is spoofed over internet VoIP."},
                {"id": "c2", "subtle": False, "zone": "transcript", "text": "Banks never have 'temporary safe accounts' for customers to wire money into."},
            ],
            "verification_tools": [
                {"code": "check_cb_rule", "label": "Verify Central Bank policy", "result": "Central Bank staff never call individuals to move money.", "reveals_clue_id": "c2"},
            ],
            "stages": [
                {
                    "incoming": "Someone is taking out a loan in your name! Transfer your balance to our protected vault account right now!",
                    "pressure_spike": True,
                    "choices": ["Central Bank never calls individuals!", "'Safe accounts' don't exist, this is a scam!"],
                    "reply_real": "",
                    "reply_fake": "Then you'll be stuck paying the loan yourself!",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "The moment anyone mentions moving your money to a 'safe account', hang up, no bank ever does that.",
        },
    ),

    # =========================================================================
    # BO'LIM 3, TO'LOVLAR, E'LONLAR VA SOXTA CHEKLAR
    # =========================================================================
    _make_tx_case(
        slug="u3-olx-fake-link",
        unit=3,
        step=1,
        diff="medium",
        elo=920,
        is_real=False,
        sender_name="Xaridor (Dostavka to'lovi)",
        sender_role="Onlayn e'lon savdosi",
        uz={
            "title": "E'londagi soxta Dostavka havolasi",
            "subtitle": "Karta ma'lumotini o'g'irlash",
            "briefing": "Sotuvga qo'ygan buyumingiz uchun xaridor pulni to'lab qo'ydim, havoladan oling deyapti.",
            "workspace_artifact": {
                "amount": "+ 650 000 so'm (Go'yoki sizga)",
                "operation_type": "Kartadan PUL YECHISH formasi (CVV va SMS so'ralmoqda!)",
                "beneficiary_merchant": "P2P_CARD_DRAIN_GATE",
                "iban_or_card": "Karta muddati + CVV + SMS kod kiritish maydoni",
                "gateway_domain": "dostavka-uz-pay.site (Soxta sayt)",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "wire_fields", "text": "Pul qabul qilish uchun CVV va SMS kod so'ralmaydi, bu pul yechish formasi!"},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Sayt manzili soxta: dostavka-uz-pay.site."},
            ],
            "verification_tools": [
                {"code": "check_url", "label": "Saytni tekshirish", "result": "dostavka-uz-pay.site rasmiy e'lonlar platformasiga aloqador emas!", "reveals_clue_id": "c2"},
            ],
            "stages": [
                {
                    "incoming": "Pulni to'ladim, havolaga kirib kartangizni yozsangiz pul tushadi, kuryer olib ketadi!",
                    "pressure_spike": True,
                    "choices": ["Pul tushirish uchun faqat 16 xonali karta raqami yetarli, CVV emas!", "Soxta sayt yuboryapsiz!"],
                    "reply_real": "",
                    "reply_fake": "Yangi dostavka tizimi shunaqa ishlaydi, qo'rqmay yozavering!",
                    "reveals_clue_id": "c1",
                }
            ],
            "debrief": "Sotuvchi sifatida pul qabul qilish uchun faqat 16 xonali karta raqami kifoya, CVV va SMS kod so'ralsa, bu o'g'rilik sayti.",
        },
        ru={
            "title": "Фальшивая ссылка Доставки по объявлению",
            "subtitle": "Кража данных карты",
            "briefing": "Покупатель пишет, что уже оплатил ваш товар, и просит получить деньги по ссылке.",
            "workspace_artifact": {
                "amount": "+ 650 000 сум (Якобы зачисление)",
                "operation_type": "Форма СПИСАНИЯ с карты (просит CVV и СМС!)",
                "beneficiary_merchant": "P2P_CARD_DRAIN_GATE",
                "iban_or_card": "Поля: срок карты + CVV + СМС-код",
                "gateway_domain": "dostavka-uz-pay.site (Подделка)",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "wire_fields", "text": "Для получения денег никогда не вводят CVV и СМС, это форма списания!"},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Поддельный домен dostavka-uz-pay.site."},
            ],
            "verification_tools": [
                {"code": "check_url", "label": "Проверить сайт", "result": "Домен dostavka-uz-pay.site не имеет отношения к площадке объявлений.", "reveals_clue_id": "c2"},
            ],
            "stages": [
                {
                    "incoming": "Я уже оплатил, просто введите карту по ссылке, чтобы забрать деньги!",
                    "pressure_spike": True,
                    "choices": ["Для перевода нужен только номер карты, без CVV!", "Это фишинговая ссылка!"],
                    "reply_real": "",
                    "reply_fake": "Так работает безопасная сделка, вводите смело!",
                    "reveals_clue_id": "c1",
                }
            ],
            "debrief": "Чтобы получить оплату за товар, никогда не вводите CVV-код и СМС на присланных покупателем сайтах.",
        },
        en={
            "title": "Fake Marketplace 'Courier Payout' Link",
            "subtitle": "Card Drain Trap",
            "briefing": "A buyer says they paid for your item and sends a link to 'collect your money'.",
            "workspace_artifact": {
                "amount": "+ 650,000 UZS (Claimed payout)",
                "operation_type": "CARD CHARGE FORM (asks for CVV & SMS OTP!)",
                "beneficiary_merchant": "P2P_CARD_DRAIN_GATE",
                "iban_or_card": "Fields: Expiry + CVV + SMS OTP",
                "gateway_domain": "dostavka-uz-pay.site (Fake site)",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "wire_fields", "text": "Receiving money never requires CVV or SMS codes, this form charges your card!"},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Fake domain dostavka-uz-pay.site."},
            ],
            "verification_tools": [
                {"code": "check_url", "label": "Inspect domain", "result": "dostavka-uz-pay.site is a phishing clone.", "reveals_clue_id": "c2"},
            ],
            "stages": [
                {
                    "incoming": "I already paid! Just enter your card on the link so the funds arrive.",
                    "pressure_spike": True,
                    "choices": ["You only need a card number to send money, never CVV!", "That's a fake payment site!"],
                    "reply_real": "",
                    "reply_fake": "That's how courier protection works, hurry up!",
                    "reveals_clue_id": "c1",
                }
            ],
            "debrief": "Never enter your CVV or SMS code on a link sent by a buyer, receiving money never requires secret codes.",
        },
    ),

    _make_tx_case(
        slug="u3-fake-screenshot-pay",
        unit=3,
        step=2,
        diff="medium",
        elo=960,
        is_real=False,
        tactic="urgency_authority",
        sender_name="Xaridor Botir",
        sender_role="Do'kon to'lovi",
        uz={
            "title": "Yasama to'lov skrinshoti",
            "subtitle": "Soxta chek",
            "briefing": "Mijoz telefonida to'ladim deb chek rasmini ko'rsatyapti, lekin hisobingizga pul tushmadi.",
            "workspace_artifact": {
                "amount": "1 250 000 so'm",
                "operation_type": "Holati: QORALAMA / YUBORILMAGAN",
                "beneficiary_merchant": "Sizning do'koningiz",
                "iban_or_card": "Chek rasmi fotoshop/botda yasalgan (vaqti: kechagi sana)",
                "gateway_domain": "Bank hisobingizda: 0 so'm tushum",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "wire_fields", "text": "Chekda kechagi sana turibdi va holati yakunlanmagan."},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Haqiqiy bank ilovangizda bu pul hali umuman ko'ringani yo'q."},
            ],
            "verification_tools": [
                {"code": "refresh_pos", "label": "O'z bank ilovangizni yangilash", "result": "Hisobga 1 250 000 so'm tushmagan, mijoz soxta rasm ko'rsatmoqda!", "reveals_clue_id": "c2"},
            ],
            "stages": [
                {
                    "incoming": "Aka mana chek chiqdi-ku, bankingiz qotib qolgandir, shoshilyapman, tovarni beravering!",
                    "pressure_spike": True,
                    "choices": ["Pul o'z ilovamda ko'rinmaguncha tovar berilmaydi.", "Chekingizdagi sana kechagi ekan-ku!"],
                    "reply_real": "",
                    "reply_fake": "Voy, adashib boshqa rasmni ochibman, hozir...",
                    "reveals_clue_id": "c1",
                }
            ],
            "debrief": "Telefon ekranidagi rasmga emas, faqat O'Z bank ilovangizga haqiqatan pul tushganiga ishoning.",
        },
        ru={
            "title": "Поддельный скриншот оплаты",
            "subtitle": "Фальшивый чек",
            "briefing": "Клиент показывает на экране картинку чека, но деньги вам на счет не пришли.",
            "workspace_artifact": {
                "amount": "1 250 000 сум",
                "operation_type": "Статус: ЧЕРНОВИК / НЕ ПРОВЕДЕНО",
                "beneficiary_merchant": "Ваш магазин",
                "iban_or_card": "Скриншот сделан в бот-генераторе (дата вчерашняя)",
                "gateway_domain": "В вашем банке: поступление 0 сум",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "wire_fields", "text": "На картинке вчерашняя дата и неверный шрифт суммы."},
                {"id": "c2", "subtle": False, "zone": "body", "text": "В вашем собственном банковском приложении поступления нет."},
            ],
            "verification_tools": [
                {"code": "refresh_pos", "label": "Проверить свой банк", "result": "Перевода на 1 250 000 сум нет, чек нарисован в боте!", "reveals_clue_id": "c2"},
            ],
            "stages": [
                {
                    "incoming": "Вот же чек на экране, просто банк тормозит! Отдайте товар, я спешу!",
                    "pressure_spike": True,
                    "choices": ["Отдаю товар только после зачисления в моем приложении.", "На вашем чеке вчерашняя дата!"],
                    "reply_real": "",
                    "reply_fake": "Ой, не ту картинку открыл...",
                    "reveals_clue_id": "c1",
                }
            ],
            "debrief": "Скриншот чека легко подделать за 10 секунд, всегда проверяйте реальный приход денег в своем приложении.",
        },
        en={
            "title": "Photoshopped Payment Screenshot",
            "subtitle": "Fake Receipt",
            "briefing": "A customer flashes a payment receipt screenshot, but your account shows nothing.",
            "workspace_artifact": {
                "amount": "1,250,000 UZS",
                "operation_type": "Status: DRAFT / UNCONFIRMED",
                "beneficiary_merchant": "Your Shop",
                "iban_or_card": "Generated receipt image with yesterday's date",
                "gateway_domain": "Your bank balance: +0 UZS received",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "wire_fields", "text": "Receipt image shows yesterday's timestamp and draft status."},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Your own bank app shows zero incoming funds."},
            ],
            "verification_tools": [
                {"code": "refresh_pos", "label": "Refresh your bank app", "result": "Zero incoming payment, screenshot is fake.", "reveals_clue_id": "c2"},
            ],
            "stages": [
                {
                    "incoming": "Look at my screen, it went through! Your app is just lagging, let me take the item!",
                    "pressure_spike": True,
                    "choices": ["I only release items once funds appear in my own bank app.", "Your screenshot has yesterday's date!"],
                    "reply_real": "",
                    "reply_fake": "Oh, wrong screenshot...",
                    "reveals_clue_id": "c1",
                }
            ],
            "debrief": "Never trust a screenshot on someone else's phone, always confirm the balance inside your own banking app.",
        },
    ),

    _make_tx_case(
        slug="u3-real-salary-slip",
        unit=3,
        step=3,
        diff="medium",
        elo=990,
        is_real=True,
        sender_name="Buxgalteriya Bo'limi",
        sender_role="Rasmiy oylik maosh",
        uz={
            "title": "Oylik maosh tushgani haqida xabar",
            "subtitle": "Bank bildirishnomasi • Xavfsizmi?",
            "briefing": "Oyning 5-sanasida kartangizga oylik maosh tushgani haqida rasmiy xabar keldi.",
            "workspace_artifact": {
                "amount": "+ 7 800 000 so'm",
                "operation_type": "ISH HAQI TUSHUMI (Tasdiqlangan)",
                "beneficiary_merchant": "Ish joyingiz buxgalteriyasi",
                "iban_or_card": "Kartangiz •••• 4412 (Balans oshdi)",
                "gateway_domain": "Rasmiy bank ilovasi ichidagi bildirishnoma",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "wire_fields", "text": "Pul hisobingizga haqiqatan tushgan va hech qanday kod so'ralmayapti."},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Xabar rasmiy bank ilovasining o'zida ko'rinib turibdi."},
            ],
            "verification_tools": [
                {"code": "check_balance", "label": "Karta balansini ko'rish", "result": "Karta balansingiz +7 800 000 so'mga ko'paygan.", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Buxgalteriya: Oktabr oyi maoshi barcha xodimlar kartasiga tushirildi.",
                    "pressure_spike": False,
                    "choices": ["Rahmat, kartamga tushdi!"],
                    "reply_real": "Barakasini bersin!",
                    "reply_fake": "",
                    "reveals_clue_id": "c1",
                }
            ],
            "debrief": "Ajoyib! Haqiqiy oylik tushumida balans o'zgaradi va sizdan hech qanday havolaga kirish so'ralmaydi.",
        },
        ru={
            "title": "Зачисление зарплаты на карту",
            "subtitle": "Уведомление банка • Безопасно?",
            "briefing": "В день зарплаты пришло пуш-уведомление в официальном приложении банка.",
            "workspace_artifact": {
                "amount": "+ 7 800 000 сум",
                "operation_type": "ЗАЧИСЛЕНИЕ ЗАРПЛАТЫ (Проведено)",
                "beneficiary_merchant": "Бухгалтерия вашей компании",
                "iban_or_card": "Ваша карта •••• 4412 (Баланс вырос)",
                "gateway_domain": "Официальное приложение вашего банка",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "wire_fields", "text": "Деньги реально зачислены на баланс без каких-либо форм и ссылок."},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Уведомление внутри официального приложения банка."},
            ],
            "verification_tools": [
                {"code": "check_balance", "label": "Проверить баланс", "result": "Баланс карты действительно увеличился на 7 800 000 сум.", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Бухгалтерия: Зарплата за месяц перечислена на зарплатные карты.",
                    "pressure_spike": False,
                    "choices": ["Спасибо, деньги пришли!"],
                    "reply_real": "Отличного дня!",
                    "reply_fake": "",
                    "reveals_clue_id": "c1",
                }
            ],
            "debrief": "Всё чисто! Реальное зачисление зарплаты отображается прямо на балансе без переходов по ссылкам.",
        },
        en={
            "title": "Monthly Payroll Deposit Notice",
            "subtitle": "Banking App Alert • Safe or Scam?",
            "briefing": "On payday, your official banking app shows an incoming salary deposit.",
            "workspace_artifact": {
                "amount": "+ 7,800,000 UZS",
                "operation_type": "PAYROLL CREDIT (Completed)",
                "beneficiary_merchant": "Your Employer Payroll",
                "iban_or_card": "Your Card •••• 4412 (Balance increased)",
                "gateway_domain": "Official mobile banking app push",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "wire_fields", "text": "Funds are already credited to your balance with zero action requested."},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Shown directly inside your official banking app."},
            ],
            "verification_tools": [
                {"code": "check_balance", "label": "Verify card balance", "result": "Balance increased by 7,800,000 UZS.", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Payroll Team: Monthly salaries have been credited to all staff cards.",
                    "pressure_spike": False,
                    "choices": ["Got it, thank you!"],
                    "reply_real": "Have a great week!",
                    "reply_fake": "",
                    "reveals_clue_id": "c1",
                }
            ],
            "debrief": "Safe and verified! Real payroll deposits simply appear in your balance without asking you to click links.",
        },
    ),

    _make_tx_case(
        slug="u3-ceo-urgent-wire",
        unit=3,
        step=4,
        diff="hard",
        elo=1040,
        is_real=False,
        tactic="urgency_authority",
        sender_name="Bosh Direktor (Begona pochta)",
        sender_role="direktor.ofis77@gmail.com",
        uz={
            "title": "Direktorman, 15 daqiqada pul o'tkazing!",
            "subtitle": "Rahbar nomidan firibgarlik",
            "briefing": "Buxgalterga go'yoki direktor nomidan shoshilinch to'lov buyrug'i keldi.",
            "workspace_artifact": {
                "amount": "14 000 000 so'm",
                "operation_type": "Shoshilinch o'tkazma (Shartnomasiz)",
                "beneficiary_merchant": "Noma'lum YTT hisobi",
                "iban_or_card": "20208000900000991822 (Ro'yxatda yo'q hisob)",
                "gateway_domain": "Buyruq kelgan pochta: direktor.ofis77@gmail.com",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "body", "text": "Direktor korporativ pochtadan emas, oddiy bepul @gmail.com ochib yozyapti."},
                {"id": "c2", "subtle": False, "zone": "wire_fields", "text": "Shartnomasiz begona hisobga 15 daqiqada pul o'tkazishni va tel qilmaslikni so'rayapti."},
            ],
            "verification_tools": [
                {"code": "call_ceo", "label": "Direktorning o'ziga qo'ng'iroq qilish", "result": "Direktor: Men hech kimga gmail'dan xat yozmadim, o'tkazmang!", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Men yopiq majlisdaman, tel qilmang! Hoziroq shu hisobga 14 million o'tkazing, hujjatini kechqurun beraman!",
                    "pressure_spike": True,
                    "choices": ["Og'zaki yoki gmail xati bilan pul chiqarmayman, o'zingizga tel qilaman!", "Bu korporativ pochta emas-ku!"],
                    "reply_real": "",
                    "reply_fake": "Buyrug'imni muhokama qilmang, shartnoma kuyib ketadi!",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "Rahbar nomidan kelgan shoshilinch to'lov buyrug'ini har doim telefon orqali jonli tasdiqlang.",
        },
        ru={
            "title": "Я директор, срочно переведите 14 млн!",
            "subtitle": "Фальшивое поручение руководителя",
            "briefing": "Бухгалтеру пришло срочное требование оплатить счет от имени директора.",
            "workspace_artifact": {
                "amount": "14 000 000 сум",
                "operation_type": "Срочный платеж без договора",
                "beneficiary_merchant": "Неизвестный получатель",
                "iban_or_card": "20208000900000991822 (Нет в базе компании)",
                "gateway_domain": "Отправитель: direktor.ofis77@gmail.com",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "body", "text": "Письмо пришло с бесплатного ящика @gmail.com вместо рабочей почты."},
                {"id": "c2", "subtle": False, "zone": "wire_fields", "text": "Требует перевод без договора за 15 минут и запрещает звонить."},
            ],
            "verification_tools": [
                {"code": "call_ceo", "label": "Позвонить директору лично", "result": "Директор: Я ничего не просил оплачивать, это мошенники!", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Я на совещании, не звоните! Переведите 14 миллионов за 15 минут, документы будут вечером!",
                    "pressure_spike": True,
                    "choices": ["По письму с gmail деньги не перевожу, перезвоню лично!", "Это не корпоративная почта!"],
                    "reply_real": "",
                    "reply_fake": "Не срывайте сделку, выполняйте поручение!",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "Срочные переводы от директора на совещании с чужой почты, классическая схема обмана бухгалтерии.",
        },
        en={
            "title": "'I'm the CEO, Wire Funds in 15 Mins!'",
            "subtitle": "Fake Boss Request",
            "briefing": "An urgent message claiming to be the company director demands a quick transfer.",
            "workspace_artifact": {
                "amount": "14,000,000 UZS",
                "operation_type": "Urgent transfer (No invoice)",
                "beneficiary_merchant": "Unregistered Vendor",
                "iban_or_card": "20208000900000991822 (Not in vendor list)",
                "gateway_domain": "Sent from: direktor.ofis77@gmail.com",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "body", "text": "Sent from a free @gmail.com address instead of company mail."},
                {"id": "c2", "subtle": False, "zone": "wire_fields", "text": "Demands instant transfer to an unknown account and says 'don't call'."},
            ],
            "verification_tools": [
                {"code": "call_ceo", "label": "Call the CEO's mobile", "result": "CEO: 'I never sent that email, block it!'", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "I'm in a closed meeting, don't call! Send 14M right now, paperwork comes tonight!",
                    "pressure_spike": True,
                    "choices": ["I never wire funds from a Gmail note without calling first!", "That's not your work email!"],
                    "reply_real": "",
                    "reply_fake": "Don't question me or we lose the deal!",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "Always verify urgent payment requests claiming to be from leadership via a direct phone call.",
        },
    ),

    # =========================================================================
    # BO'LIM 4, ISHCHI POCHTA VA HUJJATLAR EKSPERTIZASI
    # =========================================================================
    _make_msg_case(
        slug="u4-lookalike-domain",
        unit=4,
        step=1,
        diff="medium",
        elo=1080,
        is_real=False,
        tactic="domain_spoofing",
        sender_name="Pochta Xizmati",
        sender_addr="support@kapita1bank.uz",
        uz={
            "title": "Bir harfi o'zgartirilgan soxta domen",
            "subtitle": "Diqqat sinovi: l yoki 1?",
            "briefing": "Ishchi parolingizni yangilash so'ralgan xat keldi. Manzilga sinchiklab qarang!",
            "workspace_artifact": {
                "subject": "Ishchi pochta parolingiz bugun tugaydi",
                "from_name": "IT Support",
                "from_email": "support@kapita1bank.uz (l harfi o'rniga 1 raqami!)",
                "reply_to": "login@kapita1bank.uz",
                "spf_status": "Tashqi begona domen!",
                "body": "Xavfsizlik qoidasiga ko'ra parolingiz muddati tugadi. Ishdan uzilib qolmaslik uchun pastdagi tugma orqali joriy parolingizni kiriting.",
                "cta_label": "Parolni saqlab qolish",
                "cta_url_preview": "https://kapita1bank.uz/webmail-login",
            },
            "clues": [
                {"id": "c1", "subtle": True, "zone": "header", "text": "kapita1bank.uz domenida l harfi o'rniga 1 raqami yozilgan!"},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Soxta saytda hozirgi ishchi parolingizni yozib olishmoqchi."},
            ],
            "verification_tools": [
                {"code": "whois", "label": "Domenni harflab tekshirish", "result": "kapita-1-bank.uz, firibgarlar ochgan egizak domen!", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Parol yangilanmasa 20 daqiqada pochtangiz yopiladi!",
                    "pressure_spike": True,
                    "choices": ["Domenda l o'rniga 1 raqami turibdi-ku!", "Parolni faqat ichki sozlamalardan o'zgartiraman."],
                    "reply_real": "",
                    "reply_fake": "Bu yangi server manzili, tezroq kiring!",
                    "reveals_clue_id": "c1",
                }
            ],
            "debrief": "Firibgarlar ko'pincha domendagi bitta harfni o'xshash raqamga (`l` -> `1`, `o` -> `0`, `m` -> `rn`) almashtirishadi.",
        },
        ru={
            "title": "Подмена одной буквы в домене",
            "subtitle": "Проверка внимания: l или 1?",
            "briefing": "Пришло письмо о смене рабочего пароля. Внимательно прочитайте адрес отправителя!",
            "workspace_artifact": {
                "subject": "Срок вашего рабочего пароля истекает сегодня",
                "from_name": "IT Support",
                "from_email": "support@kapita1bank.uz (цифра 1 вместо буквы l!)",
                "reply_to": "login@kapita1bank.uz",
                "spf_status": "Чужой домен-двойник!",
                "body": "Срок действия пароля истек. Чтобы почта не отключилась, введите текущий пароль на странице ниже.",
                "cta_label": "Продлить пароль",
                "cta_url_preview": "https://kapita1bank.uz/webmail-login",
            },
            "clues": [
                {"id": "c1", "subtle": True, "zone": "header", "text": "В адресе kapita1bank.uz вместо буквы l стоит цифра 1!"},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Поддельная форма входа для кражи рабочего пароля."},
            ],
            "verification_tools": [
                {"code": "whois", "label": "Проверить домен по буквам", "result": "kapita-1-bank.uz, поддельный домен-двойник!", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Через 20 минут доступ к почте закроется!",
                    "pressure_spike": True,
                    "choices": ["В домене цифра 1 вместо буквы l!", "Меняю пароль только внутри системы."],
                    "reply_real": "",
                    "reply_fake": "Это просто зеркало сервера, вводите логин!",
                    "reveals_clue_id": "c1",
                }
            ],
            "debrief": "Всегда проверяйте домен по буквам: замена `l` на `1` или `o` на `0`, любимый прием фишинга.",
        },
        en={
            "title": "Spot the 1-Character Fake Domain",
            "subtitle": "Look closely: 'l' or '1'?",
            "briefing": "An email asks you to renew your work password. Read the sender domain carefully!",
            "workspace_artifact": {
                "subject": "Your work email password expires today",
                "from_name": "IT Support",
                "from_email": "support@kapita1bank.uz (number '1' instead of 'l'!)",
                "reply_to": "login@kapita1bank.uz",
                "spf_status": "External lookalike domain!",
                "body": "Your password expires today. Click below and enter your current password to keep your mailbox active.",
                "cta_label": "Keep My Password",
                "cta_url_preview": "https://kapita1bank.uz/webmail-login",
            },
            "clues": [
                {"id": "c1", "subtle": True, "zone": "header", "text": "kapita1bank.uz swaps the letter 'l' with the digit '1'!"},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Fake login page built to steal your work password."},
            ],
            "verification_tools": [
                {"code": "whois", "label": "Inspect domain spelling", "result": "kapita-1-bank.uz is a newly registered lookalike trap!", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Mailbox locks in 20 minutes unless updated!",
                    "pressure_spike": True,
                    "choices": ["That domain has a '1' instead of an 'l'!", "I never enter passwords from email links."],
                    "reply_real": "",
                    "reply_fake": "It's just our backup portal, sign in fast!",
                    "reveals_clue_id": "c1",
                }
            ],
            "debrief": "Lookalike domains swap tiny characters (`l` -> `1`, `m` -> `rn`) hoping you skim past the address.",
        },
    ),

    _make_doc_case(
        slug="u4-changed-iban",
        unit=4,
        step=2,
        diff="hard",
        elo=1130,
        is_real=False,
        tactic="domain_spoofing",
        sender_name="Ta'minotchi MChJ",
        sender_role="Hisob-faktura #88",
        uz={
            "title": "Hisob raqamimiz o'zgardi xati",
            "subtitle": "Soxta hisob-faktura",
            "briefing": "Doimiy hamkor nomidan bugungi to'lovni yangi hisob raqamga o'tkazing degan hujjat keldi.",
            "workspace_artifact": {
                "doc_title": "HISOB-FAKTURA QO'SHIMCHASI #88-B",
                "issuer": "Grand Stroy Ta'minot nomidan",
                "tin_stir": "Yangi hisob: Begona xususiy firma hisobi (Eski shartnomaga mos emas!)",
                "doc_body": "Diqqat: Eski bank hisobimizda profilaktika ketmoqda. Bugungi 28 000 000 so'm to'lovni yangi hisob raqamga o'tkazing. Buxgalterimiz ta'tilda, tel qilib o'tirmang.",
                "stamp_note": "Muhr xira skaner qilingan va rasm sifatida yopishtirilgan.",
                "attachment_name": "Yangi_Rekvizit_2026.pdf",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "wire_fields", "text": "Hisob raqam shartnomadagi hamkorga emas, boshqa firmaga tegishli."},
                {"id": "c2", "subtle": False, "zone": "stamp_footer", "text": "Muhr qirqib yopishtirilgan va telefon qilib tekshirmaslik so'ralgan."},
            ],
            "verification_tools": [
                {"code": "call_partner", "label": "Hamkorning eski raqamiga qo'ng'iroq qilish", "result": "Hamkor: Hisob raqamimiz o'zgargani yo'q! Pochtamizni buzishibdi!", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "To'lovni bugun yangi rekvizitga o'tkazsangiz 5% chegirma qilamiz!",
                    "pressure_spike": True,
                    "choices": ["Rekvizit o'zgarsa, albatta hamkor bilan telefonda tasdiqlaymiz!", "Muhringiz soxta yopishtirilgan!"],
                    "reply_real": "",
                    "reply_fake": "Telefonga vaqt ketkazmang, yuk mashinasi tayyor turibdi!",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "Hamkor hisob raqamimiz o'zgardi deb xat yozsa, to'lovdan oldin har doim shartnomadagi eski raqamiga qo'ng'iroq qiling.",
        },
        ru={
            "title": "Письмо У нас сменились реквизиты",
            "subtitle": "Подмена счета поставщика",
            "briefing": "От имени постоянного подрядчика пришло письмо с просьбой оплатить сегодняшний счет по новым реквизитам.",
            "workspace_artifact": {
                "doc_title": "ДОПОЛНЕНИЕ К СЧЕТУ #88-B",
                "issuer": "От имени ООО Гранд Строй",
                "tin_stir": "Новый счет: принадлежит сторонней фирме-однодневке!",
                "doc_body": "Внимание: наш прежний счет на проверке. Переведите сегодняшние 28 000 000 сум по новым реквизитам. Бухгалтер в отпуске, звонить не нужно.",
                "stamp_note": "Печать размыта и вставлена поверх текста картинкой.",
                "attachment_name": "Novye_Rekvizity_2026.pdf",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "wire_fields", "text": "Новые реквизиты оформлены на совершенно другое юрлицо."},
                {"id": "c2", "subtle": False, "zone": "stamp_footer", "text": "Вставленная картинкой печать и просьба не звонить для сверки."},
            ],
            "verification_tools": [
                {"code": "call_partner", "label": "Позвонить подрядчику по номеру из договора", "result": "Подрядчик: Реквизиты те же! Нашу почту взломали!", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "За быструю оплату сегодня дадим скидку 5%!",
                    "pressure_spike": True,
                    "choices": ["Смену реквизитов всегда сверяем по телефону из договора!", "Печать на документе поддельная!"],
                    "reply_real": "",
                    "reply_fake": "Не тратьте время на звонки, машина уже на погрузке!",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "Любое письмо о смене банковских реквизитов обязательно перепроверяется звонком по старому известному номеру партнера.",
        },
        en={
            "title": "'We Changed Our Bank Account' Invoice",
            "subtitle": "Vendor Invoice Hijack",
            "briefing": "A regular supplier sends a notice asking you to wire today's payment to a brand-new account.",
            "workspace_artifact": {
                "doc_title": "INVOICE ADDENDUM #88-B",
                "issuer": "Claiming: Grand Supply LLC",
                "tin_stir": "New IBAN belongs to an unrelated shell company!",
                "doc_body": "Notice: Our main bank account is under maintenance. Send today's 28,000,000 UZS payment to the new account above. Our accountant is away, no need to call.",
                "stamp_note": "Blurry pasted image stamp.",
                "attachment_name": "Updated_Bank_Details.pdf",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "wire_fields", "text": "New account belongs to a completely different entity."},
                {"id": "c2", "subtle": False, "zone": "stamp_footer", "text": "Copy-pasted stamp image plus excuse not to call and verify."},
            ],
            "verification_tools": [
                {"code": "call_partner", "label": "Call vendor's saved phone number", "result": "Vendor: 'Our bank account hasn't changed, don't pay that!'", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Pay today to the new account and we'll give a 5% discount!",
                    "pressure_spike": True,
                    "choices": ["We always verify bank changes by phone first!", "That stamp is pasted onto the PDF!"],
                    "reply_real": "",
                    "reply_fake": "No need to call, the shipment is waiting!",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "Whenever a supplier emails 'updated bank details', always verify by calling the number on your original contract.",
        },
    ),

    _make_msg_case(
        slug="u4-real-it-notice",
        unit=4,
        step=3,
        diff="medium",
        elo=1160,
        is_real=True,
        urgency=False,
        sender_name="Ichki IT Bo'limi",
        sender_addr="it@kompaniya.uz",
        uz={
            "title": "Shanba kungi Wi-Fi profilaktikasi",
            "subtitle": "Ichki IT e'loni • Xavfsizmi?",
            "briefing": "IT bo'limidan dam olish kuni tungi texnik ishlar haqida oddiy ogohlantirish keldi.",
            "workspace_artifact": {
                "subject": "Ma'lumot uchun: Shanba tungi 02:00 da ofis Wi-Fi yangilanadi",
                "from_name": "IT Bo'limi",
                "from_email": "it@kompaniya.uz",
                "reply_to": "it@kompaniya.uz",
                "spf_status": "Tasdiqlangan korporativ imzo ✓",
                "body": "Hurmatli jamoa, shanba kuni tungi 02:00 dan 03:30 gacha ofis routerlari yangilanadi. Sizdan hech qanday amal yoki parol kiritish talab qilinmaydi, dushanba kuni barchasi odatdagidek ishlaydi.",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "header", "text": "Toza rasmiy ichki pochta va tasdiqlangan imzo."},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Hech qanday havola yo'q va hech narsa kiritish kerak emas deb ochiq yozilgan."},
            ],
            "verification_tools": [
                {"code": "check_it_board", "label": "Ichki IT e'lonlar taxtasini ko'rish", "result": "Shanba kungi tungi yangilanish reja jadvalida bor.", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Savollar bo'lsa ichki 104 raqamiga bog'lanishingiz mumkin.",
                    "pressure_spike": False,
                    "choices": ["Tushunarli, rahmat!"],
                    "reply_real": "Yaxshi dam oling!",
                    "reply_fake": "",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "To'g'ri! Haqiqiy texnik e'lon faqat xabar beradi, shoshilinch linkga kirib parol yozishni so'ramaydi.",
        },
        ru={
            "title": "Плановые работы с офисным Wi-Fi",
            "subtitle": "Уведомление ИТ • Безопасно?",
            "briefing": "ИТ-отдел прислал информационное письмо о ночном обновлении роутеров в субботу.",
            "workspace_artifact": {
                "subject": "К сведению: обновление Wi-Fi в субботу с 02:00 до 03:30",
                "from_name": "ИТ-отдел",
                "from_email": "it@kompaniya.uz",
                "reply_to": "it@kompaniya.uz",
                "spf_status": "Подтвержденная внутренняя подпись ✓",
                "body": "Коллеги, в ночь на субботу с 02:00 до 03:30 проведем перезагрузку офисных точек Wi-Fi. Никаких действий или ввода паролей от вас не требуется.",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "header", "text": "Официальный внутренний адрес и проверенная подпись."},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Нет ссылок и прямо указано, что вводить ничего не нужно."},
            ],
            "verification_tools": [
                {"code": "check_it_board", "label": "Сверить график работ ИТ", "result": "Ночное окно обслуживания официально запланировано.", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "По любым вопросам звоните на внутренний 104.",
                    "pressure_spike": False,
                    "choices": ["Принято, спасибо!"],
                    "reply_real": "Хороших выходных!",
                    "reply_fake": "",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "Верно! Настоящее ИТ-уведомление просто информирует и не требует вводить пароли по ссылкам.",
        },
        en={
            "title": "Saturday Night Wi-Fi Maintenance Info",
            "subtitle": "Internal IT Notice • Safe or Scam?",
            "briefing": "IT sent a heads-up about overnight router maintenance this weekend.",
            "workspace_artifact": {
                "subject": "FYI: Office Wi-Fi maintenance Saturday 2:00–3:30 AM",
                "from_name": "IT Support",
                "from_email": "it@kompaniya.uz",
                "reply_to": "it@kompaniya.uz",
                "spf_status": "Verified internal signature ✓",
                "body": "Hi everyone, we'll reboot office Wi-Fi routers Saturday from 2:00 to 3:30 AM. No action or password entry is needed from you.",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "header", "text": "Verified internal IT address."},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Zero links and explicitly requires no login or action."},
            ],
            "verification_tools": [
                {"code": "check_it_board", "label": "Check IT maintenance calendar", "result": "Scheduled maintenance confirmed.", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Reach out on ext. 104 if you have any questions.",
                    "pressure_spike": False,
                    "choices": ["Got it, thanks!"],
                    "reply_real": "Have a great weekend!",
                    "reply_fake": "",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "Clean and legitimate! Real IT maintenance notices inform you calmly without asking for credentials.",
        },
    ),

    _make_doc_case(
        slug="u4-fake-tax-fine",
        unit=4,
        step=4,
        diff="hard",
        elo=1190,
        is_real=False,
        tactic="forged_mandate_malware",
        sender_name="Soliq Tekshiruvi",
        sender_role="shtraf-uz@mail-box99.ru",
        uz={
            "title": "Jarima haqida xat va .pdf.exe virus fayl",
            "subtitle": "Zararli biriktirma",
            "briefing": "Katta jarima bilan qo'rqitib, ilova qilingan faylni kompyuterda ochishni talab qilishmoqda.",
            "workspace_artifact": {
                "doc_title": "JARIMA XABARNOMASI #9012",
                "issuer": "shtraf-uz@mail-box99.ru (Begona pochta!)",
                "tin_stir": "STIR raqami yozilmagan, Hurmatli soliq to'lovchi deb umumiy yozilgan",
                "doc_body": "Hisobotingizda kamchilik topildi! Bugun soat 17:00 gacha pastdagi faylni yuklab olib tanishmasangiz, hisob raqamingiz muzlatiladi.",
                "stamp_note": "Elektron raqamli imzo (QR-kod) mavjud emas.",
                "attachment_name": "Soliq_Qarori_2026.pdf.exe (DIQQAT: .exe dastur!)",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "attachment", "text": "Fayl nomi oxiri .pdf emas, .exe (virus dastur)!"},
                {"id": "c2", "subtle": False, "zone": "stamp_footer", "text": "Rasmiy QR-kod yo'q va xat begona @mail-box99.ru pochtadan kelgan."},
            ],
            "verification_tools": [
                {"code": "scan_file", "label": "Faylni xavfsiz tekshirish", "result": "XAVFLI VIRUS: .pdf.exe fayli kompyuterdagi parollarni o'g'irlaydigan troyan!", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Faylni ochdingizmi? Antivirusni o'chirib turing, bo'lmasa ochilmaydi!",
                    "pressure_spike": True,
                    "choices": ["Hujjat hech qachon .exe bo'lmaydi, bu virus!", "Rasmiy soliq kabinetida hech qanday jarima yo'q!"],
                    "reply_real": "",
                    "reply_fake": "Arxivlangan maxsus hujjat shunaqa bo'ladi, tez oching!",
                    "reveals_clue_id": "c1",
                }
            ],
            "debrief": "Fayl oxiriga doim qarang: `.pdf.exe` yoki `.doc.scr`, hujjat niqobidagi virus dasturdir!",
        },
        ru={
            "title": "Штраф и вирусный файл .pdf.exe",
            "subtitle": "Вредоносное вложение",
            "briefing": "Пугают блокировкой счета и требуют открыть прикрепленный файл.",
            "workspace_artifact": {
                "doc_title": "ТРЕБОВАНИЕ ОБ УПЛАТЕ ШТРАФА #9012",
                "issuer": "shtraf-uz@mail-box99.ru (Чужая почта!)",
                "tin_stir": "ИНН вашей компании даже не указан",
                "doc_body": "Выявлено нарушение отчетности! Откройте приложенный акт до 17:00, иначе расчетный счет будет заблокирован.",
                "stamp_note": "Отсутствует официальный QR-код проверки документа.",
                "attachment_name": "Akt_Proverki_2026.pdf.exe (ВНИМАНИЕ: .exe программа!)",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "attachment", "text": "Двойное расширение .pdf.exe, это исполняемый вирус, а не документ!"},
                {"id": "c2", "subtle": False, "zone": "stamp_footer", "text": "Нет QR-кода верификации, письмо с левого ящика @mail-box99.ru."},
            ],
            "verification_tools": [
                {"code": "scan_file", "label": "Проверить файл в песочнице", "result": "ВИРУС: троян для кражи паролей под видом PDF!", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Если файл не открывается, временно отключите антивирус!",
                    "pressure_spike": True,
                    "choices": ["Документы не бывают .exe, это вирус!", "В личном кабинете налоговой штрафов нет!"],
                    "reply_real": "",
                    "reply_fake": "Это просто защищенный архив, открывайте быстрее!",
                    "reveals_clue_id": "c1",
                }
            ],
            "debrief": "Всегда смотрите на конец имени файла: `.pdf.exe`, это программа-вирус, замаскированная под документ.",
        },
        en={
            "title": "Tax Fine Threat with a '.pdf.exe' File",
            "subtitle": "Malware Attachment",
            "briefing": "A scary penalty notice demands you open an attached file before 5:00 PM.",
            "workspace_artifact": {
                "doc_title": "PENALTY NOTICE #9012",
                "issuer": "shtraf-uz@mail-box99.ru (External mail!)",
                "tin_stir": "No company Tax ID listed, generic 'Dear Taxpayer'",
                "doc_body": "Your accounts will be frozen at 5:00 PM unless you download and open the attached compliance notice.",
                "stamp_note": "Missing official verification QR code.",
                "attachment_name": "Tax_Order_2026.pdf.exe (WARNING: .exe program!)",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "attachment", "text": "Ends in .exe, an executable malware program disguised as a PDF!"},
                {"id": "c2", "subtle": False, "zone": "stamp_footer", "text": "No official QR seal and sent from @mail-box99.ru."},
            ],
            "verification_tools": [
                {"code": "scan_file", "label": "Sandbox scan attachment", "result": "MALWARE DETECTED: Password-stealing trojan!", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Turn off your antivirus if the document won't open!",
                    "pressure_spike": True,
                    "choices": ["Real PDFs never end in .exe, that's malware!", "Our official tax portal shows zero fines!"],
                    "reply_real": "",
                    "reply_fake": "It's just a self-extracting form, open it now!",
                    "reveals_clue_id": "c1",
                }
            ],
            "debrief": "Always check the final file extension: `.pdf.exe` is an executable virus pretending to be a document.",
        },
    ),

    # =========================================================================
    # BO'LIM 5, EKSPERT TUZOQLAR VA BO'LIM FINALI
    # =========================================================================
    _make_msg_case(
        slug="u5-hr-bonus-trap",
        unit=5,
        step=1,
        diff="hard",
        elo=1230,
        is_real=False,
        tactic="domain_spoofing",
        sender_name="Kadrlar Bo'limi",
        sender_addr="hr-mukofot@company-bonus.net",
        uz={
            "title": "Bayram mukofoti ro'yxati tuzog'i",
            "subtitle": "Shirin va'da orqali parol olish",
            "briefing": "Qo'rqitish o'rniga mukofot puli va'da qilib ishchi login-parolingizni so'rashyapti.",
            "workspace_artifact": {
                "subject": "Choraklik 2 500 000 so'm mukofot ro'yxatini tasdiqlang!",
                "from_name": "HR Mukofot Bo'limi",
                "from_email": "hr-mukofot@company-bonus.net",
                "reply_to": "hr-mukofot@company-bonus.net",
                "spf_status": "Begona tashqi sayt",
                "body": "Siz eng faol xodimlar ro'yxatiga kiritildingiz! Mukofot shu juma tushishi uchun 15 daqiqa ichida havolaga kirib ishchi login va parolingiz bilan ro'yxatga imzo qo'ying.",
                "cta_label": "Mukofotni tasdiqlash",
                "cta_url_preview": "https://company-bonus.net/sign-login",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "header", "text": "Tashqi company-bonus.net domeni kompaniyaga tegishli emas."},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Mukofot yozish uchun xodimdan hech qachon parol so'ralmaydi."},
            ],
            "verification_tools": [
                {"code": "ask_hr", "label": "HR bo'limidan so'rash", "result": "HR: Biz bunday xat tarqatmadik, bu fishing!", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Ro'yxat yopilyapti, tezroq login qilib tasdiqlang!",
                    "pressure_spike": True,
                    "choices": ["Mukofot tushirish uchun parolim kerak emas!", "Domen bizning kompaniyaniki emas!"],
                    "reply_real": "",
                    "reply_fake": "Yangi elektron vedomost tizimi shunaqa!",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "Firibgarlar faqat qo'rqitishmaydi, ko'pincha mukofot yoki sovg'a va'da qilib ham parol o'g'irlashadi.",
        },
        ru={
            "title": "Ловушка со списком на премию",
            "subtitle": "Приманка вместо запугивания",
            "briefing": "Вместо угроз вам обещают квартальную премию, нужно лишь войти под рабочим паролем.",
            "workspace_artifact": {
                "subject": "Подтвердите выплату премии 2 500 000 сум!",
                "from_name": "Отдел кадров",
                "from_email": "hr-mukofot@company-bonus.net",
                "reply_to": "hr-mukofot@company-bonus.net",
                "spf_status": "Внешний чужой сайт",
                "body": "Вы включены в список премирования! Войдите под рабочим логином и паролем за 15 минут, чтобы подписать ведомость.",
                "cta_label": "Подтвердить премию",
                "cta_url_preview": "https://company-bonus.net/sign-login",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "header", "text": "Чужой внешний домен company-bonus.net."},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Бухгалтерии и HR никогда не нужен ваш пароль для выплаты премии."},
            ],
            "verification_tools": [
                {"code": "ask_hr", "label": "Уточнить в HR-отделе", "result": "HR: Мы не рассылали никаких ссылок, это фишинг!", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Ведомость закрывается через 10 минут!",
                    "pressure_spike": True,
                    "choices": ["Для начисления премии мой пароль не нужен!", "Это чужой сайт!"],
                    "reply_real": "",
                    "reply_fake": "Таков новый порядок электронной подписи!",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "Фишинг играет не только на страхе, но и на приятных обещаниях премии или бонуса.",
        },
        en={
            "title": "'Sign Here for Your Holiday Bonus' Trap",
            "subtitle": "Reward Bait Phishing",
            "briefing": "Instead of threats, this email promises a cash bonus if you log in within 15 minutes.",
            "workspace_artifact": {
                "subject": "Confirm your $250 quarterly bonus!",
                "from_name": "HR Rewards",
                "from_email": "hr-mukofot@company-bonus.net",
                "reply_to": "hr-mukofot@company-bonus.net",
                "spf_status": "Unverified external domain",
                "body": "You made the top-performer bonus list! Log in with your work username and password within 15 minutes to claim Friday's payout.",
                "cta_label": "Claim Bonus",
                "cta_url_preview": "https://company-bonus.net/sign-login",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "header", "text": "External domain company-bonus.net is unrelated to your company."},
                {"id": "c2", "subtle": False, "zone": "body", "text": "HR never needs your password to issue payroll bonuses."},
            ],
            "verification_tools": [
                {"code": "ask_hr", "label": "Ping HR on internal chat", "result": "HR: 'We never sent that, report it immediately!'", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Payout sheet closes in 10 minutes!",
                    "pressure_spike": True,
                    "choices": ["HR never needs my password to pay a bonus!", "That's an external website!"],
                    "reply_real": "",
                    "reply_fake": "It's our new external reward portal!",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "Scammers don't just use fear, 'claim your bonus' emails are one of the highest-click phishing baits.",
        },
    ),

    _make_doc_case(
        slug="u5-qr-wifi-swap",
        unit=5,
        step=2,
        diff="hard",
        elo=1280,
        is_real=False,
        tactic="domain_spoofing",
        sender_name="Noma'lum QR E'lon",
        sender_role="Ofis liftidagi varaqcha",
        uz={
            "title": "Devordagi shubhali QR-kod (Quishing)",
            "subtitle": "QR-kod orqali akuntni o'g'irlash",
            "briefing": "Ofis koridorida Yangi tezkor korporativ Wi-Fi, QR kodni skanerlang degan varaqcha yopishtirilgan.",
            "workspace_artifact": {
                "doc_title": "TEZKOR OFIS WI-FI 6G ULASH VARAQCHASI",
                "issuer": "Muallifi ko'rsatilmagan (oddiy skotchda yopishtirilgan)",
                "tin_stir": "QR-kod manzili: http://wifi-auth-login.cc (Tashqi sayt!)",
                "doc_body": "Yangi tezkor internetga ulanish uchun telefon kamerangizda QR-kodni oching va ishchi Telegram yoki korporativ pochtangiz kodi bilan kiring.",
                "stamp_note": "IT bo'limining rasmiy belgisi yo'q.",
                "attachment_name": "QR_Link -> wifi-auth-login.cc",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "wire_fields", "text": "QR-kod tashqi wifi-auth-login.cc parol o'g'irlash saytiga olib boradi."},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Ofis Wi-Fi tarmog'i hech qachon Telegram kodini so'ramaydi!"},
            ],
            "verification_tools": [
                {"code": "ask_it", "label": "IT xodimdan so'rash", "result": "IT: Devorga hech qanday QR-kod yopishtirmadik, darhol yirtib tashlang!", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Sayt ochildi: Bepul internet uchun Telegramga kelgan 5 xonali kodni kiriting.",
                    "pressure_spike": True,
                    "choices": ["Bu Telegram akkauntimni o'g'irlash sayti-ku!", "IT bo'limiga xabar beraman."],
                    "reply_real": "",
                    "reply_fake": "...",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "QR-kod ham oddiy havoladek gap: noma'lum QR-kodni skanerlab, hech qachon Telegram yoki pochta kodingizni kiritmang.",
        },
        ru={
            "title": "Подозрительный QR-код на стене",
            "subtitle": "Кража аккаунта через QR",
            "briefing": "В коридоре скотчем наклеено объявление: Новый быстрый Wi-Fi, отсканируйте QR-код.",
            "workspace_artifact": {
                "doc_title": "ПОДКЛЮЧЕНИЕ К БЫСТРОМУ WI-FI 6G",
                "issuer": "Без подписи (наклеено у входа)",
                "tin_stir": "Ссылка внутри QR: http://wifi-auth-login.cc",
                "doc_body": "Наведите камеру на QR-код и авторизуйтесь через код из Telegram или рабочую почту для доступа к скоростному интернету.",
                "stamp_note": "Нет логотипа и подписи ИТ-службы.",
                "attachment_name": "QR_Link -> wifi-auth-login.cc",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "wire_fields", "text": "QR-код ведет на чужой сайт wifi-auth-login.cc."},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Офисный Wi-Fi никогда не просит код входа в ваш Telegram!"},
            ],
            "verification_tools": [
                {"code": "ask_it", "label": "Спросить ИТ-отдел", "result": "ИТ: Мы ничего не клеили, снимите эту листовку!", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Страница на экране: Введите 5-значный код из Telegram для включения Wi-Fi.",
                    "pressure_spike": True,
                    "choices": ["Это угон моего Telegram-аккаунта!", "Сообщаю в службу безопасности."],
                    "reply_real": "",
                    "reply_fake": "...",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "QR-код легко прячет фишинговую ссылку, никогда не вводите коды мессенджеров после сканирования наклеек.",
        },
        en={
            "title": "Shady 'Free Fast Wi-Fi' QR Poster",
            "subtitle": "QR Code Phishing",
            "briefing": "A taped flyer in the hallway says 'Scan QR for high-speed office Wi-Fi'.",
            "workspace_artifact": {
                "doc_title": "HIGH-SPEED OFFICE WI-FI 6G ACCESS",
                "issuer": "Unsigned flyer taped near elevator",
                "tin_stir": "QR URL points to: http://wifi-auth-login.cc",
                "doc_body": "Scan the QR code with your phone camera and sign in using your Telegram login code or work email password.",
                "stamp_note": "No official IT badge.",
                "attachment_name": "QR_Link -> wifi-auth-login.cc",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "wire_fields", "text": "QR code opens an external phishing page wifi-auth-login.cc."},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Office Wi-Fi never asks for your Telegram login code!"},
            ],
            "verification_tools": [
                {"code": "ask_it", "label": "Check with IT", "result": "IT: 'We never posted QR flyers, take it down!'", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Webpage prompt: 'Enter the 5-digit code sent to your Telegram app'.",
                    "pressure_spike": True,
                    "choices": ["That's trying to hijack my Telegram account!", "Reporting to IT immediately."],
                    "reply_real": "",
                    "reply_fake": "...",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "QR codes can hide malicious links just like emails, always check the URL before typing any code.",
        },
    ),

    _make_tx_case(
        slug="u5-legit-escrow-audit",
        unit=5,
        step=3,
        diff="expert",
        elo=1340,
        rep=0,
        is_real=True,
        sender_name="G'aznachilik Bo'limi (Ikki tomonlama tasdiq)",
        sender_role="Shartnoma #2026-09",
        uz={
            "title": "Ikki bosqichli rasmiy shartnoma to'lovi",
            "subtitle": "Ekspert sinovi • Xavfsizmi?",
            "briefing": "Katta summa har doim ham firibgar emas: hujjat, shartnoma va jonli tasdiqni solishtiring.",
            "workspace_artifact": {
                "amount": "42 000 000 so'm",
                "operation_type": "Rejadagi server ijarasi (2 ta imzo bilan tasdiqlangan ✓)",
                "beneficiary_merchant": "UzCloud Data Center MChJ (3 yillik rasmiy hamkor)",
                "iban_or_card": "Shartnomadagi o'zgarmagan rasmiy hisob raqam ✓",
                "gateway_domain": "Ichki buxgalteriya tizimi (1C / SAP tasdig'i bor)",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "wire_fields", "text": "Hisob raqam 3 yillik rasmiy shartnomadagi rekvizit bilan 100% bir xil."},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Hech kim shoshiltirmayapti va ikki mas'ul xodim imzosi joyida."},
            ],
            "verification_tools": [
                {"code": "verify_contract", "label": "Shartnoma rekvizitini solishtirish", "result": "Hisob raqam va summa yillik shartnomaga to'liq mos keladi.", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Bosh hisobchi: UzCloud oylik to'lovini tekshirib ko'ring, shoshilinch emas, bugun ish yakunigacha tasdiqlasangiz yetarli.",
                    "pressure_spike": False,
                    "choices": ["Rekvizitlar shartnomaga to'liq mos, tasdiqlayman."],
                    "reply_real": "Rahmat!",
                    "reply_fake": "",
                    "reveals_clue_id": "c1",
                }
            ],
            "debrief": "Haqiqiy professional farqni biladi: shartnoma, rekvizit va sokin ikki tomonlama tasdiq joyida bo'lsa, bu toza rasmiy to'lov.",
        },
        ru={
            "title": "Плановая оплата хостинга по договору",
            "subtitle": "Проверка эксперта • Безопасно?",
            "briefing": "Крупная сумма не всегда обман: проверьте договор, реквизиты и подписи.",
            "workspace_artifact": {
                "amount": "42 000 000 сум",
                "operation_type": "Плановая аренда серверов (Двойная подпись ✓)",
                "beneficiary_merchant": "ООО UzCloud Data Center (Штатный партнер 3 года)",
                "iban_or_card": "Реквизиты 1-в-1 совпадают с основным договором ✓",
                "gateway_domain": "Внутренняя система учета (1С / SAP)",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "wire_fields", "text": "Счет полностью совпадает с трехлетним договором партнера."},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Спокойный штатный процесс без спешки и с двумя подписями."},
            ],
            "verification_tools": [
                {"code": "verify_contract", "label": "Сверить с базой договоров", "result": "Сумма и счет полностью соответствуют договору #2026-09.", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Главбух: Проверьте плановый счет UzCloud, спешки нет, можно провести до конца рабочего дня.",
                    "pressure_spike": False,
                    "choices": ["Реквизиты сверены, всё штатно."],
                    "reply_real": "Отлично, спасибо!",
                    "reply_fake": "",
                    "reveals_clue_id": "c1",
                }
            ],
            "debrief": "Мастерство, отличать реальную работу от обмана: неизменные реквизиты, спокойный тон и двойная подпись подтверждают легитимность.",
        },
        en={
            "title": "Scheduled Cloud Hosting Invoice",
            "subtitle": "Expert Check • Safe or Scam?",
            "briefing": "A large payment isn't always fraud, check the contract, IBAN, and dual sign-off.",
            "workspace_artifact": {
                "amount": "42,000,000 UZS",
                "operation_type": "Scheduled server lease (Dual-signed ✓)",
                "beneficiary_merchant": "UzCloud Data Center LLC (3-year partner)",
                "iban_or_card": "Exact IBAN on file since 2023 ✓",
                "gateway_domain": "Internal ERP queue",
            },
            "clues": [
                {"id": "c1", "subtle": False, "zone": "wire_fields", "text": "IBAN matches the 3-year contract on file character for character."},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Zero artificial urgency and full dual-approval signatures."},
            ],
            "verification_tools": [
                {"code": "verify_contract", "label": "Cross-check ERP contract", "result": "Matches Contract #2026-09.", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Chief Accountant: Please review the monthly UzCloud invoice whenever you have a moment today.",
                    "pressure_spike": False,
                    "choices": ["Verified against contract, looks completely clean."],
                    "reply_real": "Thank you!",
                    "reply_fake": "",
                    "reveals_clue_id": "c1",
                }
            ],
            "debrief": "True pros spot legitimate workflows too: unchanged vendor IBAN, dual approval, and zero pressure.",
        },
    ),

    _make_doc_case(
        slug="u5-deepfake-boss",
        unit=5,
        step=4,
        diff="hard",
        elo=1450,
        rep=0,
        is_real=False,
        is_boss=False,  # curriculum finale; the Rep 80+ seasonal boss lives in Season models
        tactic="urgency_authority",
        sender_name="BO'LIM FINALI: Soxta Ovoz + Maxfiy To'lov",
        sender_role="Kombinatsiyalangan hujum",
        uz={
            "title": "BO'LIM FINALI: Sun'iy ovoz va Maxfiy shartnoma",
            "subtitle": "Yakuniy sinov • Barcha bilimlarni ishga soling!",
            "briefing": "Bir vaqtda rahbarning ovozli xabari va hech kimga aytmay 30 daqiqada chet elga pul o'tkazing degan buyruq keldi!",
            "workspace_artifact": {
                "doc_title": "MAXFIY BITIM TO'LOVI #X-01 (HECH KIMGA AYTMANG)",
                "issuer": "Tashqi huquqshunos (rahbar nomidan)",
                "tin_stir": "Qabul qiluvchi: Gonkongdagi noma'lum ofshor hisob raqam!",
                "doc_body": "Qat'iy sir: bu bitim haqida hamkasblaringizga va bosh hisobchiga og'iz ochmang! Rahbaringizning ovozli tasdig'i ilova qilindi, 30 daqiqa ichida 95 000 000 so'm o'tkazing.",
                "stamp_note": "Muhr o'tgan oydagi boshqa hujjatdan ko'chirib qo'yilgan!",
                "attachment_name": "Direktor_Ovozli_Xabar_AI.wav (Sun'iy yasalgan ovoz!)",
            },
            "clues": [
                {"id": "c1", "subtle": True, "zone": "attachment", "text": "Ovozli xabar sun'iy intellekt (Deepfake) yordamida rahbar ovoziga o'xshatib yasalgan!"},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Tekshirib olmasligingiz uchun hech kimga aytmang deb yolg'izlatib qo'ymoqchi."},
                {"id": "c3", "subtle": True, "zone": "wire_fields", "text": "Pul umuman notanish chet el hisob raqamiga ketmoqda."},
            ],
            "verification_tools": [
                {"code": "check_voice", "label": "Direktor bilan yuzma-yuz / rasmiy raqamda gaplashish", "result": "Direktor: Men hech qanday ovozli xabar yubormadim, ovozimni soxtalashtirishibdi!", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Direktorning ovozini o'zingiz eshitdingiz-ku! Vaqt ketkazmay to'lovni tasdiqlang, hech kim bilmasin!",
                    "pressure_spike": True,
                    "choices": ["Sun'iy ovoz va hech kimga aytma talabi bilan pul chiqarmayman!", "Hisobni bloklab xavfsizlik bo'limiga xabar beraman!"],
                    "reply_real": "",
                    "reply_fake": "Aloqa uzildi... [Firibgarlar fosh bo'ldi!]",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "TABRIKLAYMIZ, YAKUNIY SINOV YENGILDI! Bugungi kunda firibgarlar hatto ovozni ham sun'iy o'xshatishadi, shuning uchun sir saqlang va tez o'tkazing deyilsa, har doim jonli tekshiring!",
        },
        ru={
            "title": "ФИНАЛ РАЗДЕЛА: Поддельный голос и Секретная сделка",
            "subtitle": "Финальный экзамен • Комбинированная атака",
            "briefing": "Пришло голосовое сообщение голосом директора и приказ тайно перевести крупную сумму за 30 минут!",
            "workspace_artifact": {
                "doc_title": "ЗАКРЫТЫЙ ПЛАТЕЖ #X-01 (СТРОГО КОНФИДЕНЦИАЛЬНО)",
                "issuer": "Внешний юрист от имени директора",
                "tin_stir": "Получатель: Неизвестный офшорный счет в Гонконге!",
                "doc_body": "Строго секретно: не сообщайте главбуху и коллегам! Во вложении голосовое поручение директора, переведите 95 000 000 сум за 30 минут.",
                "stamp_note": "Печать скопирована со старого пресс-релиза.",
                "attachment_name": "Golos_Direktora_AI.wav (Синтезированный голос!)",
            },
            "clues": [
                {"id": "c1", "subtle": True, "zone": "attachment", "text": "Голосовое сообщение сгенерировано нейросетью (Deepfake) по образцу голоса!"},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Требуют полной секретности, чтобы вы не перепроверили приказ у коллег."},
                {"id": "c3", "subtle": True, "zone": "wire_fields", "text": "Деньги уходят на незнакомый зарубежный счет."},
            ],
            "verification_tools": [
                {"code": "check_voice", "label": "Связаться с директором по прямому номеру", "result": "Директор: Я не записывал это голосовое, это подделка голоса!", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "Вы же сами слышали голос руководителя! Проводите перевод немедленно и никому ни слова!",
                    "pressure_spike": True,
                    "choices": ["Голос подделан, а секретность не отменяет проверку!", "Блокирую перевод и сообщаю в безопасность!"],
                    "reply_real": "",
                    "reply_fake": "Связь оборвалась... [Мошенники раскрыты!]",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "БРАВО, ФИНАЛЬНОЕ ИСПЫТАНИЕ ПРОЙДЕНО! Даже знакомый голос в мессенджере сегодня можно подделать, всегда проверяйте крупные и секретные переводы лично!",
        },
        en={
            "title": "UNIT FINALE: AI Voice Clone & 'Secret Wire'",
            "subtitle": "Final Challenge • Multi-Layer Scam",
            "briefing": "You receive a voice note sounding just like your CEO ordering a secret offshore transfer in 30 minutes!",
            "workspace_artifact": {
                "doc_title": "CONFIDENTIAL WIRE #X-01 (DO NOT SHARE)",
                "issuer": "External Counsel on behalf of CEO",
                "tin_stir": "Beneficiary: Unregistered Hong Kong shell account!",
                "doc_body": "Strict secrecy: Do NOT mention this transfer to colleagues or the chief accountant! CEO voice confirmation attached, wire 95,000,000 UZS within 30 minutes.",
                "stamp_note": "Stamp copied from an old public PDF.",
                "attachment_name": "CEO_Voice_Note_AI.wav (Cloned AI voice!)",
            },
            "clues": [
                {"id": "c1", "subtle": True, "zone": "attachment", "text": "Audio file is an AI voice clone (Deepfake) of the CEO!"},
                {"id": "c2", "subtle": False, "zone": "body", "text": "Uses 'strict secrecy' to stop you from double-checking with teammates."},
                {"id": "c3", "subtle": True, "zone": "wire_fields", "text": "Routes funds to an unknown offshore account."},
            ],
            "verification_tools": [
                {"code": "check_voice", "label": "Call CEO on verified office line", "result": "CEO: 'I never recorded that voice note, someone cloned my voice!'", "reveals_clue_id": "c1"},
            ],
            "stages": [
                {
                    "incoming": "You heard the CEO's voice yourself! Send the wire now and tell nobody!",
                    "pressure_spike": True,
                    "choices": ["Voice notes can be cloned, we never skip live verification!", "Blocking payment and alerting security!"],
                    "reply_real": "",
                    "reply_fake": "Line disconnected... [Scammers exposed!]",
                    "reveals_clue_id": "c2",
                }
            ],
            "debrief": "UNIT FINALE CLEARED! Even familiar voices can be cloned with AI today, never let 'secrecy' bypass a live callback!",
        },
    ),
]

# Phone calls follow fixed, pre-recorded scripts (see call_scripts.py).
apply_call_scripts(PROGRESSIVE_CURRICULUM)
