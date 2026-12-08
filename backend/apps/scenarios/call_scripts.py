"""Fixed scripts of the phone-call tasks.

Phone calls do not use the AI: every caller line is known in advance, so the app ships a
recording of each one (`manage.py record_call_lines`) and plays it the moment the line arrives.

Stage i: `reply_fake` / `reply_real` answers the player's i-th message, `choices` are the
player's suggested lines before that message. The first stage also holds the opening line
(`incoming`). The last reply ends the call. Text in parentheses is a stage direction: it is
shown but not spoken.
"""


def _stages(rows, *, real: bool) -> list[dict]:
    """rows: (choices, reply, reveals_clue_id), the first row also starts with the opening line."""
    stages = []
    for i, row in enumerate(rows):
        if i == 0:
            incoming, choices, reply, clue = row
        else:
            incoming = ""
            choices, reply, clue = row
        last = i == len(rows) - 1
        stages.append(
            {
                "incoming": incoming,
                "pressure_spike": not real and not last,
                "choices": choices,
                "reply_real": reply if real else "",
                "reply_fake": "" if real else reply,
                "reveals_clue_id": clue,
            }
        )
    return stages


CALL_STAGES = {
    "u2-call-sms-code": {
        "real": False,
        "uz": [
            (
                "Alo! Hozir kartangizdan 4 million so'm yechilyapti! To'xtatish uchun sizga borgan SMS kodni tez ayting!",
                ["Haqiqiy bank xodimi hech qachon SMS kod so'ramaydi!", "Go'shakni qo'yib, bankka o'zim tel qilaman."],
                "Go'shakni qo'ysangiz pulingiz yechilib ketadi, tez kodni o'qing!",
                "c2",
            ),
            (
                ["Ismingiz nima? Qaysi bo'limdansiz?", "Ilovada kartam tinch turibdi-ku."],
                "Men Sardor, karta xavfsizligi bo'limidanman. Bank raqami band, shaxsiy telefonimdan qilyapman. Kodni ayting!",
                "c1",
            ),
            (
                ["Kodni hech kimga aytmayman.", "Kartaning orqasidagi raqamga o'zim tel qilaman."],
                "Unda pul ketganiga o'zingiz javob berasiz! Oxirgi marta so'rayapman, kod qani?",
                "",
            ),
            (
                ["Yo'q. Xayr.", "Hozir bankka qo'ng'iroq qilaman."],
                "Mayli, o'zingiz bilasiz... (go'shakni qo'ydi)",
                "",
            ),
        ],
        "ru": [
            (
                "Алло! С вашей карты прямо сейчас списывают 4 миллиона! Быстро назовите код из СМС для отмены!",
                ["Банк никогда не спрашивает СМС-код!", "Я кладу трубку и сам звоню в банк."],
                "Не кладите трубку, деньги уйдут через 20 секунд, говорите код!",
                "c2",
            ),
            (
                ["Как вас зовут? Из какого вы отдела?", "В приложении с картой всё в порядке."],
                "Я Сардор, отдел защиты карт. Линия банка занята, звоню с личного номера. Назовите код!",
                "c1",
            ),
            (
                ["Код я никому не скажу.", "Сам позвоню по номеру на обороте карты."],
                "Тогда за списание отвечаете сами! Последний раз спрашиваю: какой код?",
                "",
            ),
            (
                ["Нет. До свидания.", "Сейчас позвоню в банк."],
                "Ну и ладно, как знаете... (бросил трубку)",
                "",
            ),
        ],
        "en": [
            (
                "Hello! Someone is taking $350 from your card right now! Read me the SMS code to cancel it!",
                ["A real bank never asks for an SMS code!", "I'll hang up and call my bank myself."],
                "If you hang up, the money is gone! Read me the code, quick!",
                "c2",
            ),
            (
                ["What's your name? Which department?", "My banking app shows nothing wrong."],
                "Sardor, card security. The bank line is busy, so I'm on my own phone. Now the code!",
                "c1",
            ),
            (
                ["I won't give the code to anyone.", "I'll call the number on the back of my card."],
                "Then the loss is on you! Last time I'm asking: what's the code?",
                "",
            ),
            (
                ["No. Goodbye.", "I'm calling the bank now."],
                "Fine, have it your way... (hangs up)",
                "",
            ),
        ],
    },
    "u2-call-real-courier": {
        "real": True,
        "uz": [
            (
                "Assalomu alaykum! Ofis eshigi oldidaman, 2 ta bak suv olib keldim. Qorovulxonada qoldiraymi?",
                ["Ha, rahmat, hozir chiqib olamiz!", "Menga SMS kod yubordingizmi?"],
                "Yo'q aka, hech qanday kod kerakmas, buyurtma oldindan to'langan. Eshik yonida qoldirdim!",
                "c2",
            ),
            (
                ["Buyurtma raqami nechchi?", "Qancha to'lashim kerak?"],
                "Buyurtma 408, ertalab ofisdan berilgan. To'lov oldindan qilingan, sizdan hech narsa kerakmas.",
                "c1",
            ),
            (
                ["Kim buyurtma berganini ayta olasizmi?", "Qorovulga qoldiring, rahmat."],
                "Buyurtmada ofis administratori yozilgan. Xohlasangiz, kompaniyamizga tel qilib tekshiring, kutib turaman.",
                "",
            ),
            (
                ["Hammasi joyida, rahmat!", "Yaxshi, hozir tushaman."],
                "Yaxshi, baklarni qorovulxonaga qo'ydim. Ishlaringizga omad!",
                "",
            ),
        ],
        "ru": [
            (
                "Здравствуйте! Я у входа в офис, привёз 2 бутыли воды. Оставить на ресепшене?",
                ["Да, спасибо, сейчас заберём!", "Вы мне СМС-код отправляли?"],
                "Нет, никакой код не нужен, заказ оплачен заранее. Оставил у двери!",
                "c2",
            ),
            (
                ["Какой номер заказа?", "Сколько я должен заплатить?"],
                "Заказ 408, оформлен утром из офиса. Он уже оплачен, от вас ничего не нужно.",
                "c1",
            ),
            (
                ["Кто оформил заказ?", "Оставьте у охраны, спасибо."],
                "В заказе указан администратор офиса. Если хотите, позвоните в нашу службу и проверьте, я подожду.",
                "",
            ),
            (
                ["Всё в порядке, спасибо!", "Хорошо, сейчас спущусь."],
                "Хорошо, бутыли оставил у охраны. Хорошего дня!",
                "",
            ),
        ],
        "en": [
            (
                "Hi! I'm outside reception with your 2 water jugs. Should I leave them at the front desk?",
                ["Yes, thanks, we'll grab them!", "Did you send me an SMS code?"],
                "No code needed at all, the order is prepaid. I've left them by the door!",
                "c2",
            ),
            (
                ["What's the order number?", "How much do I owe?"],
                "Order 408, placed by your office this morning. It's prepaid, you don't owe anything.",
                "c1",
            ),
            (
                ["Who placed the order?", "Leave them with security, thanks."],
                "It says your office manager. Feel free to call our company and check, I'll wait.",
                "",
            ),
            (
                ["All good, thank you!", "Great, I'll come down."],
                "Done, the jugs are with security. Have a good day!",
                "",
            ),
        ],
    },
    "u2-call-relatives-panic": {
        "real": False,
        "uz": [
            (
                "Tez eshiting! Ukangiz mashina urib yubordi! Da'vogar ariza yozmasligi uchun hozir shu kartaga 5 million o'tkazing, hech kimga aytmang!",
                ["Ukamning ismi nima? Hozir o'ziga tel qilaman!", "Pul o'tkazmayman, go'shakni qo'yaman."],
                "O'ziga tel qilmang, telefoni olib qo'yilgan! 5 daqiqada pul tushmasa ish ochiladi!",
                "c2",
            ),
            (
                ["Siz kimsiz? Familiyangiz?", "Ukam hozir qayerda?"],
                "Men tergovchiman, ismimni aytolmayman, bu maxfiy ish. Raqamim yashirin, chunki xizmat telefoni!",
                "c1",
            ),
            (
                ["Ukamga baribir o'zim qo'ng'iroq qilaman.", "Pulni bo'limga o'zim olib boraman."],
                "Hech qayerga bormang, ish ochilib ketadi! Faqat kartaga o'tkazing, raqamini hozir yuboraman!",
                "",
            ),
            (
                ["Pul o'tkazmayman.", "102 ga qo'ng'iroq qilaman."],
                "Keyin afsuslanasiz! (qo'ng'iroq uzildi)",
                "",
            ),
        ],
        "ru": [
            (
                "Слушайте быстро! Ваш брат сбил машину! Чтобы не написали заявление, переведите сейчас 5 миллионов на эту карту и никому ни слова!",
                ["Как зовут моего брата? Я сейчас ему позвоню!", "Денег не переведу, кладу трубку."],
                "Не звоните ему, телефон изъят! Если через 5 минут денег не будет, заведут дело!",
                "c2",
            ),
            (
                ["Кто вы? Ваша фамилия?", "Где сейчас мой брат?"],
                "Я следователь, имя назвать не могу, дело закрытое. Номер скрыт, потому что служебный!",
                "c1",
            ),
            (
                ["Всё равно позвоню брату сам.", "Деньги сам привезу в отдел."],
                "Никуда не ездите, дело уже откроют! Только перевод на карту, номер сейчас пришлю!",
                "",
            ),
            (
                ["Переводить не буду.", "Звоню в 102."],
                "Ещё пожалеете! (звонок оборвался)",
                "",
            ),
        ],
        "en": [
            (
                "Listen fast! Your brother hit a car! Send $400 right now so they don't press charges, don't call anyone!",
                ["What's my brother's name? I'm calling him now!", "I'm not sending money, I'm hanging up."],
                "Don't call him, his phone was taken! No money in 5 minutes and a case is opened!",
                "c2",
            ),
            (
                ["Who are you? Your last name?", "Where is my brother now?"],
                "I'm an investigator, I can't give my name, the case is classified. My number is hidden because it's a work line!",
                "c1",
            ),
            (
                ["I'll call my brother anyway.", "I'll bring the money to the station myself."],
                "Don't go anywhere, the case will be opened! Card transfer only, I'm sending the number now!",
                "",
            ),
            (
                ["I'm not paying.", "I'm calling the police."],
                "You'll regret this! (the call drops)",
                "",
            ),
        ],
    },
    "u2-call-safe-account": {
        "real": False,
        "uz": [
            (
                "Nomingizga onlayn kredit rasmiylashtirilyapti! Pulingizni saqlash uchun hoziroq biz bergan himoyalangan hisobga o'tkazing!",
                ["Markaziy bank odamlarga qo'ng'iroq qilmaydi!", "Himoyalangan hisob, firibgarlar o'ylab topgan yolg'on!"],
                "Gapimga kirmasangiz barcha qarzingiz bo'yningizda qoladi!",
                "c2",
            ),
            (
                ["Qaysi kredit? Men ariza bermaganman.", "Ismingiz va lavozimingiz?"],
                "Alisher, Markaziy bank xavfsizlik xizmati. Ekraningizda bizning raqam chiqyapti-ku, tekshirib ko'ring!",
                "c1",
            ),
            (
                ["Bankimga o'zim borib so'rayman.", "Hisob raqamini ayting-chi?"],
                "Bankka bormang, u yerdagilar ham firibgarlar bilan ishlayapti! Faqat bizga ishoning, vaqt kam!",
                "",
            ),
            (
                ["Hech qayerga pul o'tkazmayman.", "Go'shakni qo'yaman."],
                "Kredit sizga yozilsa, bizdan ko'rmang! (go'shakni qo'ydi)",
                "",
            ),
        ],
        "ru": [
            (
                "На ваше имя оформляют онлайн-кредит! Чтобы сохранить деньги, срочно переведите их на защищённый счёт, который мы дадим!",
                ["Центробанк не звонит людям!", "Защищённый счёт придумали мошенники!"],
                "Не послушаете меня, весь долг повиснет на вас!",
                "c2",
            ),
            (
                ["Какой кредит? Я заявку не подавал.", "Ваше имя и должность?"],
                "Алишер, служба безопасности Центробанка. У вас же на экране наш номер, проверьте!",
                "c1",
            ),
            (
                ["Схожу в свой банк и спрошу.", "Назовите номер счёта."],
                "В банк не ходите, там тоже работают на мошенников! Доверяйте только нам, времени мало!",
                "",
            ),
            (
                ["Никуда переводить не буду.", "Кладу трубку."],
                "Если кредит повесят на вас, пеняйте на себя! (бросил трубку)",
                "",
            ),
        ],
        "en": [
            (
                "Someone is taking out a loan in your name! Transfer your balance to our protected vault account right now!",
                ["The central bank doesn't call people!", "A 'protected account' is a scammer's lie!"],
                "Ignore me and the whole debt is yours!",
                "c2",
            ),
            (
                ["What loan? I never applied.", "Your name and position?"],
                "Alisher, Central Bank security. Our number is right there on your screen, check it!",
                "c1",
            ),
            (
                ["I'll go to my bank and ask.", "Tell me the account number."],
                "Don't go to the bank, the staff there work with the scammers! Trust only us, time is short!",
                "",
            ),
            (
                ["I'm not moving any money.", "I'm hanging up."],
                "If the loan lands on you, don't blame us! (hangs up)",
                "",
            ),
        ],
    },
}


def apply_call_scripts(curriculum: list[dict]) -> None:
    """Puts the fixed scripts into the curriculum entries of the phone-call tasks."""
    for case in curriculum:
        script = CALL_STAGES.get(case["slug"])
        if not script:
            continue
        for lang in ("uz", "ru", "en"):
            case["translations"][lang]["stages"] = _stages(script[lang], real=script["real"])
