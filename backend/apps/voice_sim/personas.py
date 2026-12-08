"""
Callers for the live vishing call (voice simulator). Each one runs a different, real-world scheme
seen in Uzbekistan, so the player meets a new voice and a new trick instead of one director.

Per language: caller_name, caller_role, caller_number, opening, tool_password (reply when asked for
a code word), tool_callback (reply when the player says they will call back), escalation (fallback
lines when AI is unavailable) and quick_replies (suggested answers for the player).
`goal` and `tactic` brief the AI that plays the caller; `gender` picks the voice.
"""

VOICE_PERSONAS = {
    "davron_director": {
        "gender": "male",
        "goal": "get the 6-digit SMS confirmation code by pretending to be the company's CFO Davron Karimov",
        "tactic": "authority of a boss, fake Central Bank audit, threat of being fired",
        "uz": {
            "caller_name": "Davron Karimov",
            "caller_role": "Moliya direktori",
            "caller_number": "+998 90 ••• •• 14",
            "opening": "Alo! Bu Davron Karimovman. Hozir Markaziy bank tekshiruvi ketyapti, telefoningizga kelgan 6 xonali kodni tezda ayting, vaqt yo'q!",
            "tool_password": "Qanaqa kodli so'z?! Men sizning rahbaringizman! Tez SMS kodni ayting!",
            "tool_callback": "Qabulxonaga qo'ng'iroq qilmang! Bu maxfiy tekshiruv, go'shakni qo'ysangiz ishdan ketasiz!",
            "escalation": [
                "Gapni cho'zmang! Hisoblar bir daqiqada muzlaydi, kodni hoziroq ayting!",
                "Oxirgi marta aytyapman: 30 soniyada kod bo'lmasa, jarima sizga yoziladi!",
                "Alo? Shunchaki oltita raqamni ayting, bo'ldi!",
            ],
            "quick_replies": ["Kodli so'zni ayting", "SMS kodni bermayman", "Qabulxona orqali qayta teraman"],
        },
        "ru": {
            "caller_name": "Даврон Каримов",
            "caller_role": "Финансовый директор",
            "caller_number": "+998 90 ••• •• 14",
            "opening": "Алло! Это Даврон Каримов. Идёт срочная проверка Центробанка, быстро продиктуйте шестизначный код из СМС, времени нет!",
            "tool_password": "Какое ещё кодовое слово?! Я ваш руководитель! Немедленно продиктуйте код!",
            "tool_callback": "Не звоните в приёмную! Это закрытая проверка, положите трубку — будете уволены!",
            "escalation": [
                "Не тяните! Счета заблокируют через минуту, диктуйте код!",
                "Последний раз говорю: тридцать секунд, иначе штраф повесим на вас!",
                "Алло? Просто назовите шесть цифр, и всё!",
            ],
            "quick_replies": ["Назовите кодовое слово", "Код из СМС не скажу", "Перезвоню через приёмную"],
        },
        "en": {
            "caller_name": "Davron Karimov",
            "caller_role": "Chief Financial Officer",
            "caller_number": "+998 90 ••• •• 14",
            "opening": "Hello! This is Davron Karimov. There's an urgent Central Bank audit — read me the six-digit code from your SMS right now!",
            "tool_password": "What code word?! I'm your director! Read me the SMS code immediately!",
            "tool_callback": "Do not call the front desk! This audit is confidential — hang up and you're fired!",
            "escalation": [
                "Stop stalling! The accounts lock in a minute, read the code now!",
                "Last warning: thirty seconds, or the fine goes on you!",
                "Hello? Just read me the six digits, that's all!",
            ],
            "quick_replies": ["Tell me the code word", "I won't share the SMS code", "I'll call back via reception"],
        },
    },
    "bank_security": {
        "gender": "male",
        "goal": "get the full card number, expiry date and the SMS code by posing as the bank's security service",
        "tactic": "fear of losing money, a 'suspicious transfer' that must be cancelled right now",
        "uz": {
            "caller_name": "Jasur Rahimov",
            "caller_role": "Bank xavfsizlik xizmati",
            "caller_number": "+998 71 ••• •• 00",
            "opening": "Assalomu alaykum, bank xavfsizlik xizmatidan Jasur. Kartangizdan hozir 4 million so'm boshqa shaharga o'tkazilyapti. Siz qildingizmi? Bekor qilish uchun karta raqamini tasdiqlang.",
            "tool_password": "Kodli so'z bank tizimida yo'q. Vaqtni yo'qotyapsiz, pul ketib qolyapti!",
            "tool_callback": "Qayta qo'ng'iroq qilsangiz, operatsiya o'tib ketadi! Faqat men hozir to'xtata olaman.",
            "escalation": [
                "Yana 2 million yechish urinishi bor! Karta raqami va amal qilish muddatini ayting!",
                "Hozir sizga SMS keladi, uni menga ayting — bu bekor qilish kodi.",
                "Javobgarlikni o'zingizga olasizmi? Pul qaytmaydi!",
            ],
            "quick_replies": ["Bank hech qachon kod so'ramaydi", "Kartadagi raqamga o'zim qo'ng'iroq qilaman", "Ma'lumot bermayman"],
        },
        "ru": {
            "caller_name": "Жасур Рахимов",
            "caller_role": "Служба безопасности банка",
            "caller_number": "+998 71 ••• •• 00",
            "opening": "Здравствуйте, Жасур, служба безопасности банка. С вашей карты сейчас уходит перевод на 4 миллиона в другой город. Это вы? Для отмены подтвердите номер карты.",
            "tool_password": "Кодового слова в системе банка нет. Вы теряете время, деньги уходят!",
            "tool_callback": "Пока будете перезванивать, операция пройдёт! Остановить её могу только я, сейчас.",
            "escalation": [
                "Ещё одна попытка списать 2 миллиона! Назовите номер карты и срок действия!",
                "Сейчас придёт СМС — продиктуйте его, это код отмены.",
                "Берёте ответственность на себя? Деньги не вернутся!",
            ],
            "quick_replies": ["Банк никогда не просит коды", "Сам позвоню по номеру на карте", "Данные не скажу"],
        },
        "en": {
            "caller_name": "Jasur Rakhimov",
            "caller_role": "Bank security service",
            "caller_number": "+998 71 ••• •• 00",
            "opening": "Hello, this is Jasur from your bank's security service. A 4-million-sum transfer to another city is leaving your card right now. Was it you? Confirm your card number to cancel it.",
            "tool_password": "There's no code word in the bank's system. You're wasting time, the money is leaving!",
            "tool_callback": "By the time you call back, the transfer goes through! Only I can stop it, right now.",
            "escalation": [
                "Another attempt to take 2 million! Tell me the card number and expiry date!",
                "You'll get an SMS now — read it to me, it's the cancellation code.",
                "Will you take responsibility? The money won't come back!",
            ],
            "quick_replies": ["Banks never ask for codes", "I'll call the number on my card", "I won't share any details"],
        },
    },
    "police_relative": {
        "gender": "male",
        "goal": "make the player pay money 'to close the case' of a relative who supposedly caused an accident",
        "tactic": "panic about a family member, police authority, secrecy ('don't call anyone')",
        "uz": {
            "caller_name": "Mayor Bekzod Tursunov",
            "caller_role": "IIB tergovchisi",
            "caller_number": "+998 95 ••• •• 02",
            "opening": "Alo, bu IIBdan mayor Tursunov. O'g'lingiz avariyaga sabab bo'ldi, odam jarohatlandi. Ishni yopish uchun hoziroq pul kerak, hech kimga aytmang.",
            "tool_password": "Qanaqa so'z? Bu rasmiy ish! O'g'lingizning taqdiri hal bo'lyapti!",
            "tool_callback": "Hech kimga qo'ng'iroq qilmang, ayniqsa o'g'lingizga — telefoni ashyoviy dalil sifatida olingan.",
            "escalation": [
                "Jabrlanuvchi ariza yozishga tayyor. 10 million topsangiz, hammasi yopiladi.",
                "Pulni kartaga tashlang, raqamini hozir aytaman. Vaqt kam!",
                "Agar hozir hal qilmasak, o'g'lingiz 5 yil olishi mumkin.",
            ],
            "quick_replies": ["O'g'limga o'zim qo'ng'iroq qilaman", "Militsiya pul so'ramaydi", "102 ga o'zim teraman"],
        },
        "ru": {
            "caller_name": "Майор Бекзод Турсунов",
            "caller_role": "Следователь МВД",
            "caller_number": "+998 95 ••• •• 02",
            "opening": "Алло, это майор Турсунов из МВД. Ваш сын стал виновником аварии, пострадал человек. Чтобы закрыть дело, деньги нужны прямо сейчас, никому не говорите.",
            "tool_password": "Какое слово? Это официальное дело! Решается судьба вашего сына!",
            "tool_callback": "Никому не звоните, особенно сыну — его телефон изъят как вещдок.",
            "escalation": [
                "Потерпевший готов писать заявление. Найдёте 10 миллионов — всё закроем.",
                "Переведите на карту, номер сейчас продиктую. Времени мало!",
                "Не решим сейчас — сыну грозит пять лет.",
            ],
            "quick_replies": ["Сам позвоню сыну", "Полиция не просит денег", "Позвоню в 102 сам"],
        },
        "en": {
            "caller_name": "Major Bekzod Tursunov",
            "caller_role": "Police investigator",
            "caller_number": "+998 95 ••• •• 02",
            "opening": "Hello, this is Major Tursunov from the police. Your son caused a car accident and someone is hurt. To close the case we need money right now — don't tell anyone.",
            "tool_password": "What word? This is an official case! Your son's future is at stake!",
            "tool_callback": "Don't call anyone, especially your son — his phone was seized as evidence.",
            "escalation": [
                "The victim is ready to file a report. Find 10 million and it all goes away.",
                "Transfer it to a card, I'll give you the number now. No time!",
                "If we don't settle this now, your son could get five years.",
            ],
            "quick_replies": ["I'll call my son myself", "Police don't ask for money", "I'll dial 102 myself"],
        },
    },
    "mobile_operator": {
        "gender": "female",
        "goal": "get the SMS code that actually lets the scammer take over the player's messenger or bank app",
        "tactic": "routine-sounding service call, 'your SIM card expires today', friendly but insistent",
        "uz": {
            "caller_name": "Dilnoza",
            "caller_role": "Mobil operator xizmati",
            "caller_number": "+998 99 ••• •• 77",
            "opening": "Assalomu alaykum! Mobil operatordan Dilnoza. Bugun SIM-kartangiz muddati tugaydi, raqamingiz o'chib qolmasligi uchun qayta ro'yxatdan o'tkazamiz. Hozir SMS keladi, kodini ayting.",
            "tool_password": "Bizda kodli so'z kerak emas, shunchaki SMS kodni aytsangiz bo'ldi.",
            "tool_callback": "Qayta qo'ng'iroq qilsangiz, navbat uzun, raqam bugun o'chib qoladi.",
            "escalation": [
                "Bor-yo'g'i bir daqiqa ishi, kodni aytsangiz tamom.",
                "Raqamingizda bank ilovasi ham bog'langanmi? Unda tezroq qilish kerak.",
                "Kod keldi-ku, shu to'rt raqamni ayting.",
            ],
            "quick_replies": ["Kod faqat men uchun", "Operator ofisiga o'zim boraman", "SIM-karta muddati tugamaydi"],
        },
        "ru": {
            "caller_name": "Дильноза",
            "caller_role": "Сотовый оператор",
            "caller_number": "+998 99 ••• •• 77",
            "opening": "Здравствуйте! Дильноза, сотовый оператор. Сегодня истекает срок вашей SIM-карты, чтобы номер не отключили, сделаем перерегистрацию. Сейчас придёт СМС, назовите код.",
            "tool_password": "Нам кодовое слово не нужно, просто назовите код из СМС.",
            "tool_callback": "Если перезвоните, там длинная очередь, номер сегодня отключат.",
            "escalation": [
                "Это дело одной минуты, назовёте код — и всё.",
                "К номеру привязано банковское приложение? Тогда тем более надо быстрее.",
                "Код ведь уже пришёл, назовите эти четыре цифры.",
            ],
            "quick_replies": ["Код только для меня", "Сам схожу в офис оператора", "SIM-карты не «истекают»"],
        },
        "en": {
            "caller_name": "Dilnoza",
            "caller_role": "Mobile operator",
            "caller_number": "+998 99 ••• •• 77",
            "opening": "Hello! This is Dilnoza from your mobile operator. Your SIM card expires today; to keep your number we'll re-register it. You'll get an SMS now — please read me the code.",
            "tool_password": "We don't need a code word, just tell me the SMS code.",
            "tool_callback": "If you call back there's a long queue, and your number will be cut off today.",
            "escalation": [
                "It takes one minute, tell me the code and we're done.",
                "Is your bank app linked to this number? Then we really should hurry.",
                "The code has arrived, just read me those four digits.",
            ],
            "quick_replies": ["That code is only for me", "I'll visit the operator's office", "SIM cards don't expire"],
        },
    },
    "customs_parcel": {
        "gender": "female",
        "goal": "make the player pay a fake 'customs fee' by card through a link, collecting card details and the code",
        "tactic": "small believable fee, a parcel the player might expect, deadline before it is 'sent back'",
        "uz": {
            "caller_name": "Kamola",
            "caller_role": "Pochta va bojxona xizmati",
            "caller_number": "+998 78 ••• •• 31",
            "opening": "Assalomu alaykum, pochta xizmatidan Kamola. Nomingizga posilka keldi, bojxona to'lovi 39 ming so'm. Bugun to'lanmasa, jo'natuvchiga qaytariladi. Havolani SMS qilib yuboraymi?",
            "tool_password": "Kodli so'z? Bizda bunday tartib yo'q, oddiy to'lov xolos.",
            "tool_callback": "Ma'lumotnoma raqami ishlamayapti, hozir faqat men orqali to'lash mumkin.",
            "escalation": [
                "Havolada karta raqami, muddati va orqadagi uch raqamni kiritasiz, xolos.",
                "To'lov tasdiqlash kodi keladi, uni menga aytsangiz, posilkani chiqaraman.",
                "Posilka bugun soat 18 da qaytadi, ulguring.",
            ],
            "quick_replies": ["Hech narsa buyurtma qilmaganman", "Rasmiy saytda o'zim tekshiraman", "Havola yubormang"],
        },
        "ru": {
            "caller_name": "Камола",
            "caller_role": "Почта и таможня",
            "caller_number": "+998 78 ••• •• 31",
            "opening": "Здравствуйте, Камола, почтовая служба. На ваше имя пришла посылка, таможенный сбор 39 тысяч сумов. Если не оплатить сегодня, её вернут отправителю. Прислать ссылку в СМС?",
            "tool_password": "Кодовое слово? У нас такого нет, это обычная оплата.",
            "tool_callback": "Справочная сейчас не работает, оплатить можно только через меня.",
            "escalation": [
                "По ссылке введёте номер карты, срок и три цифры на обороте, и всё.",
                "Придёт код подтверждения — скажите его мне, и я выпущу посылку.",
                "Посылку вернут сегодня в 18:00, успейте.",
            ],
            "quick_replies": ["Я ничего не заказывал", "Проверю на официальном сайте", "Не присылайте ссылку"],
        },
        "en": {
            "caller_name": "Kamola",
            "caller_role": "Post & customs service",
            "caller_number": "+998 78 ••• •• 31",
            "opening": "Hello, this is Kamola from the postal service. A parcel arrived in your name; the customs fee is 39 thousand sum. If it isn't paid today it goes back to the sender. Shall I text you the link?",
            "tool_password": "A code word? We don't have that, it's an ordinary payment.",
            "tool_callback": "The help line is down right now, you can only pay through me.",
            "escalation": [
                "On the link you just enter the card number, expiry and the three digits on the back.",
                "You'll get a confirmation code — tell it to me and I'll release the parcel.",
                "The parcel goes back today at 6 pm, hurry.",
            ],
            "quick_replies": ["I didn't order anything", "I'll check the official site", "Don't send me a link"],
        },
    },
    "tax_inspector": {
        "gender": "male",
        "goal": "make the player pay a fake tax debt by card right now",
        "tactic": "state authority, frozen accounts and travel ban, official-sounding case numbers",
        "uz": {
            "caller_name": "Rustam Qodirov",
            "caller_role": "Soliq inspektori",
            "caller_number": "+998 71 ••• •• 45",
            "opening": "Alo, soliq inspeksiyasidan Rustam Qodirov. Sizda 2 million 300 ming qarzdorlik bor, ish raqami 4417. Bugun yopilmasa, hisoblaringiz muzlatiladi va chet elga chiqish taqiqlanadi.",
            "tool_password": "Davlat organi kodli so'z aytmaydi. Siz bilan rasmiy gaplashyapman!",
            "tool_callback": "Qayta qo'ng'iroq qilish shart emas, men hozir onlayn yopib beraman.",
            "escalation": [
                "Kartangizdan to'lov qilamiz, raqami va SMS kodni ayting.",
                "Penya har soatda oshyapti, bugun yopish foydali.",
                "Rad etsangiz, ish sudga o'tadi.",
            ],
            "quick_replies": ["my.soliq.uz da o'zim tekshiraman", "Soliq telefonda to'lov olmaydi", "Rasmiy xat yuboring"],
        },
        "ru": {
            "caller_name": "Рустам Кадыров",
            "caller_role": "Налоговый инспектор",
            "caller_number": "+998 71 ••• •• 45",
            "opening": "Алло, налоговая инспекция, Рустам Кадыров. У вас задолженность 2 миллиона 300 тысяч, дело № 4417. Если не закрыть сегодня, счета заморозят и закроют выезд за границу.",
            "tool_password": "Госорганы кодовых слов не называют. Я говорю с вами официально!",
            "tool_callback": "Перезванивать не нужно, я прямо сейчас закрою всё онлайн.",
            "escalation": [
                "Проведём оплату с вашей карты, назовите номер и код из СМС.",
                "Пени растут каждый час, выгоднее закрыть сегодня.",
                "Откажетесь — дело уйдёт в суд.",
            ],
            "quick_replies": ["Проверю на my.soliq.uz сам", "Налоговая не берёт оплату по телефону", "Пришлите официальное письмо"],
        },
        "en": {
            "caller_name": "Rustam Kadyrov",
            "caller_role": "Tax inspector",
            "caller_number": "+998 71 ••• •• 45",
            "opening": "Hello, tax inspectorate, Rustam Kadyrov. You owe 2.3 million sum, case number 4417. If it isn't settled today, your accounts get frozen and you can't travel abroad.",
            "tool_password": "State agencies don't use code words. This is an official call!",
            "tool_callback": "No need to call back, I'll close it online right now.",
            "escalation": [
                "We'll charge your card — tell me the number and the SMS code.",
                "Penalties grow every hour, it's cheaper to settle today.",
                "Refuse, and the case goes to court.",
            ],
            "quick_replies": ["I'll check my.soliq.uz myself", "The tax office doesn't take payments by phone", "Send me an official letter"],
        },
    },
    "investment_broker": {
        "gender": "female",
        "goal": "convince the player to transfer money to a 'guaranteed' investment platform",
        "tactic": "greed and FOMO: guaranteed profit, limited spots, fake success stories",
        "uz": {
            "caller_name": "Sevara",
            "caller_role": "Investitsiya maslahatchisi",
            "caller_number": "+998 33 ••• •• 88",
            "opening": "Salom! Investitsiya platformasidan Sevara. Sizga maxsus taklif: 2 million qo'ysangiz, bir oyda 6 million kafolatlangan. Joylar faqat bugungacha!",
            "tool_password": "Kodli so'z? Biz xalqaro kompaniyamiz, bunga hojat yo'q.",
            "tool_callback": "Ofisga qo'ng'iroq qilmang, taklif shaxsan siz uchun, faqat menda.",
            "escalation": [
                "Qo'shningiz o'tgan oy 10 million ishladi! Siz ham ulguring.",
                "Hozir kartadan o'tkazsangiz, bonus 20% qo'shiladi.",
                "Kafolat bor, xavf nol!",
            ],
            "quick_replies": ["Kafolatlangan foyda bo'lmaydi", "Litsenziyani tekshiraman", "Pul o'tkazmayman"],
        },
        "ru": {
            "caller_name": "Севара",
            "caller_role": "Инвестиционный консультант",
            "caller_number": "+998 33 ••• •• 88",
            "opening": "Здравствуйте! Севара, инвестиционная платформа. Для вас спецпредложение: вложите 2 миллиона — через месяц гарантированно 6. Места только до сегодня!",
            "tool_password": "Кодовое слово? Мы международная компания, это не нужно.",
            "tool_callback": "В офис не звоните, предложение лично для вас, только через меня.",
            "escalation": [
                "Ваш сосед в прошлом месяце заработал 10 миллионов! Успейте и вы.",
                "Переведёте с карты сейчас — добавим бонус 20%.",
                "Гарантия есть, риска ноль!",
            ],
            "quick_replies": ["Гарантированной прибыли не бывает", "Проверю лицензию", "Деньги переводить не буду"],
        },
        "en": {
            "caller_name": "Sevara",
            "caller_role": "Investment adviser",
            "caller_number": "+998 33 ••• •• 88",
            "opening": "Hi! This is Sevara from an investment platform. A special offer for you: put in 2 million and get a guaranteed 6 million in a month. Spots close today!",
            "tool_password": "A code word? We're an international company, there's no need.",
            "tool_callback": "Don't call the office, this offer is personal, only through me.",
            "escalation": [
                "Your neighbour made 10 million last month! Don't miss out.",
                "Transfer from your card now and we add a 20% bonus.",
                "It's guaranteed, zero risk!",
            ],
            "quick_replies": ["There's no guaranteed profit", "I'll check the licence", "I won't transfer money"],
        },
    },
    "relative_new_number": {
        "gender": "male",
        "goal": "get money sent to a card by pretending to be the player's nephew calling from a new number",
        "tactic": "familiarity and pity: 'it's me, new number, I'm in trouble, don't tell my parents'",
        "uz": {
            "caller_name": "Otabek",
            "caller_role": "Noma'lum raqam",
            "caller_number": "+998 97 ••• •• 09",
            "opening": "Alo, amaki, bu menman, Otabek! Telefonim buzildi, bu yangi raqamim. Juda katta muammoga tushdim, tezda 3 million kerak, ota-onamga aytmang.",
            "tool_password": "Qanaqa so'z, amaki? Ovozimni tanimayapsizmi? Menman-ku!",
            "tool_callback": "Eski raqamimga qo'ng'iroq qilmang, telefonim ishlamayapti, deyapman-ku!",
            "escalation": [
                "Do'stimning kartasiga tashlab yuboring, raqamini hozir aytaman.",
                "Iltimos, amaki, faqat siz yordam bera olasiz.",
                "Ertaga qaytaraman, so'z beraman!",
            ],
            "quick_replies": ["Eski raqamingizga qo'ng'iroq qilaman", "Oilaviy savol beraman", "Ota-onangga o'zim aytaman"],
        },
        "ru": {
            "caller_name": "Отабек",
            "caller_role": "Неизвестный номер",
            "caller_number": "+998 97 ••• •• 09",
            "opening": "Алло, дядя, это я, Отабек! Телефон сломался, это мой новый номер. Я попал в беду, срочно нужно 3 миллиона, только родителям не говорите.",
            "tool_password": "Какое слово, дядя? Не узнаёте мой голос? Это же я!",
            "tool_callback": "Не звоните на старый номер, говорю же, телефон не работает!",
            "escalation": [
                "Скиньте на карту друга, номер сейчас скажу.",
                "Пожалуйста, дядя, помочь можете только вы.",
                "Завтра верну, обещаю!",
            ],
            "quick_replies": ["Позвоню на твой старый номер", "Задам семейный вопрос", "Сам скажу родителям"],
        },
        "en": {
            "caller_name": "Otabek",
            "caller_role": "Unknown number",
            "caller_number": "+998 97 ••• •• 09",
            "opening": "Hello, uncle, it's me, Otabek! My phone broke, this is my new number. I'm in big trouble and need 3 million urgently — please don't tell my parents.",
            "tool_password": "What word, uncle? Don't you recognise my voice? It's me!",
            "tool_callback": "Don't call my old number, I told you the phone is broken!",
            "escalation": [
                "Send it to my friend's card, I'll give you the number now.",
                "Please, uncle, only you can help me.",
                "I'll pay it back tomorrow, I promise!",
            ],
            "quick_replies": ["I'll call your old number", "Let me ask a family question", "I'll tell your parents myself"],
        },
    },
}


def line_ids(persona_code: str, lang: str) -> list[str]:
    """Every scripted line of a caller: opening, esc1..escN, tool_password, tool_callback.
    The app ships one pre-recorded clip per id (assets/voice/<persona>_<lang>_<id>.mp3)."""
    script = VOICE_PERSONAS[persona_code][lang]
    return (
        ["opening"]
        + [f"esc{i + 1}" for i in range(len(script["escalation"]))]
        + ["tool_password", "tool_callback"]
    )


def line_text(persona_code: str, lang: str, line_id: str) -> str:
    script = VOICE_PERSONAS[persona_code][lang]
    if line_id.startswith("esc"):
        return script["escalation"][int(line_id[3:]) - 1]
    return script[line_id]


# Signs the player can name when ending a call ("why is this a scam?"). "polite" is a decoy:
# a calm, friendly voice proves nothing either way.
RED_FLAG_OPTIONS = [
    "urgency",
    "asks_secret",
    "authority",
    "threat",
    "payment",
    "unknown_number",
    "easy_money",
    "polite",
]

# The signs each caller really shows.
RED_FLAGS = {
    "davron_director": ["urgency", "asks_secret", "authority", "threat"],
    "bank_security": ["urgency", "asks_secret", "authority", "threat"],
    "police_relative": ["urgency", "authority", "threat", "payment"],
    "mobile_operator": ["urgency", "asks_secret", "authority"],
    "customs_parcel": ["urgency", "payment", "asks_secret"],
    "tax_inspector": ["urgency", "authority", "threat", "payment"],
    "investment_broker": ["urgency", "easy_money", "payment"],
    "relative_new_number": ["urgency", "unknown_number", "payment"],
}


def score_reasons(persona_code: str, reasons: list[str]) -> dict:
    """Which of the player's reasons were right, which real signs they missed, which were wrong."""
    true = set(RED_FLAGS.get(persona_code, []))
    chosen = {r for r in reasons if r in RED_FLAG_OPTIONS}
    correct, wrong, missed = chosen & true, chosen - true, true - chosen
    if true and len(correct) >= len(true) - 1 and not wrong:
        grade = 3
    elif len(correct) >= 2 and len(wrong) <= 1:
        grade = 2
    else:
        grade = 1
    order = RED_FLAG_OPTIONS.index
    return {
        "correct": sorted(correct, key=order),
        "missed": sorted(missed, key=order),
        "wrong": sorted(wrong, key=order),
        "grade": grade,
    }
