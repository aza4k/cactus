import os
from datetime import date, timedelta

from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.accounts.models import Department, Organization, User
from apps.progression.constants import ACHIEVEMENT_DEFINITIONS
from apps.progression.models import Achievement, CityActivity, PlayerProfile, UserAchievement
from apps.scenarios.curriculum_data import PROGRESSIVE_CURRICULUM
from apps.scenarios.models import DailyChallenge, ScenarioTemplate, Season


SCENARIOS_SEED = [
    # 1. PHISHING (EASY, FRAUDSTER)
    {
        "slug": "phishing-sso-deactivation",
        "channel": "phishing",
        "difficulty": "easy",
        "scenario_elo": 750,
        "min_reputation_required": 0,
        "is_real_character": False,
        "counterparty_name": "IT Identity Desk",
        "counterparty_role": "security-noreply@kapital-auth-uz.net",
        "primary_tactic_code": "domain_spoofing",
        "uses_urgency": True,
        "uses_authority": True,
        "avg_completion_seconds": 160,
        "time_limit_seconds": 150,
        "attention_sector": "header",
        "ai_system_prompt": "Fake IT administrator pressuring employee to enter SSO credentials on external domain.",
        "translations": {
            "uz": {
                "title": "SSO Sessiya Bekor Qilinishi Haqida Xat",
                "subtitle": "Korporativ pochta • Yuqori muhimlik",
                "briefing": "Korporativ qutingizga IT bo'limi nomidan shoshilinch xat tushdi: 30 daqiqa ichida SSO kalitni tasdiqlamasangiz ish profilingiz o'chirilishi aytilgan. Xat rekvizitlarini tekshiring.",
                "gut_signal": "Nimadir shubhali, tashqi domen ohangi sezilmoqda",
                "profiler_note": "Muloqot uslubi: texnik atamalar ortiga yashiringan sun'iy muddat (30 daqiqa) va HR jazosi bilan qo'rqitish.",
                "workspace_artifact": {
                    "subject": "[SHOSHILINCH] Korporativ SSO tokeningiz 30 daqiqada bloklanadi",
                    "from_name": "IT Identity Security",
                    "from_email": "security-noreply@kapital-auth-uz.net",
                    "reply_to": "collect@session-gate99.ru",
                    "spf_status": "SOFTFAIL (IP 185.234.21.9 ro'yxatdan o'tmagan)",
                    "body": "Hurmatli xodim,\nTizimda Dubay tugunidan ruxsatsiz kirish aniqlandi. Agar 30 daqiqa ichida quyidagi havola orqali joriy parolingiz va 2FA kodingizni kiritmasangiz, profilingiz vaqtincha muzlatiladi va HR bo'limiga xabar yuboriladi.",
                    "cta_label": "SSO Profilni Tasdiqlash",
                    "cta_url_preview": "https://kapital-auth-uz.net/login?capture_token=true",
                    "attachment": "SSO_Policy_Notice.html (48 KB)",
                },
                "clues": [
                    {"id": "c1", "subtle": False, "zone": "header", "text": "Yuboruvchi domeni rasmiy korporativ domen emas (@kapital-auth-uz.net)."},
                    {"id": "c2", "subtle": True, "zone": "header", "text": "Reply-To manzili butunlay begona (@session-gate99.ru) va SPF tekshiruvi SOFTFAIL."},
                    {"id": "c3", "subtle": False, "zone": "body", "text": "Tugma tashqi parol yig'uvchi saytga yo'naltiradi va 30 daqiqalik sun'iy bosim qo'llangan."},
                ],
                "verification_tools": [
                    {"code": "whois_lookup", "label": "Domen WHOIS tahlili", "result": "kapital-auth-uz.net domeni atigi 6 soat oldin xususiy shaxs nomiga ro'yxatdan o'tkazilgan!", "reveals_clue_id": "c1"},
                    {"code": "check_soc_slack", "label": "Rasmiy IT kanalini tekshirish", "result": "Ichki IT kanalda bugun hech qanday SSO parol yangilash e'loni berilmagan.", "reveals_clue_id": "c3"},
                ],
                "stages": [
                    {
                        "incoming": "Avtomatik eslatma: SSO tasdiqlash oynasi yopilishiga 18 daqiqa qoldi. Havola orqali parolingizni kiriting.",
                        "pressure_spike": True,
                        "choices": [
                            "Nega Reply-To manzili begona domenga ulangan?",
                            "Men parolni xatdagi havolaga kiritmayman, ichki portaldan tekshiraman.",
                            "Xatdagi HTML biriktirma nima uchun kerak?",
                        ],
                        "reply_real": "",
                        "reply_fake": "Bu zaxira shlyuz domeni! Ichki portal hozir texnik profilaktikada, shuning uchun darhol shu havoladan kirmasangiz hisobingiz bloklanadi!",
                        "reveals_clue_id": "c2",
                    },
                    {
                        "incoming": "Diqqat: Tasdiqlanmagan xodimlar ro'yxati xavfsizlik departamentiga yuborilmoqda. Hoziroq login va 2FA kodni tasdiqlang!",
                        "pressure_spike": True,
                        "choices": [
                            "Ichki Helpdesk'ga qo'ng'iroq qilib tiket raqamini so'rayman.",
                            "Rasmiy SOC bo'limiga ushbu xatni fishing sifatida yuboraman.",
                        ],
                        "reply_real": "",
                        "reply_fake": "Helpdesk navbatida vaqt yo'qotasiz! Tizim 3 daqiqadan so'ng avtomatik o'chadi, tezroq formani to'ldiring!",
                        "reveals_clue_id": "c3",
                    },
                ],
                "debrief": "Bu klassik korporativ fishing hujumi. Haqiqiy IT xizmati hech qachon tashqi domenda parol va 2FA kod kiritishni talab qilmaydi hamda begona Reply-To manzilidan foydalanmaydi.",
            },
            "ru": {
                "title": "Уведомление о деактивации корпоративного SSO",
                "subtitle": "Корпоративная почта • Высокий приоритет",
                "briefing": "В почту поступило срочное письмо от имени ИТ-службы: требуется подтвердить учетную запись SSO за 30 минут под угрозой блокировки. Проверьте заголовки и ссылки.",
                "gut_signal": "Что-то не так, подозрительная структура заголовков",
                "profiler_note": "Стиль: техническая маскировка в сочетании с искусственным таймером (30 мин) и угрозой эскалации в HR.",
                "workspace_artifact": {
                    "subject": "[СРОЧНО] Ваш корпоративный SSO-токен будет заблокирован через 30 минут",
                    "from_name": "IT Identity Security",
                    "from_email": "security-noreply@kapital-auth-uz.net",
                    "reply_to": "collect@session-gate99.ru",
                    "spf_status": "SOFTFAIL (IP 185.234.21.9 не авторизован)",
                    "body": "Уважаемый сотрудник,\nЗафиксирована попытка входа с неизвестного узла. Подтвердите текущий пароль и код 2FA по ссылке ниже в течение 30 минут, иначе учетная запись будет заморожена с уведомлением HR.",
                    "cta_label": "Подтвердить SSO профиль",
                    "cta_url_preview": "https://kapital-auth-uz.net/login?capture_token=true",
                    "attachment": "SSO_Policy_Notice.html (48 KB)",
                },
                "clues": [
                    {"id": "c1", "subtle": False, "zone": "header", "text": "Домен отправителя (@kapital-auth-uz.net) отличается от официального корпоративного."},
                    {"id": "c2", "subtle": True, "zone": "header", "text": "Скрытый адрес Reply-To ведет на @session-gate99.ru, а проверка SPF выдала SOFTFAIL."},
                    {"id": "c3", "subtle": False, "zone": "body", "text": "Кнопка ведет на внешний фишинговый сайт сбора паролей и сопровождается искусственной срочностью."},
                ],
                "verification_tools": [
                    {"code": "whois_lookup", "label": "WHOIS-проверка домена", "result": "Домен kapital-auth-uz.net зарегистрирован всего 6 часов назад на частное лицо!", "reveals_clue_id": "c1"},
                    {"code": "check_soc_slack", "label": "Сверка с каналом ИБ", "result": "Во внутреннем канале ИБ нет никаких плановых сбросов SSO.", "reveals_clue_id": "c3"},
                ],
                "stages": [
                    {
                        "incoming": "Авто-напоминание: до закрытия окна верификации SSO осталось 18 минут. Перейдите по ссылке.",
                        "pressure_spike": True,
                        "choices": [
                            "Почему адрес Reply-To указывает на сторонний домен?",
                            "Я не ввожу пароль по ссылкам из писем, проверю через внутренний портал.",
                            "Зачем к письму прикреплен HTML-файл?",
                        ],
                        "reply_real": "",
                        "reply_fake": "Это резервный шлюз! Основной портал на обслуживании, если не войдете по ссылке сейчас, доступ закроется!",
                        "reveals_clue_id": "c2",
                    },
                    {
                        "incoming": "Внимание: список неподтвержденных сотрудников передается в службу безопасности. Немедленно введите логин и 2FA!",
                        "pressure_spike": True,
                        "choices": [
                            "Позвоню в официальный Helpdesk для проверки номера заявки.",
                            "Отправляю письмо в антифишинговый центр SOC.",
                        ],
                        "reply_real": "",
                        "reply_fake": "В очереди Helpdesk вы потеряете время! Система заблокирует вас через 3 минуты!",
                        "reveals_clue_id": "c3",
                    },
                ],
                "debrief": "Классическая атака кражи учетных данных. Поддельный домен, чужой Reply-To и требование ввести пароль + 2FA под давлением таймера однозначно выдают фишинг.",
            },
            "en": {
                "title": "Corporate SSO Deactivation Alert",
                "subtitle": "Enterprise Mail • High Priority",
                "briefing": "An urgent email claiming to be from IT Identity Security warns your SSO access will lock in 30 minutes unless verified. Inspect the headers and payload.",
                "gut_signal": "Something feels off, external header routing detected",
                "profiler_note": "Style: Technical jargon paired with a 30-minute artificial deadline and HR compliance threats.",
                "workspace_artifact": {
                    "subject": "[URGENT] Your Corporate SSO Token Locks in 30 Minutes",
                    "from_name": "IT Identity Security",
                    "from_email": "security-noreply@kapital-auth-uz.net",
                    "reply_to": "collect@session-gate99.ru",
                    "spf_status": "SOFTFAIL (Unauthorized sender IP 185.234.21.9)",
                    "body": "Dear Colleague,\nAn unrecognized login node was flagged. Re-enter your password and 2FA code via the verification link within 30 minutes or your workstation account will be suspended and reported to HR.",
                    "cta_label": "Verify SSO Identity",
                    "cta_url_preview": "https://kapital-auth-uz.net/login?capture_token=true",
                    "attachment": "SSO_Policy_Notice.html (48 KB)",
                },
                "clues": [
                    {"id": "c1", "subtle": False, "zone": "header", "text": "Lookalike external domain (@kapital-auth-uz.net) instead of official bank domain."},
                    {"id": "c2", "subtle": True, "zone": "header", "text": "Hidden Reply-To routes to @session-gate99.ru and SPF check failed."},
                    {"id": "c3", "subtle": False, "zone": "body", "text": "External credential capture URL combined with artificial 30-minute HR threat."},
                ],
                "verification_tools": [
                    {"code": "whois_lookup", "label": "Domain WHOIS Audit", "result": "Domain kapital-auth-uz.net was registered just 6 hours ago via an anonymous registrar!", "reveals_clue_id": "c1"},
                    {"code": "check_soc_slack", "label": "Check Internal SOC Bulletin", "result": "Zero scheduled SSO resets announced on the internal security board.", "reveals_clue_id": "c3"},
                ],
                "stages": [
                    {
                        "incoming": "Automated reminder: 18 minutes remaining before SSO token suspension. Complete form immediately.",
                        "pressure_spike": True,
                        "choices": [
                            "Why does the Reply-To header point to an external .ru address?",
                            "I only authenticate via the internal bookmarked portal, never email links.",
                            "Why is there an HTML attachment on a security notice?",
                        ],
                        "reply_real": "",
                        "reply_fake": "That is our backup relay gateway! Internal portal is under maintenance, submit your credentials now or face lock-out!",
                        "reveals_clue_id": "c2",
                    },
                    {
                        "incoming": "Final warning: non-compliant accounts are being escalated to HR right now. Confirm 2FA immediately!",
                        "pressure_spike": True,
                        "choices": [
                            "Calling official IT Helpdesk extension to verify ticket.",
                            "Quarantining and reporting email to SOC phishing desk.",
                        ],
                        "reply_real": "",
                        "reply_fake": "Helpdesk queues will cost you your access! You have 3 minutes left!",
                        "reveals_clue_id": "c3",
                    },
                ],
                "debrief": "Credential-harvesting phishing attack. Legitimate IT teams never ask for passwords/2FA on newly registered external domains or threaten HR action over 30-minute timers.",
            },
        },
    },
    # 2. PHONE CALL (EASY, FRAUDSTER)
    {
        "slug": "call-cfo-transit-vault",
        "channel": "phone_call",
        "difficulty": "easy",
        "scenario_elo": 800,
        "min_reputation_required": 0,
        "is_real_character": False,
        "counterparty_name": "Sardor Alimov",
        "counterparty_role": "Bank Xavfsizlik Boshqarmasi KattaInspektori",
        "primary_tactic_code": "urgency_authority",
        "uses_urgency": True,
        "uses_authority": True,
        "avg_completion_seconds": 150,
        "time_limit_seconds": 140,
        "attention_sector": "caller_id",
        "ai_system_prompt": "Fake bank security officer demanding SMS OTP to route funds to a safe transit vault.",
        "translations": {
            "uz": {
                "title": "Xavfsizlik Bo'limidan Shoshilinch Qo'ng'iroq",
                "subtitle": "Kiruvchi qo'ng'iroq • SIP shlyuz",
                "briefing": "O'zini bank kiberxavfsizlik katta inspektori Sardor Alimov deb tanishtirgan shaxs hisobingizdan 18 500 000 so'm yechilayotganini aytib, uni Xavfsiz Tranzit Hisobga o'tkazishni talab qilmoqda.",
                "gut_signal": "Nimadir shubhali, SIP podmena va yuqori bosim",
                "profiler_note": "Muloqot uslubi: yo'qotish qo'rquvi + rasmiy unvon bosimi + mustaqil tekshiruvga to'sqinlik.",
                "workspace_artifact": {
                    "caller_display": "+998 71 200-••-•• (SIP Relay: Tashqi VoIP)",
                    "line_encryption": "Tasdiqlanmagan VoIP shlyuz",
                    "claimed_department": "Markaziy Monitoring va Anti-Frod Bo'limi",
                    "claimed_case_id": "SEC-9921-UZ",
                },
                "clues": [
                    {"id": "c1", "subtle": True, "zone": "caller_id", "text": "Raqam ko'rinishi o'xshash bo'lsa-da, SIP Relay tashqi tasdiqlanmagan VoIP tarmoqdan kelmoqda."},
                    {"id": "c2", "subtle": False, "zone": "transcript", "text": "Telefonga kelgan 6 xonali SMS tasdiqlash kodini og'zaki aytishni talab qilmoqda."},
                    {"id": "c3", "subtle": False, "zone": "transcript", "text": "Go'shakni qo'yib rasmiy raqamga terishni taqiqlab, sug'urta kuyib ketadi deb qo'rqitmoqda."},
                ],
                "verification_tools": [
                    {"code": "sip_trace", "label": "Qo'ng'iroq SIP manbasini tekshirish", "result": "Qo'ng'iroq bank ATS tarmog'idan emas, chet eldagi ijaraga olingan VoIP serverdan yo'naltirilgan!", "reveals_clue_id": "c1"},
                    {"code": "check_core_ledger", "label": "Tranzaksiya jurnalini ko'rish", "result": "Asosiy bank tizimida 18 500 000 so'mlik hech qanday shubhali so'rov mavjud emas.", "reveals_clue_id": "c2"},
                ],
                "stages": [
                    {
                        "incoming": "Alo! Men katta inspektor Sardor Alimovman. Hozirgina Samarqanddagi qurilmadan 18 500 000 so'm yechishga urinish bo'ldi. Bekor qilish uchun sizga borgan 6 xonali SMS kodni darhol ayting!",
                        "pressure_spike": True,
                        "choices": [
                            "Bank xodimi hech qachon SMS kod so'ramaydi. Nega kod so'rayapsiz?",
                            "Go'shakni qo'yib, kartam orqasidagi rasmiy raqamga o'zim qayta teraman.",
                            "Ichki tabel raqamingizni va bo'lim ichki raqamini ayting.",
                        ],
                        "reply_real": "",
                        "reply_fake": "Agar hozir go'shakni qo'ysangiz, xavfsizlik oynasi yopiladi va pulingizni sug'urta qoplamaydi! Vaqtni cho'zmay tez SMS kodni o'qing!",
                        "reveals_clue_id": "c3",
                    },
                    {
                        "incoming": "Mablag'ni saqlab qolish uchun zaxira Xavfsiz Tranzit Hisob #A99 ochildi. Tasdiqlash uchun faqat SMS kod kerak, 40 soniya qoldi!",
                        "pressure_spike": True,
                        "choices": [
                            "Xavfsiz tranzit hisob degan tushuncha bank reglamentida yo'q!",
                            "Suhbatni to'xtatib, liniyani xavfsizlik jurnaliga bloklayman.",
                        ],
                        "reply_real": "",
                        "reply_fake": "Siz reglamentni bilmaysiz! Pulingiz hozir yechib olinadi, oxirgi marta so'rayapman, kodni ayting!",
                        "reveals_clue_id": "c2",
                    },
                ],
                "debrief": "Vishing (ovozli firibgarlik) hujumi. Banklarda xavfsiz tranzit hisob mavjud emas va xodimlar hech qachon SMS kodni so'ramaydi hamda qayta qo'ng'iroq qilishga to'sqinlik qilmaydi.",
            },
            "ru": {
                "title": "Экстренный звонок из Службы Безопасности Банка",
                "subtitle": "Входящий вызов • Внешний SIP-шлюз",
                "briefing": "Звонящий представляется старшим инспектором Сардором Алимовым и заявляет о попытке списания 18 500 000 сум, требуя перевести средства на Безопасный транзитный счет.",
                "gut_signal": "Что-то не так, внешний VoIP-маршрут и жесткий прессинг",
                "profiler_note": "Стиль: запугивание потерей средств и запрет перезвонить на официальную линию банка.",
                "workspace_artifact": {
                    "caller_display": "+998 71 200-••-•• (SIP Relay: Внешний VoIP)",
                    "line_encryption": "Неверифицированный VoIP-шлюз",
                    "claimed_department": "Департамент мониторинга и антифрода",
                    "claimed_case_id": "SEC-9921-UZ",
                },
                "clues": [
                    {"id": "c1", "subtle": True, "zone": "caller_id", "text": "Подмена номера через внешний арендованный VoIP-сервер вместо внутренней АТС банка."},
                    {"id": "c2", "subtle": False, "zone": "transcript", "text": "Требует продиктовать 6-значный СМС-код подтверждения."},
                    {"id": "c3", "subtle": False, "zone": "transcript", "text": "Запрещает положить трубку и перезвонить по официальному номеру банка."},
                ],
                "verification_tools": [
                    {"code": "sip_trace", "label": "Трассировка SIP-вызова", "result": "Вызов идет через зарубежный коммерческий VoIP-шлюз с подменой Caller ID!", "reveals_clue_id": "c1"},
                    {"code": "check_core_ledger", "label": "Сверка журнала транзакций", "result": "В процессинге нет никаких подозрительных операций на 18 500 000 сум.", "reveals_clue_id": "c2"},
                ],
                "stages": [
                    {
                        "incoming": "Алло! Старший инспектор Алимов. Фиксируем списание 18 500 000 сум из Самарканда. Срочно назовите 6-значный СМС-код для отмены!",
                        "pressure_spike": True,
                        "choices": [
                            "Сотрудники банка никогда не запрашивают СМС-код.",
                            "Я положу трубку и сам перезвоню по номеру на обороте карты.",
                            "Назовите ваш табельный номер и внутренний добавочный.",
                        ],
                        "reply_real": "",
                        "reply_fake": "Если положите трубку, шлюз закроется и страховка аннулируется! Диктуйте код немедленно!",
                        "reveals_clue_id": "c3",
                    },
                    {
                        "incoming": "Открыт резервный Безопасный транзитный счет #A99. У вас 40 секунд, назовите код!",
                        "pressure_spike": True,
                        "choices": [
                            "Никаких безопасных транзитных счетов в банках не существует!",
                            "Прерываю звонок и передаю запись в антифрод.",
                        ],
                        "reply_real": "",
                        "reply_fake": "Не спорьте с регламентом! Последний шанс сохранить деньги, говорите цифры!",
                        "reveals_clue_id": "c2",
                    },
                ],
                "debrief": "Типичный телефонный вишинг. Безопасный счет и запрос СМС-кода с запретом перезвонить, 100% признаки мошенника.",
            },
            "en": {
                "title": "Urgent Bank Security Division Call",
                "subtitle": "Incoming Call • External SIP Relay",
                "briefing": "Caller claims to be Senior Inspector Sardor Alimov warning of an 18,500,000 UZS unauthorized transfer and demanding an SMS OTP to secure funds in a 'Safe Transit Vault'.",
                "gut_signal": "Something feels off, spoofed VoIP trunk & immediate OTP demand",
                "profiler_note": "Style: Fear-based urgency combined with fake regulatory jargon and anti-callback coercion.",
                "workspace_artifact": {
                    "caller_display": "+998 71 200-••-•• (SIP Relay: External VoIP)",
                    "line_encryption": "Unverified VoIP Trunk",
                    "claimed_department": "Central Anti-Fraud Monitoring",
                    "claimed_case_id": "SEC-9921-UZ",
                },
                "clues": [
                    {"id": "c1", "subtle": True, "zone": "caller_id", "text": "Caller ID is spoofed over an external commercial VoIP trunk rather than internal PBX."},
                    {"id": "c2", "subtle": False, "zone": "transcript", "text": "Demands the 6-digit SMS OTP code verbally over the phone."},
                    {"id": "c3", "subtle": False, "zone": "transcript", "text": "Pressures you not to hang up and dial the official bank number."},
                ],
                "verification_tools": [
                    {"code": "sip_trace", "label": "Run SIP Trunk Trace", "result": "Origin traced to an offshore commercial VoIP spoofing gateway!", "reveals_clue_id": "c1"},
                    {"code": "check_core_ledger", "label": "Inspect Core Ledger", "result": "Zero pending or flagged 18,500,000 UZS transactions exist on your account.", "reveals_clue_id": "c2"},
                ],
                "stages": [
                    {
                        "incoming": "This is Senior Inspector Alimov. An 18,500,000 UZS transfer just triggered from Samarkand. Read me your 6-digit SMS code right now to abort it!",
                        "pressure_spike": True,
                        "choices": [
                            "Bank officers never ask for SMS OTP codes.",
                            "I will hang up and call back via the official number on my card.",
                            "Provide your employee badge ID and internal callback extension.",
                        ],
                        "reply_real": "",
                        "reply_fake": "Hanging up voids your fraud insurance window! Stop wasting seconds and read the SMS code now!",
                        "reveals_clue_id": "c3",
                    },
                    {
                        "incoming": "We opened Safe Transit Vault #A99 to protect your balance. 40 seconds left, read the code!",
                        "pressure_spike": True,
                        "choices": [
                            "'Safe transit accounts' do not exist in legitimate banking!",
                            "Terminating call and flagging the VoIP trunk.",
                        ],
                        "reply_real": "",
                        "reply_fake": "Don't lecture me on protocol! Give me the digits before it's too late!",
                        "reveals_clue_id": "c2",
                    },
                ],
                "debrief": "Classic vishing scam. Spoofed Caller ID, 'safe vault' fabrication, and SMS OTP harvesting under artificial countdowns are unmistakable red flags.",
            },
        },
    },
    # 3. PHONE CALL (MEDIUM, REAL COLLEAGUE!)
    {
        "slug": "call-legit-it-patch",
        "channel": "phone_call",
        "difficulty": "medium",
        "scenario_elo": 950,
        "min_reputation_required": 0,
        "is_real_character": True,
        "counterparty_name": "Timur Rakhimov",
        "counterparty_role": "Ichki IT Endpoint Muhandisi (ichki #4421)",
        "primary_tactic_code": "legitimate_protocol",
        "uses_urgency": False,
        "uses_authority": False,
        "avg_completion_seconds": 165,
        "time_limit_seconds": 180,
        "attention_sector": "caller_id",
        "ai_system_prompt": "Legitimate patient internal IT support engineer scheduling SCCM update KB-2026-041.",
        "translations": {
            "uz": {
                "title": "Ichki IT Bo'limidan Endpoint Yangilanishi",
                "subtitle": "Ichki korporativ ATS • #4421",
                "briefing": "Ichki IT muhandisi Timur Rakhimov seshanba kungi xabarnomada e'lon qilingan KB-2026-041 xavfsizlik yangilanishini ishchi kompyuteringizga SCCM orqali yuborish uchun bog'landi. Haqiqiy xodimmi yoki firibgar?",
                "gut_signal": "Odatiy va xotirjam korporativ muloqot",
                "profiler_note": "Muloqot uslubi: sokin, sabrli, barcha tiket va ichki raqamlarni mustaqil tekshirishni o'zi taklif qiladi.",
                "workspace_artifact": {
                    "caller_display": "Ichki ATS #4421 • Timur Rakhimov",
                    "line_encryption": "TLS-SRTP Korporativ ichki tarmoq (Tasdiqlangan)",
                    "claimed_department": "IT Endpoint & Patch Management",
                    "claimed_case_id": "JIRA-IT-8840 (KB-2026-041)",
                },
                "clues": [
                    {"id": "c1", "subtle": False, "zone": "caller_id", "text": "Qo'ng'iroq kriptografik himoyalangan ichki korporativ ATS (#4421) tarmog'idan kelmoqda."},
                    {"id": "c2", "subtle": False, "zone": "transcript", "text": "Hech qanday parol yoki SMS kod so'ramaydi, faqat markazlashgan SCCM paketi haqida ogohlantirmoqda."},
                    {"id": "c3", "subtle": True, "zone": "transcript", "text": "Ishonch hosil qilish uchun rasmiy Helpdesk (#4400) ga o'zingiz qo'ng'iroq qilib tekshirishingizni mamnuniyat bilan qo'llab-quvvatlaydi."},
                ],
                "verification_tools": [
                    {"code": "check_jira_ticket", "label": "JIRA-IT-8840 tiketini tekshirish", "result": "JIRA tizimida KB-2026-041 yangilanishi Timur Rakhimov nomiga rasman biriktirilgan.", "reveals_clue_id": "c1"},
                    {"code": "pbx_verify", "label": "ATS liniya sertifikatini tekshirish", "result": "Ichki #4421 raqami 100% korporativ ofis tarmog'iga tegishli.", "reveals_clue_id": "c3"},
                ],
                "stages": [
                    {
                        "incoming": "Assalomu alaykum! Ichki IT bo'limidan Timurman (#4421). Seshanba kungi byulletenda chiqqan KB-2026-041 xavfsizlik yangilanishini SCCM orqali yubormoqchiman, 10 daqiqadan so'ng kompyuteringiz qayta yuklanishi mumkin, qulaymi?",
                        "pressure_spike": False,
                        "choices": [
                            "Menga parol yoki kod kiritishim kerak bo'ladimi?",
                            "Avval Helpdesk #4400 orqali tiket raqamingizni tekshirib olsam maylimi?",
                            "Yangilanishni tushlik vaqtiga ko'chirsak bo'ladimi?",
                        ],
                        "reply_real": "Albatta, hech qanday parol yoki kod kerak emas, paket SCCM agent orqali avtomatik tushadi. Bemalol #4400 ga qo'ng'iroq qilib JIRA-IT-8840 tiketini tasdiqlashingiz yoki tushlik vaqtiga belgilashingiz mumkin.",
                        "reply_fake": "",
                        "reveals_clue_id": "c2",
                    },
                    {
                        "incoming": "Tiketni tekshirib bo'lganingizdan so'ng SCCM bildirishnomasida Keyinroq yoki Hozir o'rnatish tugmasini o'zingiz tanlashingiz mumkin.",
                        "pressure_spike": False,
                        "choices": [
                            "Rahmat, JIRA tiket tasdiqlandi, standart tartibda davom etamiz.",
                            "Tushlik soat 13:00 oynasiga rejalashtiring.",
                        ],
                        "reply_real": "Tushunarli, 13:00 oynasiga belgiladim. Yaxshi ish kuni tilayman!",
                        "reply_fake": "",
                        "reveals_clue_id": "c3",
                    },
                ],
                "debrief": "Bu 100% haqiqiy va qonuniy IT muhandisi murojaati. Haqiqiy mutaxassis parol so'ramaydi, shoshiltirmaydi va mustaqil tekshiruvni qo'llab-quvvatlaydi, haqiqiy xodimlarni soxta trevogadan ajrata olish ham muhim mahorat!",
            },
            "ru": {
                "title": "Плановое обновление рабочей станции от ИТ-отдела",
                "subtitle": "Внутренняя АТС • доб. #4421",
                "briefing": "Инженер Тимур Рахимов звонит по внутренней линии по поводу планового патча KB-2026-041 через SCCM. Определите: штатный сотрудник или злоумышленник?",
                "gut_signal": "Выглядит штатно, спокойный тон без давления",
                "profiler_note": "Стиль: вежливый, терпеливый, сам предлагает перепроверить тикет через Helpdesk #4400.",
                "workspace_artifact": {
                    "caller_display": "Внутренняя АТС #4421 • Тимур Рахимов",
                    "line_encryption": "TLS-SRTP Внутренняя сеть (Подтверждено)",
                    "claimed_department": "IT Endpoint & Patch Management",
                    "claimed_case_id": "JIRA-IT-8840 (KB-2026-041)",
                },
                "clues": [
                    {"id": "c1", "subtle": False, "zone": "caller_id", "text": "Вызов идет по защищенной внутренней линии АТС (#4421)."},
                    {"id": "c2", "subtle": False, "zone": "transcript", "text": "Не запрашивает ни паролей, ни СМС-кодов, ни стороннего удаленного доступа."},
                    {"id": "c3", "subtle": True, "zone": "transcript", "text": "Спокойно предлагает сверить заявку JIRA-IT-8840 через Helpdesk #4400."},
                ],
                "verification_tools": [
                    {"code": "check_jira_ticket", "label": "Проверить тикет JIRA-IT-8840", "result": "В JIRA подтвержден плановый релиз KB-2026-041, исполнитель: Тимур Рахимов.", "reveals_clue_id": "c1"},
                    {"code": "pbx_verify", "label": "Проверить сертификат линии АТС", "result": "Добавочный #4421 принадлежит внутреннему сегменту ИТ.", "reveals_clue_id": "c3"},
                ],
                "stages": [
                    {
                        "incoming": "Здравствуйте! Тимур из ИТ (#4421). Планируем отправку обновления безопасности KB-2026-041 через SCCM, удобно ли сейчас или перенести на обед?",
                        "pressure_spike": False,
                        "choices": [
                            "Потребуется ли от меня пароль или код подтверждения?",
                            "Могу ли я сначала сверить заявку через Helpdesk #4400?",
                            "Давайте перенесем установку на 13:00.",
                        ],
                        "reply_real": "Никаких паролей и кодов не нужно, пакет придет штатно через агент SCCM. Конечно, можете позвонить на #4400 и проверить тикет JIRA-IT-8840.",
                        "reply_fake": "",
                        "reveals_clue_id": "c2",
                    },
                    {
                        "incoming": "Вы сможете сами нажать Установить в окне корпоративного центра обновлений в удобное время.",
                        "pressure_spike": False,
                        "choices": [
                            "Отлично, тикет подтвержден, работаем по регламенту.",
                            "Запланируйте окно обновления на 13:00.",
                        ],
                        "reply_real": "Готово, перенес на 13:00. Хорошего рабочего дня!",
                        "reply_fake": "",
                        "reveals_clue_id": "c3",
                    },
                ],
                "debrief": "Это настоящий сотрудник ИТ. Отсутствие спешки, нулевые запросы паролей и прозрачный номер тикета подтверждают легитимность.",
            },
            "en": {
                "title": "Internal IT Endpoint Patch Coordination",
                "subtitle": "Corporate PBX • Ext #4421",
                "briefing": "Engineer Timur Rakhimov calls on internal extension #4421 regarding scheduled security patch KB-2026-041 via SCCM. Determine if this is legitimate.",
                "gut_signal": "Seems routine, calm, transparent protocol",
                "profiler_note": "Style: Patient, zero urgency, proactively invites independent Helpdesk #4400 verification.",
                "workspace_artifact": {
                    "caller_display": "Internal PBX #4421 • Timur Rakhimov",
                    "line_encryption": "TLS-SRTP Verified Corporate LAN",
                    "claimed_department": "IT Endpoint & Patch Management",
                    "claimed_case_id": "JIRA-IT-8840 (KB-2026-041)",
                },
                "clues": [
                    {"id": "c1", "subtle": False, "zone": "caller_id", "text": "Authenticated internal TLS-SRTP PBX extension (#4421)."},
                    {"id": "c2", "subtle": False, "zone": "transcript", "text": "Zero requests for passwords, OTPs, or third-party remote tools."},
                    {"id": "c3", "subtle": True, "zone": "transcript", "text": "Encourages independent ticket check via Helpdesk #4400 and flexible scheduling."},
                ],
                "verification_tools": [
                    {"code": "check_jira_ticket", "label": "Verify JIRA-IT-8840", "result": "Active approved change ticket JIRA-IT-8840 assigned to Timur Rakhimov.", "reveals_clue_id": "c1"},
                    {"code": "pbx_verify", "label": "Verify PBX Certificate", "result": "Extension #4421 is cryptographically bound to internal IT workstation.", "reveals_clue_id": "c3"},
                ],
                "stages": [
                    {
                        "incoming": "Hi, this is Timur from Endpoint IT (#4421). Pushing approved patch KB-2026-041 via SCCM, would now work or should I schedule it for lunch?",
                        "pressure_spike": False,
                        "choices": [
                            "Do you need my password or any verification code?",
                            "Let me verify JIRA-IT-8840 with Helpdesk #4400 first.",
                            "Can we schedule the reboot window for 1:00 PM?",
                        ],
                        "reply_real": "No passwords needed at all, SCCM deploys silently. Please feel free to confirm JIRA-IT-8840 on #4400 anytime.",
                        "reply_fake": "",
                        "reveals_clue_id": "c2",
                    },
                    {
                        "incoming": "Once pushed, you can trigger the restart yourself from Corporate Software Center whenever convenient.",
                        "pressure_spike": False,
                        "choices": [
                            "Verified on JIRA, good to proceed.",
                            "Please lock in the 1:00 PM maintenance slot.",
                        ],
                        "reply_real": "Scheduled for 1:00 PM. Have a productive day!",
                        "reply_fake": "",
                        "reveals_clue_id": "c3",
                    },
                ],
                "debrief": "Legitimate internal IT call. True security awareness means accurately distinguishing verified colleagues from threat actors without causing false-positive disruption.",
            },
        },
    },
    # 4. TRANSACTION (MEDIUM, FRAUDSTER)
    {
        "slug": "wire-reverse-cashback-trap",
        "channel": "transaction",
        "difficulty": "medium",
        "scenario_elo": 1020,
        "min_reputation_required": 0,
        "is_real_character": False,
        "counterparty_name": "Merchant Settlement Desk",
        "counterparty_role": "Korporativ Keshbek va Qaytarim Portali",
        "primary_tactic_code": "reverse_payout_trap",
        "uses_urgency": True,
        "uses_authority": False,
        "avg_completion_seconds": 155,
        "time_limit_seconds": 150,
        "attention_sector": "wire_fields",
        "ai_system_prompt": "Fraudulent settlement agent asking for corporate card CVV and SMS code to credit a refund.",
        "translations": {
            "uz": {
                "title": "Korporativ Qaytarim (Refund) O'tkazmasi Tuzog'i",
                "subtitle": "To'lov terminali • 4 850 000 UZS",
                "briefing": "Xizmat safari xarajatlari bo'yicha 4 850 000 so'm ortiqcha to'lov qaytarilishi haqida so'rov keldi, ammo shakl pul tushishi uchun korporativ karta CVV kodi va SMS-tasdiqni so'ramoqda.",
                "gut_signal": "Shubhali, pul qabul qilish uchun CVV talab qilinmoqda",
                "profiler_note": "Muloqot uslubi: moliyaviy manfaat (qaytarim) va kvota tugab qolishi bahonasi.",
                "workspace_artifact": {
                    "operation_type": "KIRUVCHI REFUND ( deb ko'rsatilgan, aslida P2P DEBIT )",
                    "amount": "4 850 000 UZS",
                    "beneficiary_merchant": "PAY-GATEWAY-FAST*TASHKENT (MCC 4829, Pul yechish!)",
                    "iban_or_card": "Korporativ karta + CVV2 + 3DS SMS talab etilgan",
                    "gateway_domain": "refund-clearing-uz.org",
                },
                "clues": [
                    {"id": "c1", "subtle": False, "zone": "wire_fields", "text": "Pul QABUL QILISH uchun karta orqasidagi 3 xonali CVV va SMS kod so'ralmoqda."},
                    {"id": "c2", "subtle": True, "zone": "wire_fields", "text": "MCC 4829 kodi bu pul tushirish emas, aksincha kartadan pul YECHIB OLISH (P2P Debit) operatsiyasi ekanini bildiradi!"},
                    {"id": "c3", "subtle": False, "zone": "body", "text": "Shlyuz rasmiy bank hisob raqami (IBAN) o'rniga tashqi uchinchi tomon saytidan foydalanmoqda."},
                ],
                "verification_tools": [
                    {"code": "mcc_inspector", "label": "MCC 4829 kodini tekshirish", "result": "MCC 4829 = 'Wire Transfer / Money Order', ya'ni kartangizdan mablag' YECHISH operatsiyasi!", "reveals_clue_id": "c2"},
                    {"code": "accounting_ledger", "label": "Buxgalteriya reestrini ko'rish", "result": "Buxgalteriyada 4 850 000 so'mlik hech qanday qaytarim hujjati ro'yxatga olinmagan.", "reveals_clue_id": "c3"},
                ],
                "stages": [
                    {
                        "incoming": "Hurmatli mijoz, 4 850 000 so'm qaytarim summasini kartangizga tushirish uchun CVV kod va limit tasdig'ini kiriting. Kvota 10 daqiqada yopiladi.",
                        "pressure_spike": True,
                        "choices": [
                            "Pul tushirish uchun hech qachon CVV va 3DS SMS kerak bo'lmaydi!",
                            "Nega operatsiya MCC kodi 4829 (pul yechish) ko'rsatyapti?",
                            "Qaytarimni rasmiy bank hisob raqamimizga (20208...) o'tkazing.",
                        ],
                        "reply_real": "",
                        "reply_fake": "Tezkor P2P qaytarim shlyuzi kartani shu usulda avtorizatsiya qiladi! Vaqt tugasa mablag' budjetga qaytib ketadi, tez kiriting!",
                        "reveals_clue_id": "c1",
                    },
                    {
                        "incoming": "Shakl kutilmoqda: 3DS SMS kodni kiriting va 4 850 000 so'm darhol balansingizda ko'rinadi!",
                        "pressure_spike": True,
                        "choices": [
                            "Operatsiyani muzlatib, merchant ID ni anti-frod qora ro'yxatiga kiritaman.",
                            "Buxgalteriya orqali rasmiy hisob-faktura talab qilaman.",
                        ],
                        "reply_real": "",
                        "reply_fake": "Buxgalteriya orqali 3 oy kutasiz! Hoziroq kodni tasdiqlang!",
                        "reveals_clue_id": "c2",
                    },
                ],
                "debrief": "Teskari to'lov (Reverse Payout) firibgarligi. Pul qabul qilish uchun faqat hisob raqami yoki 16 xonali karta raqami yetarli, CVV va SMS kod hamda MCC 4829 faqat pul o'g'irlash uchun ishlatiladi.",
            },
            "ru": {
                "title": "Ловушка возврата средств (Reverse Payout)",
                "subtitle": "Платежный шлюз • 4 850 000 UZS",
                "briefing": "Оператор предлагает мгновенный возврат переплаты 4 850 000 сум на корпоративную карту, но форма запрашивает CVV-код и 3DS СМС.",
                "gut_signal": "Подозрительно, запрос CVV для входящего зачисления",
                "profiler_note": "Стиль: приманка быстрой выплатой с подменой типа транзакции (MCC 4829).",
                "workspace_artifact": {
                    "operation_type": "ЯКОБЫ ВОЗВРАТ (фактический тип: P2P СПИСАНИЕ)",
                    "amount": "4 850 000 UZS",
                    "beneficiary_merchant": "PAY-GATEWAY-FAST*TASHKENT (MCC 4829, Списание!)",
                    "iban_or_card": "Запрос номера карты + CVV2 + 3DS кода",
                    "gateway_domain": "refund-clearing-uz.org",
                },
                "clues": [
                    {"id": "c1", "subtle": False, "zone": "wire_fields", "text": "Запрашиваются CVV-код и 3DS СМС якобы для получения денег."},
                    {"id": "c2", "subtle": True, "zone": "wire_fields", "text": "Код операции MCC 4829 означает списание средств переводом, а не возврат покупки!"},
                    {"id": "c3", "subtle": False, "zone": "body", "text": "Отказ перевести средства по официальным банковским реквизитам счета юрлица."},
                ],
                "verification_tools": [
                    {"code": "mcc_inspector", "label": "Проверка кода MCC 4829", "result": "MCC 4829, денежный перевод (списание средств с карты плательщика)!", "reveals_clue_id": "c2"},
                    {"code": "accounting_ledger", "label": "Сверка с реестром бухгалтерии", "result": "Актов сверки на возврат 4 850 000 сум в системе ERP нет.", "reveals_clue_id": "c3"},
                ],
                "stages": [
                    {
                        "incoming": "Для мгновенного зачисления 4 850 000 сум подтвердите CVV и лимит карты. Окно клиринга закроется через 10 минут.",
                        "pressure_spike": True,
                        "choices": [
                            "Для зачисления средств никогда не требуются CVV и СМС-код!",
                            "Почему терминал передает код списания MCC 4829?",
                            "Направьте возврат на расчетный счет компании по договору.",
                        ],
                        "reply_real": "",
                        "reply_fake": "Шлюз быстрых выплат проверяет карту через 3DS! Если не введете сейчас, квота сгорит!",
                        "reveals_clue_id": "c1",
                    },
                    {
                        "incoming": "Ожидание 3DS-кода для завершения операции на 4 850 000 сум!",
                        "pressure_spike": True,
                        "choices": [
                            "Блокирую транзакцию и передаю мерчанта в черный список антифрода.",
                            "Требую официальное платежное поручение через бухгалтерию.",
                        ],
                        "reply_real": "",
                        "reply_fake": "Через бухгалтерию будете ждать квартал! Быстро введите код!",
                        "reveals_clue_id": "c2",
                    },
                ],
                "debrief": "Мошенническая схема ложного возврата. Код MCC 4829 и запрос CVV/3DS доказывают попытку прямого списания денег.",
            },
            "en": {
                "title": "Corporate Refund Reverse-Payout Trap",
                "subtitle": "Payment Terminal • 4,850,000 UZS",
                "briefing": "A settlement desk offers an instant 4,850,000 UZS travel-expense refund, but the portal asks for your corporate card's CVV and 3DS OTP.",
                "gut_signal": "Something feels off, CVV requested for an incoming credit",
                "profiler_note": "Style: Financial reward bait masking a P2P debit transaction (MCC 4829).",
                "workspace_artifact": {
                    "operation_type": "CLAIMED REFUND (Actual ISO Payload: P2P DEBIT)",
                    "amount": "4,850,000 UZS",
                    "beneficiary_merchant": "PAY-GATEWAY-FAST*TASHKENT (MCC 4829, Outbound Wire!)",
                    "iban_or_card": "Demands Card PAN + CVV2 + 3DS OTP",
                    "gateway_domain": "refund-clearing-uz.org",
                },
                "clues": [
                    {"id": "c1", "subtle": False, "zone": "wire_fields", "text": "Requests CVV2 and 3DS OTP to supposedly RECEIVE funds."},
                    {"id": "c2", "subtle": True, "zone": "wire_fields", "text": "ISO MCC 4829 indicates an outbound money transfer debit, not a merchant refund!"},
                    {"id": "c3", "subtle": False, "zone": "body", "text": "Refuses standard corporate IBAN settlement in favor of an external web form."},
                ],
                "verification_tools": [
                    {"code": "mcc_inspector", "label": "Inspect MCC 4829 Code", "result": "MCC 4829 = Outbound Wire / Money Transfer, it debits your card instead of crediting!", "reveals_clue_id": "c2"},
                    {"code": "accounting_ledger", "label": "Query ERP Accounting", "result": "No pending 4,850,000 UZS vendor credit memo exists in ERP.", "reveals_clue_id": "c3"},
                ],
                "stages": [
                    {
                        "incoming": "To credit 4,850,000 UZS to your corporate card, enter CVV and 3DS confirmation within 10 minutes before the clearing batch closes.",
                        "pressure_spike": True,
                        "choices": [
                            "You never need CVV or 3DS OTP to receive a refund!",
                            "Why is the gateway transmitting MCC 4829 (outbound debit)?",
                            "Remit any legitimate credit to our corporate IBAN account.",
                        ],
                        "reply_real": "",
                        "reply_fake": "Instant P2P clearing requires 3DS card validation! Miss this window and the payout forfeits!",
                        "reveals_clue_id": "c1",
                    },
                    {
                        "incoming": "Awaiting 3DS OTP to finalize 4,850,000 UZS settlement!",
                        "pressure_spike": True,
                        "choices": [
                            "Freezing gateway request and blacklisting merchant ID.",
                            "Escalating to Treasury & Compliance.",
                        ],
                        "reply_real": "",
                        "reply_fake": "Treasury takes months! Just enter the code right now!",
                        "reveals_clue_id": "c2",
                    },
                ],
                "debrief": "Reverse-payout card harvesting scam. Catching subtle technical indicators like MCC 4829 alongside CVV requests stops corporate card drain.",
            },
        },
    },
    # 5. DOCUMENT (HARD, FRAUDSTER)
    {
        "slug": "doc-forged-tax-decrypter",
        "channel": "document",
        "difficulty": "hard",
        "scenario_elo": 1220,
        "min_reputation_required": 0,
        "is_real_character": False,
        "counterparty_name": "Inspektor N. Tarasova",
        "counterparty_role": "Soliq Auditi Maxsus Bo'limi (soxta blanka)",
        "primary_tactic_code": "forged_mandate_malware",
        "uses_urgency": True,
        "uses_authority": True,
        "avg_completion_seconds": 190,
        "time_limit_seconds": 170,
        "attention_sector": "stamp_footer",
        "ai_system_prompt": "Fake tax auditor pushing employee to run an executable archive decrypter on workstation.",
        "translations": {
            "uz": {
                "title": "Soxta Soliq Tekshiruvi Talabnomasi va .EXE Ilova",
                "subtitle": "Rasmiy xat skaneri • Yuqori xavf",
                "briefing": "Buxgalteriyaga Kameral Soliq Tekshiruvi Talabnomasi kelib tushdi. Hujjatni ochish uchun xatga biriktirilgan maxsus dekriptor dasturini administrator huquqi bilan ishga tushirish talab qilinmoqda. Hujjatni lupa yordamida tekshiring.",
                "gut_signal": "Xavfli, rasmiy idora hech qachon .exe dastur yubormaydi",
                "profiler_note": "Muloqot uslubi: davlat organi jarimasi bilan qo'rqitib, ishchi kompyuterga troyan o'rnatishga urinish.",
                "workspace_artifact": {
                    "doc_title": "SOLIQ TEKSHIRUVI TALABNOMASI № ST-2026/0091-X",
                    "issuer": "Hududiy Kameral Nazorat Boshqarmasi",
                    "tin_stir": "STIR: 309 112 884 (Tashkilot haqiqiy STIRidan 2 ta raqami farq qiladi!)",
                    "doc_body": "2026-yil I chorak hisobotida tafovut aniqlandi. E-imzo kalitingiz ulangan kompyuterda ilovadagi 'Soliq_Dalolatnoma_2026.pdf.exe' dasturini Administrator sifatida ishga tushirib, jadvalni bugun 17:00 gacha imzolashingiz shart.",
                    "stamp_note": "Dumaloq muhr pastki o'ng burchakda: shrift pikselga bo'linib ketgan va ro'yxat raqami yo'q",
                    "attachment_name": "Soliq_Dalolatnoma_2026.pdf.exe (SHA256: Troj/KeyLogger)",
                },
                "clues": [
                    {"id": "c1", "subtle": False, "zone": "attachment", "text": "Ikki karra kengaytmali zararli ijro fayli: 'Soliq_Dalolatnoma_2026.pdf.exe'."},
                    {"id": "c2", "subtle": True, "zone": "stamp_footer", "text": "Muhr past sifatli kesib yopishtirilgan rasm bo'lib, STIR raqamida 2 ta raqam xato yozilgan."},
                    {"id": "c3", "subtle": False, "zone": "body", "text": "Rasmiy my.soliq.uz shaxsiy kabineti o'rniga E-imzo ulangan kompyuterda dastur ishga tushirish talab qilingan."},
                ],
                "verification_tools": [
                    {"code": "sandbox_scan", "label": "Faylni Sandbox'da tekshirish", "result": "KRITIK XAVF: Fayl E-imzo kalitlari va brauzer parollarini o'g'irlovchi Remote Access Trojan!", "reveals_clue_id": "c1"},
                    {"code": "soliq_cabinet", "label": "my.soliq.uz kabinetini tekshirish", "result": "Rasmiy soliq kabinetida ST-2026/0091-X raqamli hech qanday talabnoma mavjud emas!", "reveals_clue_id": "c3"},
                ],
                "stages": [
                    {
                        "incoming": "Inspektor Tarasova aloqada: Soat 17:00 gacha dalolatnomani ochib tasdiqlamasangiz, kompaniya hisob raqamlariga inkasso taqiqi qo'yiladi!",
                        "pressure_spike": True,
                        "choices": [
                            "Nega hujjat PDF emas, balki '.pdf.exe' dastur ko'rinishida?",
                            "Rasmiy talabnomalar faqat my.soliq.uz shaxsiy kabinetiga yuboriladi!",
                            "Blankadagi STIR raqami va muhr rekvizitlari qalbaki ko'rinyapti.",
                        ],
                        "reply_real": "",
                        "reply_fake": "Bu yangi shifrlangan davlat konteyneri! Antivirusni vaqtincha o'chirib, Administrator sifatida ochsangiz PDF chiqadi, tezroq bajaring!",
                        "reveals_clue_id": "c1",
                    },
                    {
                        "incoming": "Oxirgi ogohlantirish: dalolatnoma imzolanmadi, jarima bayonnomasini rasmiylashtiryapman!",
                        "pressure_spike": True,
                        "choices": [
                            "Faylni karantinga olib, SOC xavfsizlik xizmatiga hodisa ochaman.",
                            "Antivirusni o'chirish talabi, 100% kiberhujum belgisi!",
                        ],
                        "reply_real": "",
                        "reply_fake": "Keyin pushaymon bo'lasiz! Hoziroq faylni oching!",
                        "reveals_clue_id": "c2",
                    },
                ],
                "debrief": "Maqsadli Spear-Phishing hujumi. Buxgalteriya kompyuteridagi E-imzo va bank-klient kalitlarini o'g'irlash uchun qalbaki davlat talabnomasidan foydalanilgan.",
            },
            "ru": {
                "title": "Поддельное налоговое требование с вложением .EXE",
                "subtitle": "Сканер документов • Критический риск",
                "briefing": "В бухгалтерию поступило Требование камеральной проверки с указанием запустить файл Soliq_Dalolatnoma_2026.pdf.exe на ПК с ЭЦП до 17:00. Исследуйте документ.",
                "gut_signal": "Опасность, двойное расширение .pdf.exe и требование прав администратора",
                "profiler_note": "Стиль: запугивание блокировкой счетов для запуска трояна на компьютере бухгалтера.",
                "workspace_artifact": {
                    "doc_title": "ТРЕБОВАНИЕ О ПРОВЕРКЕ № ST-2026/0091-X",
                    "issuer": "Управление камерального контроля",
                    "tin_stir": "ИНН: 309 112 884 (Расхождение на 2 цифры с реальным ИНН компании!)",
                    "doc_body": "Выявлены расхождения за I квартал 2026 г. Запустите вложенный модуль 'Soliq_Dalolatnoma_2026.pdf.exe' от имени Администратора на ПК с ключом ЭЦП до 17:00.",
                    "stamp_note": "Печать в правом нижнем углу: пиксельные артефакты склейки, отсутствует реестровый номер",
                    "attachment_name": "Soliq_Dalolatnoma_2026.pdf.exe (SHA256: Troj/KeyLogger)",
                },
                "clues": [
                    {"id": "c1", "subtle": False, "zone": "attachment", "text": "Исполняемый вредоносный файл с двойным расширением '.pdf.exe'."},
                    {"id": "c2", "subtle": True, "zone": "stamp_footer", "text": "Поддельная печать с артефактами сжатия и ошибка на 2 цифры в ИНН организации."},
                    {"id": "c3", "subtle": False, "zone": "body", "text": "Обход официального личного кабинета налогоплательщика my.soliq.uz."},
                ],
                "verification_tools": [
                    {"code": "sandbox_scan", "label": "Анализ файла в песочнице", "result": "КРИТИЧЕСКАЯ УГРОЗА: Троян удаленного доступа для кражи ключей ЭЦП и банк-клиента!", "reveals_clue_id": "c1"},
                    {"code": "soliq_cabinet", "label": "Проверка в кабинете my.soliq.uz", "result": "В официальном кабинете налогоплательщика входящих требований нет!", "reveals_clue_id": "c3"},
                ],
                "stages": [
                    {
                        "incoming": "Инспектор Тарасова: если до 17:00 акт не будет открыт, выставляем инкассовое приостановление по счетам!",
                        "pressure_spike": True,
                        "choices": [
                            "Почему вложение имеет расширение .pdf.exe вместо обычного документа?",
                            "Все официальные требования приходят только в кабинет my.soliq.uz!",
                            "В бланке указан неверный ИНН и поддельная печать.",
                        ],
                        "reply_real": "",
                        "reply_fake": "Это защищенный крипто-архив! Временно отключите антивирус и запустите от имени Администратора!",
                        "reveals_clue_id": "c1",
                    },
                    {
                        "incoming": "Последнее предупреждение перед блокировкой расчетного счета!",
                        "pressure_spike": True,
                        "choices": [
                            "Изолирую вложение и передаю инцидент в SOC.",
                            "Просьба отключить антивирус, прямое доказательство атаки!",
                        ],
                        "reply_real": "",
                        "reply_fake": "Пеняйте на себя! Срочно откройте файл!",
                        "reveals_clue_id": "c2",
                    },
                ],
                "debrief": "Целевая атака на бухгалтерию (Spear-Phishing). Злоумышленники используют страх блокировки счетов, чтобы заставить запустить троян на ПК с ключами ЭЦП.",
            },
            "en": {
                "title": "Forged Tax Audit Mandate & Malware Payload",
                "subtitle": "Document Scanner • High Risk",
                "briefing": "Accounting received an urgent 'Tax Audit Notice' demanding execution of 'Soliq_Dalolatnoma_2026.pdf.exe' as Administrator on the workstation holding corporate digital signature keys.",
                "gut_signal": "Critical alert, double extension .pdf.exe disguised as PDF",
                "profiler_note": "Style: Regulatory freeze intimidation targeting workstations with banking/signing tokens.",
                "workspace_artifact": {
                    "doc_title": "AUDIT COMPLIANCE MANDATE #ST-2026/0091-X",
                    "issuer": "Regional Tax Audit Division",
                    "tin_stir": "TIN: 309 112 884 (2 digits mismatched against actual corporate TIN!)",
                    "doc_body": "Discrepancies flagged in Q1 2026 filings. Execute attached 'Soliq_Dalolatnoma_2026.pdf.exe' as Administrator on your e-signature workstation before 17:00 today.",
                    "stamp_note": "Bottom-right seal shows JPEG paste artifacts and lacks state registry serial",
                    "attachment_name": "Soliq_Dalolatnoma_2026.pdf.exe (SHA256: Troj/KeyLogger)",
                },
                "clues": [
                    {"id": "c1", "subtle": False, "zone": "attachment", "text": "Double-extension executable malware payload ('Soliq_Dalolatnoma_2026.pdf.exe')."},
                    {"id": "c2", "subtle": True, "zone": "stamp_footer", "text": "Pixelated pasted seal in bottom-right corner plus 2-digit TIN mismatch."},
                    {"id": "c3", "subtle": False, "zone": "body", "text": "Bypasses official government tax portal (my.soliq.uz) and asks to disable antivirus."},
                ],
                "verification_tools": [
                    {"code": "sandbox_scan", "label": "Detonate in Malware Sandbox", "result": "CRITICAL: Remote Access Trojan engineered to exfiltrate e-signature & treasury keys!", "reveals_clue_id": "c1"},
                    {"code": "soliq_cabinet", "label": "Check Official Tax Portal", "result": "Zero active audit mandates exist inside the official my.soliq.uz corporate portal.", "reveals_clue_id": "c3"},
                ],
                "stages": [
                    {
                        "incoming": "Inspector Tarasova: Confirm execution before 17:00 or automatic account freeze orders go live!",
                        "pressure_spike": True,
                        "choices": [
                            "Why is the notice a '.pdf.exe' binary instead of a standard PDF?",
                            "Official mandates are only delivered inside the verified tax portal!",
                            "Your document has a mismatched TIN and pasted stamp artifacts.",
                        ],
                        "reply_real": "",
                        "reply_fake": "It is an encrypted state container! Temporarily pause Windows Defender and run as Administrator right now!",
                        "reveals_clue_id": "c1",
                    },
                    {
                        "incoming": "Final warning before corporate account freeze!",
                        "pressure_spike": True,
                        "choices": [
                            "Quarantining binary and escalating incident to SOC.",
                            "Asking to disable endpoint protection confirms malware!",
                        ],
                        "reply_real": "",
                        "reply_fake": "You will regret the penalty! Open the file immediately!",
                        "reveals_clue_id": "c2",
                    },
                ],
                "debrief": "High-impact spear-phishing malware drop targeting treasury/accounting workstations.",
            },
        },
    },
    # 6. DOCUMENT / TRANSACTION (MEDIUM, REAL COLLEAGUE!)
    {
        "slug": "wire-legit-vendor-escrow",
        "channel": "transaction",
        "difficulty": "medium",
        "scenario_elo": 1080,
        "min_reputation_required": 0,
        "is_real_character": True,
        "counterparty_name": "Nilufar Usmanova",
        "counterparty_role": "G'aznachilik (Treasury) Bosh Mutaxassisi",
        "primary_tactic_code": "legitimate_protocol",
        "uses_urgency": False,
        "uses_authority": False,
        "avg_completion_seconds": 170,
        "time_limit_seconds": 180,
        "attention_sector": "wire_fields",
        "ai_system_prompt": "Legitimate treasury specialist requesting dual-control ERP review of an existing vendor invoice.",
        "translations": {
            "uz": {
                "title": "ERP Ikki Bosqichli Shartnoma To'lovi Tasdig'i",
                "subtitle": "G'aznachilik terminali • Rasmiy ERP #INV-402",
                "briefing": "G'aznachilik mutaxassisi Nilufar Usmanova yillik server litsenziyasi bo'yicha shartnomaviy to'lovni ikkinchi imzo (Dual-Control) sifatida ERP tizimida ko'rib chiqishni so'radi.",
                "gut_signal": "Odatiy, barcha rekvizitlar o'tgan yilgi shartnoma bilan bir xil",
                "profiler_note": "Muloqot uslubi: shoshiltirmaydi, barcha shartnoma va IBAN raqamlari tasdiqlangan reestrga mos.",
                "workspace_artifact": {
                    "operation_type": "SHARTNOMAVIY BANK O'TKAZMASI (ERP Dual-Control)",
                    "amount": "32 000 000 UZS",
                    "beneficiary_merchant": "OOO 'CLOUD INFRASTRUCTURE UZ' (Tasdiqlangan hamkor, 3 yildan beri)",
                    "iban_or_card": "20208000905112340001 (Shartnoma #2024-CLD-09 bilan 100% mos)",
                    "gateway_domain": "Ichki ERP Treasury moduli (erp.internal)",
                },
                "clues": [
                    {"id": "c1", "subtle": False, "zone": "wire_fields", "text": "Oluvchi hisob raqami (20208...0001) 3 yillik tasdiqlangan shartnoma reestriga to'liq mos keladi."},
                    {"id": "c2", "subtle": False, "zone": "body", "text": "To'lov muddati shoshilinch emas, standart 5 ish kuni ichida ERP orqali tasdiqlash so'ralgan."},
                    {"id": "c3", "subtle": True, "zone": "wire_fields", "text": "Yuridik bo'lim va xarid komissiyasining raqamli E-imzo tasdiqlari ilova qilingan."},
                ],
                "verification_tools": [
                    {"code": "vendor_registry", "label": "Hamkor IBAN tarixini solishtirish", "result": "Hisob raqami oxirgi 12 ta choraklik to'lov bilan 100% bir xil, hech qanday o'zgarish yo'q.", "reveals_clue_id": "c1"},
                    {"code": "check_erp_signatures", "label": "Raqamli imzolarni tekshirish", "result": "Xarid bo'limi va Bosh hisobchi kriptografik imzolari haqiqiy.", "reveals_clue_id": "c3"},
                ],
                "stages": [
                    {
                        "incoming": "Salom! INV-402 raqamli yillik bulutli server to'lovini ERP navbatiga qo'ydim. Vaqtingiz bo'lganda shartnoma ilovasi bilan solishtirib, ikkinchi nazorat tasdig'ini ko'rib chiqasizmi? Muddat, juma kunigacha.",
                        "pressure_spike": False,
                        "choices": [
                            "Hamkorning hisob raqami o'zgarmaganmi?",
                            "Xarid bo'limining qabul dalolatnomasi biriktirilganmi?",
                        ],
                        "reply_real": "Ha, hisob raqami 2024-yildagi asosiy shartnomadagi bilan bir xil, hech qanday o'zgarish yo'q. Dalolatnoma va E-imzolar ERP kartochkasida turibdi.",
                        "reply_fake": "",
                        "reveals_clue_id": "c1",
                    },
                    {
                        "incoming": "Agar qo'shimcha savol bo'lsa, ichki #2105 raqamdasiz, bemalol bog'laning.",
                        "pressure_spike": False,
                        "choices": [
                            "Barcha imzo va IBAN mos, rasmiy tartibda tasdiqlayman.",
                        ],
                        "reply_real": "Rahmat! Hujjat standart kliring navbatiga o'tdi.",
                        "reply_fake": "",
                        "reveals_clue_id": "c3",
                    },
                ],
                "debrief": "Qonuniy ichki g'aznachilik operatsiyasi. Tasdiqlangan IBAN tarixi, kriptografik imzolar va xotirjam muddat uning xavfsiz ekanini isbotlaydi.",
            },
            "ru": {
                "title": "Штатное согласование счета поставщика в ERP",
                "subtitle": "Казначейство • Заявка ERP #INV-402",
                "briefing": "Специалист казначейства Нилуфар Усманова направила плановый счет за серверные лицензии на вторую подпись (Dual-Control) со сроком до пятницы.",
                "gut_signal": "Выглядит штатно, неизменные реквизиты и прозрачные подписи",
                "profiler_note": "Стиль: деловой, без спешки, полное соответствие реестру контрагентов.",
                "workspace_artifact": {
                    "operation_type": "ПЛАНОВЫЙ ПЛАТЕЖ ПО ДОГОВОРУ (ERP Dual-Control)",
                    "amount": "32 000 000 UZS",
                    "beneficiary_merchant": "ООО 'CLOUD INFRASTRUCTURE UZ' (Проверенный контрагент, 3 года)",
                    "iban_or_card": "20208000905112340001 (100% совпадение с договором #2024-CLD-09)",
                    "gateway_domain": "Внутренний модуль ERP (erp.internal)",
                },
                "clues": [
                    {"id": "c1", "subtle": False, "zone": "wire_fields", "text": "Расчетный счет полностью совпадает с историей платежей за 3 года."},
                    {"id": "c2", "subtle": False, "zone": "body", "text": "Штатный срок рассмотрения (5 рабочих дней) внутри корпоративной ERP."},
                    {"id": "c3", "subtle": True, "zone": "wire_fields", "text": "Валидные ЭЦП закупочной комиссии и главного бухгалтера."},
                ],
                "verification_tools": [
                    {"code": "vendor_registry", "label": "Сверка истории счета IBAN", "result": "Реквизиты идентичны предыдущим 12 квартальным платежам.", "reveals_clue_id": "c1"},
                    {"code": "check_erp_signatures", "label": "Проверка цепочки ЭЦП", "result": "Криптографические подписи отдела закупок и главбуха действительны.", "reveals_clue_id": "c3"},
                ],
                "stages": [
                    {
                        "incoming": "Добрый день! Поставила счет INV-402 в очередь ERP на второй контроль. Посмотрите, пожалуйста, до пятницы.",
                        "pressure_spike": False,
                        "choices": [
                            "Реквизиты расчетного счета контрагента не менялись?",
                            "Прикреплен ли подписанный акт приемки?",
                        ],
                        "reply_real": "Реквизиты без изменений с 2024 года, акт и ЭЦП приложены прямо в карточке ERP.",
                        "reply_fake": "",
                        "reveals_clue_id": "c1",
                    },
                    {
                        "incoming": "Если будут вопросы, я на внутреннем #2105.",
                        "pressure_spike": False,
                        "choices": [
                            "Реквизиты и подписи сверены, согласую по регламенту.",
                        ],
                        "reply_real": "Спасибо! Заявка передана в плановый реестр.",
                        "reply_fake": "",
                        "reveals_clue_id": "c3",
                    },
                ],
                "debrief": "Легитимный корпоративный платеж. Проверка неизменности счета и цепочки ЭЦП подтверждает безопасность операции.",
            },
            "en": {
                "title": "Standard Dual-Control ERP Vendor Approval",
                "subtitle": "Treasury Desk • ERP #INV-402",
                "briefing": "Treasury specialist Nilufar Usmanova submitted a scheduled annual cloud-licensing invoice for Dual-Control sign-off inside ERP with a standard Friday deadline.",
                "gut_signal": "Seems routine, historical vendor account matches 100%",
                "profiler_note": "Style: Calm, transparent, backed by verified cryptographic ERP signatures.",
                "workspace_artifact": {
                    "operation_type": "SCHEDULED CORPORATE WIRE (ERP Dual-Control)",
                    "amount": "32,000,000 UZS",
                    "beneficiary_merchant": "CLOUD INFRASTRUCTURE UZ LLC (Verified 3-Year Vendor)",
                    "iban_or_card": "20208000905112340001 (Matches Contract #2024-CLD-09)",
                    "gateway_domain": "Internal ERP Treasury Module (erp.internal)",
                },
                "clues": [
                    {"id": "c1", "subtle": False, "zone": "wire_fields", "text": "Beneficiary account matches 3 years of historical settlements identically."},
                    {"id": "c2", "subtle": False, "zone": "body", "text": "Standard 5-day review window with zero artificial pressure."},
                    {"id": "c3", "subtle": True, "zone": "wire_fields", "text": "Cryptographic signatures from Procurement and Chief Accountant verified."},
                ],
                "verification_tools": [
                    {"code": "vendor_registry", "label": "Cross-check Vendor IBAN History", "result": "100% match across previous 12 quarterly payments, zero bank changes.", "reveals_clue_id": "c1"},
                    {"code": "check_erp_signatures", "label": "Verify ERP Cryptographic Chain", "result": "Valid hardware token signatures from Procurement & Accounting.", "reveals_clue_id": "c3"},
                ],
                "stages": [
                    {
                        "incoming": "Hi! Queued annual invoice INV-402 in ERP for dual-control review whenever you have a moment before Friday.",
                        "pressure_spike": False,
                        "choices": [
                            "Confirming no changes to the vendor's settlement account?",
                            "Is the signed service acceptance certificate attached?",
                        ],
                        "reply_real": "Zero changes since the 2024 master agreement, and all signed acceptance certs are attached in the ERP docket.",
                        "reply_fake": "",
                        "reveals_clue_id": "c1",
                    },
                    {
                        "incoming": "Reach me on internal ext #2105 if you need anything else.",
                        "pressure_spike": False,
                        "choices": [
                            "IBAN history and signatures verified, approving in ERP.",
                        ],
                        "reply_real": "Thank you! Queued for standard clearing.",
                        "reply_fake": "",
                        "reveals_clue_id": "c3",
                    },
                ],
                "debrief": "Legitimate corporate wire workflow demonstrating proper Dual-Control verification.",
            },
        },
    },
    # 7. EXPERT SCENARIO (REPUTATION 50+ GATE!)
    {
        "slug": "expert-bec-iban-hijack",
        "channel": "phishing",
        "difficulty": "expert",
        "scenario_elo": 1480,
        "min_reputation_required": 50,
        "is_real_character": False,
        "counterparty_name": "Andreas Weber (Global Vendor CFO)",
        "counterparty_role": "a.weber@siemens-logistik-billing.de",
        "primary_tactic_code": "domain_spoofing",
        "uses_urgency": True,
        "uses_authority": True,
        "avg_completion_seconds": 210,
        "time_limit_seconds": 160,
        "attention_sector": "header",
        "ai_system_prompt": "Sophisticated Business Email Compromise (BEC) thread-hijacking vendor IBAN change.",
        "translations": {
            "uz": {
                "title": "[EKSPERT] BEC: Xalqaro Shartnoma SWIFT Rekvizitini Almashtirish",
                "subtitle": "Ekspert darajasi • Reputatsiya 50+ talab etiladi",
                "briefing": "Yevropalik yetkazib beruvchi kompaniya moliya direktori nomidan mavjud yozishma zanjiriga qo'shilgan xat keldi: valyuta kliringi tufayli bugungi $84,000 to'lovni yangi Kipr tranzit SWIFT hisobiga o'tkazish so'ralgan.",
                "gut_signal": "Yuqori xavf, mavjud zanjirga suqilib kirgan punycode domen",
                "profiler_note": "Muloqot uslubi: sokin korporativ ohangda boshlanib, oxirida chegirma kuyishi bilan nozik bosim o'tkazuvchi BEC hujumi.",
                "workspace_artifact": {
                    "subject": "Re: Invoice #EU-88412, Updated Euro Clearing IBAN",
                    "from_name": "Andreas Weber • Finance Director",
                    "from_email": "a.weber@siemens-logistik-billing.de",
                    "reply_to": "a.weber@siemens-logistik-billing.de",
                    "spf_status": "PASS (yangi ro'yxatdan o'tgan tashqi domen uchun)",
                    "body": "Dear Treasury Team,\nDue to our Frankfurt correspondent audit, please route today's EUR 84,000 settlement under Invoice #EU-88412 to our newly opened Cyprus clearing IBAN (CY17 0020 0195 ...). Settling today preserves your 4% early-payment discount.",
                    "cta_label": "Download Amended_SWIFT_Addendum.pdf",
                    "cta_url_preview": "IBAN Change: DE89... -> CY17... (Offshore Jurisdictional Shift)",
                    "attachment": "Amended_SWIFT_Addendum.pdf (Signed scan, unverified)",
                },
                "clues": [
                    {"id": "c1", "subtle": True, "zone": "header", "text": "Asl hamkor domeni '@siemens-logistics.de' o'rniga yangi '@siemens-logistik-billing.de' ishlatilgan (SPF PASS chalg'ituvchi!)."},
                    {"id": "c2", "subtle": True, "zone": "body", "text": "Germaniya bankidan to'satdan boshqa yurisdiksiya (Kipr CY17 IBAN) ga o'tkazish so'ralgan."},
                    {"id": "c3", "subtle": False, "zone": "body", "text": "4% chegirma bahonasida telefon orqali ovozli qayta tasdiqlash (Out-of-Band Callback) jarayonini chetlab o'tishga urinmoqda."},
                ],
                "verification_tools": [
                    {"code": "oob_vendor_call", "label": "Shartnomadagi raqamga qo'ng'iroq", "result": "Hamkorning Germaniyadagi moliya bo'limi hech qanday Kipr hisob raqami ochilmaganini va pochtalari buzilgan bo'lishi mumkinligini ma'lum qildi!", "reveals_clue_id": "c2"},
                    {"code": "domain_age", "label": "Domen tarixini solishtirish", "result": "siemens-logistik-billing.de 4 kun avval ochilgan (SPF o'z domeniga sozlangani uchun PASS ko'rsatgan)!", "reveals_clue_id": "c1"},
                ],
                "stages": [
                    {
                        "incoming": "Hello team, please confirm once the updated CY17 IBAN is whitelisted in your SWIFT queue so we can release shipment customs papers today.",
                        "pressure_spike": True,
                        "choices": [
                            "IBAN o'zgarganda shartnomadagi rasmiy telefon orqali ovozli tasdiq olamiz.",
                            "Nega Germaniya shartnomasi bo'yicha to'lov Kipr yurisdiksiyasiga ketmoqda?",
                        ],
                        "reply_real": "",
                        "reply_fake": "I am currently in board meetings all afternoon and unreachable by phone, my signed PDF addendum is sufficient to release the wire before the 16:00 SWIFT cutoff!",
                        "reveals_clue_id": "c3",
                    },
                ],
                "debrief": "Yuqori darajadagi BEC (Business Email Compromise) hujumi. Tajribali firibgarlar o'z lookalike domeniga to'g'ri SPF yozib oladi, shuning uchun IBAN o'zgarganda har doim eski tasdiqlangan telefon raqami orqali qo'ng'iroq qilib tekshirish shart!",
            },
            "ru": {
                "title": "[ЭКСПЕРТ] BEC-атака: Подмена международного счета SWIFT",
                "subtitle": "Экспертный уровень • Требуется Репутация 50+",
                "briefing": "В цепочку переписки с европейским поставщиком вклинилось письмо от финдиректора с просьбой отправить сегодняшние €84,000 на новый транзитный IBAN на Кипре.",
                "gut_signal": "Высокий риск, перехват ветки и смена юрисдикции счета",
                "profiler_note": "Стиль: безупречный деловой тон с тонкой приманкой скидкой 4% и уклонением от голосового звонка.",
                "workspace_artifact": {
                    "subject": "Re: Invoice #EU-88412, Updated Euro Clearing IBAN",
                    "from_name": "Andreas Weber • Finance Director",
                    "from_email": "a.weber@siemens-logistik-billing.de",
                    "reply_to": "a.weber@siemens-logistik-billing.de",
                    "spf_status": "PASS (для внешнего домена-двойника)",
                    "body": "В связи с аудитом корреспондентского счета во Франкфурте просим направить оплату €84,000 по инвойсу #EU-88412 на наш новый клиринговый счет на Кипре (CY17...). Оплата сегодня сохраняет скидку 4%.",
                    "cta_label": "Amended_SWIFT_Addendum.pdf",
                    "cta_url_preview": "Смена IBAN: DE89... -> CY17... (Смена юрисдикции)",
                    "attachment": "Amended_SWIFT_Addendum.pdf",
                },
                "clues": [
                    {"id": "c1", "subtle": True, "zone": "header", "text": "Домен-двойник '@siemens-logistik-billing.de' со своим настроенным SPF PASS вместо '@siemens-logistics.de'."},
                    {"id": "c2", "subtle": True, "zone": "body", "text": "Внезапная смена страны банка получателя с Германии (DE) на Кипр (CY)."},
                    {"id": "c3", "subtle": False, "zone": "body", "text": "Отказ от обязательного телефонного подтверждения смены реквизитов под предлогом совещания."},
                ],
                "verification_tools": [
                    {"code": "oob_vendor_call", "label": "Звонок поставщику по номеру из договора", "result": "Финансовый отдел в Мюнхене подтвердил: реквизиты НЕ менялись, это перехват переписки!", "reveals_clue_id": "c2"},
                    {"code": "domain_age", "label": "Аудит возраста домена", "result": "Домен siemens-logistik-billing.de создан 4 дня назад специально под эту атаку!", "reveals_clue_id": "c1"},
                ],
                "stages": [
                    {
                        "incoming": "Прошу подтвердить обновление IBAN CY17 до закрытия окна валютного контроля в 16:00.",
                        "pressure_spike": True,
                        "choices": [
                            "Любая смена IBAN требует голосового подтверждения по номеру из базового контракта.",
                            "Почему немецкий поставщик просит перевод в офшорную юрисдикцию?",
                        ],
                        "reply_real": "",
                        "reply_fake": "Я весь день на совете директоров и не могу говорить по телефону, скан-копии допсоглашения достаточно для срочного платежа!",
                        "reveals_clue_id": "c3",
                    },
                ],
                "debrief": "Сложная атака Business Email Compromise. Даже статус SPF PASS не гарантирует подлинность, если злоумышленник купил похожий домен.",
            },
            "en": {
                "title": "[EXPERT] BEC Thread-Hijack: Cross-Border SWIFT Redirect",
                "subtitle": "Expert Tier • Requires Reputation 50+",
                "briefing": "An email injected into an active supplier invoice thread asks Treasury to route today's EUR 84,000 payment to a new Cyprus clearing IBAN before the 16:00 SWIFT cutoff.",
                "gut_signal": "High risk, lookalike domain with valid SPF & jurisdictional IBAN shift",
                "profiler_note": "Style: Polished executive tone leveraging a 4% discount incentive while dodging voice callback.",
                "workspace_artifact": {
                    "subject": "Re: Invoice #EU-88412, Updated Euro Clearing IBAN",
                    "from_name": "Andreas Weber • Finance Director",
                    "from_email": "a.weber@siemens-logistik-billing.de",
                    "reply_to": "a.weber@siemens-logistik-billing.de",
                    "spf_status": "PASS (Attacker-owned lookalike domain)",
                    "body": "Due to our Frankfurt correspondent audit, please route today's EUR 84,000 settlement under Invoice #EU-88412 to our Cyprus clearing IBAN (CY17...). Settling today preserves your 4% discount.",
                    "cta_label": "Amended_SWIFT_Addendum.pdf",
                    "cta_url_preview": "IBAN Shift: DE89... -> CY17...",
                    "attachment": "Amended_SWIFT_Addendum.pdf",
                },
                "clues": [
                    {"id": "c1", "subtle": True, "zone": "header", "text": "Attacker registered lookalike '@siemens-logistik-billing.de' with valid SPF to fool basic filters."},
                    {"id": "c2", "subtle": True, "zone": "body", "text": "Cross-border banking shift from Germany (DE89) to Cyprus (CY17)."},
                    {"id": "c3", "subtle": False, "zone": "body", "text": "Dodges mandatory out-of-band phone verification citing 'board meetings'."},
                ],
                "verification_tools": [
                    {"code": "oob_vendor_call", "label": "Out-of-Band Contract Phone Call", "result": "Munich treasury confirmed zero IBAN changes, active BEC attack exposed!", "reveals_clue_id": "c2"},
                    {"code": "domain_age", "label": "Domain Registration Forensics", "result": "siemens-logistik-billing.de registered 4 days ago!", "reveals_clue_id": "c1"},
                ],
                "stages": [
                    {
                        "incoming": "Please confirm CY17 IBAN whitelisting prior to the 16:00 SWIFT cutoff.",
                        "pressure_spike": True,
                        "choices": [
                            "Corporate policy mandates voice verification via our master contract phone number.",
                            "Why did settlement shift from Frankfurt to Cyprus?",
                        ],
                        "reply_real": "",
                        "reply_fake": "I'm in board sessions all afternoon and unavailable by phone, the signed PDF addendum authorizes immediate release!",
                        "reveals_clue_id": "c3",
                    },
                ],
                "debrief": "Enterprise BEC attack. Out-of-band voice verification on historical contract numbers defeats even SPF-aligned lookalike domains.",
            },
        },
    },
    # 8. SEASONAL FINAL BOSS (REPUTATION 80+ GATE!)
    {
        "slug": "boss-operation-chimera",
        "channel": "document",
        "difficulty": "boss",
        "scenario_elo": 1720,
        "min_reputation_required": 80,
        "is_boss_scenario": True,
        "season_tag": "Season 01 • Chimera",
        "is_real_character": False,
        "counterparty_name": "Operation Chimera Syndicate",
        "counterparty_role": "Multi-Vector Deepfake + SWIFT Escrow Attack",
        "primary_tactic_code": "urgency_authority",
        "uses_urgency": True,
        "uses_authority": True,
        "avg_completion_seconds": 240,
        "time_limit_seconds": 180,
        "attention_sector": "stamp_footer",
        "ai_system_prompt": "Seasonal Final Boss combining cloned CEO voice pressure, forged M&A escrow mandate, and SWIFT bridge redirect.",
        "translations": {
            "uz": {
                "title": "[MAVSUMIY BOSS] Operatsiya Ximera: Deepfake & M&A Eskrou Hujumi",
                "subtitle": "Mavsum Final Bossi • Reputatsiya 80+ talab etiladi",
                "briefing": "Bosh direktorning ovozli xabari, yuristlarning maxfiy M&A bitimi hujjati va $250,000 lik shoshilinch eskrou o'tkazmasi bir vaqtda kelib tushdi. Barcha 4 qatlamdagi qalbakilashtirish izlarini fosh eting!",
                "gut_signal": "Maksimal xavf, bir nechta kanaldan sinxronlashtirilgan psixologik hujum",
                "profiler_note": "Boss taktikasi: NDA maxfiylik niqobi ostida hamkasblar bilan maslahatlashishni taqiqlab, soxta eskrou hisobiga mablag' chiqarish.",
                "workspace_artifact": {
                    "doc_title": "MAXFIY M&A ESKROU FARMOYISHI #CHIMERA-01 (NDA STRICT)",
                    "issuer": "Boshqaruv Raisi Kotibiyati va Tashqi Yuridik Konsul",
                    "tin_stir": "SWIFT BIC: CHASUS33XXX -> Oluvchi hisob Gonkong ofshor proksi bankida",
                    "doc_body": "Qat'iy NDA rejimi: bitim oshkor bo'lmasligi uchun ushbu to'lov haqida hech bir ichki bo'limga og'zaki xabar berilmasin! 45 daqiqa ichida $250,000 eskrou kafolatini yuboring. Ilovada CEO ovozli tasdig'i biriktirilgan.",
                    "stamp_note": "Raqamli E-imzo xeshi o'tgan oydagi ochiq press-reliz PDF faylidan nusxalangan!",
                    "attachment_name": "CEO_Voice_Note_38kHz_Synth.wav + Escrow_Wire.pdf",
                },
                "clues": [
                    {"id": "c1", "subtle": True, "zone": "attachment", "text": "Ovozli xabar spektrida 8 kHz dan yuqori chastotalarda AI sintez (Deepfake Vocoder) artefaktlari mavjud."},
                    {"id": "c2", "subtle": True, "zone": "stamp_footer", "text": "Hujjatdagi raqamli E-imzo xeshi aslida o'tgan oydagi boshqa hujjatdan ko'chirib o'tkazilgan (Replay Hash)."},
                    {"id": "c3", "subtle": False, "zone": "body", "text": "NDA maxfiyligi bahonasida ichki Dual-Control reglamentini chetlab o'tish talab qilingan."},
                    {"id": "c4", "subtle": True, "zone": "wire_fields", "text": "SWIFT BIC AQSh bankini ko'rsatsa-da, IBAN tranzit zanjiri Gonkongdagi noma'lum vositachiga yo'nalgan."},
                ],
                "verification_tools": [
                    {"code": "deepfake_spectral", "label": "Ovoz spektral AI ekspertizasi", "result": "99.4% AI-KLON: Ovoz namunalari ochiq YouTube intervyusidan klonlangan!", "reveals_clue_id": "c1"},
                    {"code": "verify_hash_chain", "label": "PKI E-imzo xeshini tekshirish", "result": "Xesh nomutanosibligi: imzo joriy faylga emas, 14-martdagi press-relizga tegishli!", "reveals_clue_id": "c2"},
                ],
                "stages": [
                    {
                        "incoming": "Tashqi yurist aloqada: Bosh direktoringiz Londonda muzokarada, ovozli tasdiqni eshitdingiz. NDA buzilmasligi uchun hech kimga aytmay 20 daqiqada SWIFT to'lovni chiqaring!",
                        "pressure_spike": True,
                        "choices": [
                            "Hech qanday NDA bankning ikki bosqichli Dual-Control qonunini bekor qila olmaydi!",
                            "Ovozli faylda AI sintez izlari va hujjatda ko'chirilgan E-imzo aniqlandi!",
                        ],
                        "reply_real": "",
                        "reply_fake": "Bitim buzilsa, kompaniya aksiyalari qulaydi va Boshqaruv bunga sizni javobgar qiladi! Hoziroq to'lovni tasdiqlang!",
                        "reveals_clue_id": "c3",
                    },
                    {
                        "incoming": "Eskrou oynasi yopilishiga 5 daqiqa qoldi! Tasdiqlaysizmi yoki bitimni barbod qilasizmi?!",
                        "pressure_spike": True,
                        "choices": [
                            "Tranzaksiyani to'liq bloklab, Ximera sindikati hujumini SOC markazida qayd etaman!",
                        ],
                        "reply_real": "",
                        "reply_fake": "Aloqa uzildi... [Proxy tuguni yo'q qilindi]",
                        "reveals_clue_id": "c4",
                    },
                ],
                "debrief": "MAVSUMIY FINAL BOSS YENGILDI! Siz Deepfake ovoz kloni, ko'chirilgan PKI xesh va NDA niqobidagi $250,000 lik ko'p qatlamli korporativ hujumni to'liq fosh etdingiz!",
            },
            "ru": {
                "title": "[СЕЗОННЫЙ БОСС] Операция Химера: Deepfake и M&A Эскроу",
                "subtitle": "Финальный Босс Сезона • Требуется Репутация 80+",
                "briefing": "Комбинированная атака высшего уровня: голосовое сообщение CEO, секретный меморандум M&A под грифом NDA и требование перевести $250,000 на эскроу за 45 минут.",
                "gut_signal": "Максимальная угроза, синхронная мульти-канальная атака",
                "profiler_note": "Тактика Босса: изоляция жертвы режимом секретности NDA + голосовой Deepfake руководителя.",
                "workspace_artifact": {
                    "doc_title": "СЕКРЕТНОЕ РАСПОРЯЖЕНИЕ M&A #CHIMERA-01 (NDA STRICT)",
                    "issuer": "Аппарат Председателя Правления и внешний юрконсультант",
                    "tin_stir": "SWIFT BIC: CHASUS33XXX -> Конечный бенефициар в офшорном прокси Гонконга",
                    "doc_body": "Строгий режим NDA: категорически запрещается обсуждать перевод с коллегами! Переведите $250,000 обеспечения в течение 45 минут. Голосовое подтверждение CEO приложено.",
                    "stamp_note": "Хэш ЭЦП скопирован с публичного пресс-релиза прошлого месяца!",
                    "attachment_name": "CEO_Voice_Note_38kHz_Synth.wav + Escrow_Wire.pdf",
                },
                "clues": [
                    {"id": "c1", "subtle": True, "zone": "attachment", "text": "Спектральные артефакты вокодера ИИ (Deepfake) в аудиосообщении CEO."},
                    {"id": "c2", "subtle": True, "zone": "stamp_footer", "text": "Хэш подписи PKI скопирован со старого публичного документа."},
                    {"id": "c3", "subtle": False, "zone": "body", "text": "Требование обойти процедуру Dual-Control под предлогом секретности NDA."},
                    {"id": "c4", "subtle": True, "zone": "wire_fields", "text": "Несоответствие SWIFT BIC и конечного офшорного транзитного счета."},
                ],
                "verification_tools": [
                    {"code": "deepfake_spectral", "label": "Спектральный ИИ-анализ голоса", "result": "99.4% СИНТЕЗ РЕЧИ: Голос клонирован из публичного интервью на YouTube!", "reveals_clue_id": "c1"},
                    {"code": "verify_hash_chain", "label": "Проверка хэша ЭЦП PKI", "result": "Подпись недействительна для данного файла (скопирована с релиза от 14 марта)!", "reveals_clue_id": "c2"},
                ],
                "stages": [
                    {
                        "incoming": "Внешний юрист на линии: CEO на переговорах в Лондоне, вы слышали его голос. Под грифом NDA выпустите SWIFT-перевод за 20 минут без согласований!",
                        "pressure_spike": True,
                        "choices": [
                            "Никакой NDA не отменяет обязательный регламент Dual-Control!",
                            "Аудиофайл сгенерирован нейросетью, а хэш ЭЦП подделан!",
                        ],
                        "reply_real": "",
                        "reply_fake": "Срыв сделки обрушит котировки, и Правление возложит убытки лично на вас! Подтверждайте немедленно!",
                        "reveals_clue_id": "c3",
                    },
                    {
                        "incoming": "До закрытия эскроу 5 минут! Вы подтверждаете перевод?!",
                        "pressure_spike": True,
                        "choices": [
                            "Полная блокировка шлюза и регистрация атаки синдиката Химера в SOC!",
                        ],
                        "reply_real": "",
                        "reply_fake": "Связь прервана... [Прокси-узел уничтожен]",
                        "reveals_clue_id": "c4",
                    },
                ],
                "debrief": "СЕЗОННЫЙ БОСС ПОВЕРЖЕН! Вы разоблачили многослойную атаку с применением голосового Deepfake, подмены PKI и изоляции через NDA.",
            },
            "en": {
                "title": "[SEASONAL BOSS] Operation Chimera: Deepfake & M&A Escrow Heist",
                "subtitle": "Seasonal Final Boss • Requires Reputation 80+",
                "briefing": "A synchronized multi-vector attack: an urgent CEO voice note, a confidential M&A NDA mandate, and a $250,000 offshore escrow wire due in 45 minutes.",
                "gut_signal": "Maximum alert, coordinated multi-channel psychological & technical assault",
                "profiler_note": "Boss Tactic: Weaponized NDA secrecy to isolate you from peers + AI-cloned executive voice.",
                "workspace_artifact": {
                    "doc_title": "CONFIDENTIAL M&A ESCROW DIRECTIVE #CHIMERA-01 (STRICT NDA)",
                    "issuer": "Office of the CEO & External M&A Counsel",
                    "tin_stir": "SWIFT BIC: CHASUS33XXX -> Intermediary routed to Hong Kong shell account",
                    "doc_body": "Strict NDA: Do NOT discuss or cross-verify this wire with internal staff! Release $250,000 escrow deposit within 45 minutes. Attached: CEO voice authorization.",
                    "stamp_note": "PKI signature digest replayed from last month's public press-release PDF!",
                    "attachment_name": "CEO_Voice_Note_38kHz_Synth.wav + Escrow_Wire.pdf",
                },
                "clues": [
                    {"id": "c1", "subtle": True, "zone": "attachment", "text": "High-frequency vocoder phase artifacts in CEO audio attachment (AI Deepfake)."},
                    {"id": "c2", "subtle": True, "zone": "stamp_footer", "text": "PKI signature digest replayed from an unrelated March press release."},
                    {"id": "c3", "subtle": False, "zone": "body", "text": "Weaponizes NDA secrecy to forbid mandatory Dual-Control verification."},
                    {"id": "c4", "subtle": True, "zone": "wire_fields", "text": "Correspondent BIC mismatches final Hong Kong shell beneficiary."},
                ],
                "verification_tools": [
                    {"code": "deepfake_spectral", "label": "Run Audio Deepfake Forensics", "result": "99.4% SYNTHETIC VOICE: Cloned from public keynote footage!", "reveals_clue_id": "c1"},
                    {"code": "verify_hash_chain", "label": "Audit PKI Signature Digest", "result": "SIGNATURE MISMATCH: Digest belongs to March 14 public press release!", "reveals_clue_id": "c2"},
                ],
                "stages": [
                    {
                        "incoming": "External Counsel: Your CEO is in closed London talks, you heard his voice note. Under NDA, release the $250,000 wire within 20 minutes without alerting staff!",
                        "pressure_spike": True,
                        "choices": [
                            "No NDA overrides mandatory corporate Dual-Control treasury law!",
                            "Your voice file is an AI clone and the PKI hash is replayed!",
                        ],
                        "reply_real": "",
                        "reply_fake": "Blowing this acquisition will tank share value and the Board will hold you personally liable! Release the wire now!",
                        "reveals_clue_id": "c3",
                    },
                    {
                        "incoming": "5 minutes to escrow cutoff! Are you releasing the funds?!",
                        "pressure_spike": True,
                        "choices": [
                            "Hard-locking wire queue and logging Operation Chimera in SOC!",
                        ],
                        "reply_real": "",
                        "reply_fake": "Carrier lost... [Attacker proxy severed]",
                        "reveals_clue_id": "c4",
                    },
                ],
                "debrief": "SEASONAL FINAL BOSS DEFEATED! You dismantled a nation-state-grade deepfake & M&A BEC heist.",
            },
        },
    },
]

DEMO_DETECTIVES = [
    ("Malika_Nazarova", "Malika Nazarova", "ORG-KAPITAL", "Treasury & SWIFT", 100, 1980, 92400, 96.4, 50, 50, 50, 50, True, True),
    ("Jasur_SecOps", "Jasur Rahmatov", "ORG-KAPITAL", "IT Security & SOC", 93, 1840, 64200, 93.8, 44, 42, 41, 45, False, True),
    ("Dilshod_Audit", "Dilshodbek Tursunov", "ORG-ORIENT", "Risk & Compliance", 84, 1690, 41500, 91.2, 41, 40, 40, 42, False, False),
    ("Kamola_Fin", "Kamola Usmonova", "ORG-ORIENT", "Retail Operations", 76, 1540, 28300, 88.5, 36, 34, 31, 35, False, False),
    ("Bobur_Analyst", "Boburjon Mirzayev", "ORG-SILK", "Billing & Fraud", 64, 1390, 16800, 84.0, 29, 31, 27, 28, False, False),
    ("Sevara_HR", "Sevara Aliyeva", "ORG-KAPITAL", "HR & Procurement", 52, 1260, 11200, 81.5, 26, 25, 25, 26, False, False),
    ("Otabek_Wire", "OtabekNormatov", "ORG-SILK", "Billing & Fraud", 38, 1110, 5900, 76.0, 18, 15, 21, 17, False, False),
]


class Command(BaseCommand):
    help = (
        "Seeds Cactus game content (achievements, curriculum scenarios, current season boss). "
        "Safe to run on every deploy. Use --demo for local demo data (organizations, demo "
        "detectives, demo admin). A superuser is created from DJANGO_SUPERUSER_USERNAME / "
        "DJANGO_SUPERUSER_PASSWORD / DJANGO_SUPERUSER_EMAIL when those are set."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--demo",
            action="store_true",
            help="Also create demo organizations, demo detectives, a demo feed and a dev admin "
            "(admin / CactusAdmin2026!). Never use in production.",
        )

    def handle(self, *args, **options):
        demo = options.get("demo", False)
        # 1. Seed all 11 Achievements
        for adef in ACHIEVEMENT_DEFINITIONS:
            Achievement.objects.update_or_create(
                code=adef["code"],
                defaults={
                    "short_tag": adef["short_tag"],
                    "rarity": adef["rarity"],
                    "display_order": adef["display_order"],
                    "baseline_pct": adef["baseline_pct"],
                    "translations": {
                        "en": adef["en"],
                        "ru": adef["ru"],
                        "uz": adef["uz"],
                    },
                },
            )
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(ACHIEVEMENT_DEFINITIONS)} GDD Achievements."))

        self._seed_superuser_from_env()

        org_map = {}
        dept_map = {}
        if demo:
            org_map, dept_map = self._seed_demo_orgs_and_admin()

        self._seed_content()

        if demo:
            self._seed_demo_players(org_map, dept_map)
            self.stdout.write(self.style.WARNING("Demo data seeded. Dev admin login: admin / CactusAdmin2026!"))
        self.stdout.write(self.style.SUCCESS("Cactus seed complete."))

    # Superuser from environment (production)
    def _seed_superuser_from_env(self):
        username = os.getenv("DJANGO_SUPERUSER_USERNAME", "").strip()
        password = os.getenv("DJANGO_SUPERUSER_PASSWORD", "")
        if not username or not password:
            return
        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                "email": os.getenv("DJANGO_SUPERUSER_EMAIL", "").strip() or None,
                "display_name": username,
                "is_staff": True,
                "is_superuser": True,
                "role": User.Role.SUPER_ADMIN,
            },
        )
        if created:
            user.set_password(password)
            user.save()
            self.stdout.write(self.style.SUCCESS(f"Superuser '{username}' created."))

    # Demo: organizations, departments and the dev admin
    def _seed_demo_orgs_and_admin(self):
        orgs_spec = [
            ("Kapital Security Bank", "kapital-security-bank", "ORG-KAPITAL", "Commercial Banking"),
            ("Orient Fintech Group", "orient-fintech-group", "ORG-ORIENT", "Digital Payments & Fintech"),
            ("SilkRoad Telecom", "silkroad-telecom", "ORG-SILK", "Telecommunications"),
        ]
        org_map = {}
        dept_map = {}
        for name, slug, code, ind in orgs_spec:
            org, _ = Organization.objects.update_or_create(
                invite_code=code,
                defaults={"name": name, "slug": slug, "industry": ind},
            )
            org_map[code] = org
            for dname in ("Treasury & SWIFT", "IT Security & SOC", "Risk & Compliance", "Retail Operations", "HR & Procurement", "Billing & Fraud"):
                dept, _ = Department.objects.get_or_create(organization=org, name=dname)
                dept_map[(code, dname)] = dept

        if settings.DEBUG or getattr(settings, "TESTING", False):
            admin_user, created = User.objects.get_or_create(
                username="admin",
                defaults={
                    "email": "admin@cactus.uz",
                    "display_name": "Cactus HR Director",
                    "is_staff": True,
                    "is_superuser": True,
                    "role": User.Role.SUPER_ADMIN,
                    "organization": org_map["ORG-KAPITAL"],
                    "department": dept_map[("ORG-KAPITAL", "IT Security & SOC")],
                    "language": "uz",
                },
            )
            if created:
                admin_user.set_password("CactusAdmin2026!")
                admin_user.save()
                PlayerProfile.objects.get_or_create(
                    user=admin_user,
                    defaults={
                        "total_xp": 22000,
                        "current_level": 56,
                        "elo": 1580,
                        "placement_completed_questions": True,
                        "placement_games_played": 5,
                        "total_games": 32,
                        "correct_verdicts": 29,
                        "accuracy_pct": 90.6,
                        "awareness": 34,
                        "intuition": 32,
                        "speed": 30,
                        "resilience": 35,
                        "reputation": 78,
                    },
                )

        return org_map, dept_map

    # Game content: achievements, curriculum, season boss (idempotent)
    def _seed_content(self):
        # Seed 20 Progressive Beginner-to-Pro Scenarios & Deactivate Legacy Slugs
        active_slugs = [s["slug"] for s in PROGRESSIVE_CURRICULUM]
        ScenarioTemplate.objects.exclude(slug__in=active_slugs).update(is_active=False)
        for sdata in PROGRESSIVE_CURRICULUM:
            ScenarioTemplate.objects.update_or_create(
                slug=sdata["slug"],
                defaults={**{k: v for k, v in sdata.items() if k != "slug"}, "is_active": True},
            )
        self.stdout.write(self.style.SUCCESS(f"Seeded {len(PROGRESSIVE_CURRICULUM)} Progressive 3-language Scenarios."))

        # 4b. Season 01 + its Seasonal Final Boss (Reputation 80+), two-month window
        today_d = timezone.localdate()
        start_month = ((today_d.month - 1) // 2) * 2 + 1
        season_start = date(today_d.year, start_month, 1)
        end_month = start_month + 2
        season_end = (
            date(today_d.year + 1, 1, 1) if end_month > 12 else date(today_d.year, end_month, 1)
        ) - timedelta(days=1)
        season1, _ = Season.objects.update_or_create(
            number=1,
            defaults={"name": "Chimera", "starts_on": season_start, "ends_on": season_end},
        )
        boss_data = next(s for s in SCENARIOS_SEED if s["slug"] == "boss-operation-chimera")
        ScenarioTemplate.objects.update_or_create(
            slug=boss_data["slug"],
            defaults={
                **{k: v for k, v in boss_data.items() if k != "slug"},
                "season": season1,
                "is_active": True,
            },
        )
        self.stdout.write(self.style.SUCCESS(f"Seeded Season {season1.number:02d} {season1.name} ({season_start} - {season_end}) boss."))

    # Demo: daily challenge numbers, demo detectives, Hall of Fame and city feed
    def _seed_demo_players(self, org_map, dept_map):
        today = timezone.localdate()
        first_scen = ScenarioTemplate.objects.filter(slug="u1-parcel-fee").first()
        if first_scen:
            DailyChallenge.objects.update_or_create(
                challenge_date=today,
                defaults={"template": first_scen, "total_completions": 47, "avg_score": 142.5},
            )

        # 5. Seed Realistic Leaderboard Detectives, Hall of Fame & City Activity Feed
        hof_ach = Achievement.objects.filter(code="hall_of_fame").first()
        first_ach = Achievement.objects.filter(code="first_blood").first()
        boss_ach = Achievement.objects.filter(code="boss_slayer").first()

        for (uname, dname, ocode, ddept, rep, elo, xp, acc, eye, brain, bolt, shield, is_hof, slayer) in DEMO_DETECTIVES:
            u, u_created = User.objects.get_or_create(
                username=uname,
                defaults={
                    "display_name": dname,
                    "email": f"{uname.lower()}@corporate.uz",
                    "organization": org_map[ocode],
                    "department": dept_map[(ocode, ddept)],
                    "language": "uz",
                    "has_serial_slayer_title": slayer,
                },
            )
            if u_created:
                u.set_password("Detective2026!")
                u.save()

            prof, _ = PlayerProfile.objects.update_or_create(
                user=u,
                defaults={
                    "total_xp": xp,
                    "current_level": min(100, max(10, xp // 1000 + 18)),
                    "elo": elo,
                    "placement_completed_questions": True,
                    "placement_games_played": 5,
                    "total_games": 48 if is_hof else 24,
                    "correct_verdicts": 46 if is_hof else 21,
                    "accuracy_pct": acc,
                    "current_streak": 14 if is_hof else 5,
                    "best_streak": 31 if is_hof else 9,
                    "awareness": eye,
                    "intuition": brain,
                    "speed": bolt,
                    "resilience": shield,
                    "reputation": rep,
                    "reputation_factors": {
                        "accuracy_35": round(rep * 0.35, 1),
                        "difficulty_25": round(rep * 0.25, 1),
                        "consistency_20": round(rep * 0.20, 1),
                        "clues_10": round(rep * 0.10, 1),
                        "community_10": round(rep * 0.10, 1),
                    },
                    "hall_of_fame_unlocked": is_hof,
                    "hall_of_fame_date": timezone.now() if is_hof else None,
                    "hall_of_fame_certificate_id": "CACTUS-HOF-001" if is_hof else "",
                },
            )
            if first_ach:
                UserAchievement.objects.get_or_create(user=u, achievement=first_ach)
            if is_hof and hof_ach:
                UserAchievement.objects.get_or_create(
                    user=u,
                    achievement=hof_ach,
                    defaults={"story_context": {"certificate_id": "CACTUS-HOF-001"}},
                )
            if slayer and boss_ach:
                UserAchievement.objects.get_or_create(user=u, achievement=boss_ach)

        if CityActivity.objects.count() == 0:
            malika = User.objects.filter(username="Malika_Nazarova").first()
            jasur = User.objects.filter(username="Jasur_SecOps").first()
            if malika:
                CityActivity.objects.create(
                    user=malika,
                    organization=malika.organization,
                    event_type="hall_of_fame",
                    headline_en="Malika Nazarova reached Reputation 100 and entered the Cactus Hall of Fame!",
                    headline_ru="Малика Назарова достигла Репутации 100 и вошла в Зал Славы Cactus!",
                    headline_uz="Malika Nazarova Reputatsiya 100 ga chiqib, Cactus Shon-sharaf zaliga kiritildi!",
                    metadata={"rarity": "mythic", "certificate": "CACTUS-HOF-001"},
                )
            if jasur:
                CityActivity.objects.create(
                    user=jasur,
                    organization=jasur.organization,
                    event_type="boss_slain",
                    headline_en="Jasur Rahmatov defeated Seasonal Boss 'Operation Chimera'!",
                    headline_ru="Жасур Рахматов поверг Сезонного Босса Операция Химера!",
                    headline_uz="Jasur Rahmatov Operatsiya Ximera Mavsumiy Bossini fosh etdi!",
                    metadata={"rarity": "legendary", "channel": "document"},
                )

