"""Arena cases: an incident, everyone's statement, and the evidence a check reveals.

How a case is solved: the incident leaves out a detail (an amount, a time, a place). Innocent
staff only talk about what they did. The culprit's statement slips and mentions that hidden
detail. A check on the culprit shows the hard evidence.
"""

ARENA_CASES = [
    {
        "code": "swift_heist",
        "title": {"uz": "Tungi SWIFT o'tkazmasi", "ru": "Ночной перевод SWIFT", "en": "Midnight SWIFT wire"},
        "incident": {
            "uz": "Soat 02:14 da bankdan tranzit hisobga katta summa o'tkazildi. Bunday o'tkazmani faqat bitta ichki terminal tasdiqlay oladi. Qaysi terminal va qancha pul ketgani hali e'lon qilinmagan.",
            "ru": "В 02:14 из банка на транзитный счёт ушла крупная сумма. Подтвердить такой перевод может только один внутренний терминал. Какой терминал и сколько денег ушло, пока не объявляли.",
            "en": "At 02:14 a large sum left the bank for a transit account. Only one internal terminal can approve a wire like that. Which terminal, and how much money, has not been announced yet.",
        },
        "evidence": {
            "uz": "Kirish jurnali: {target} ning kartasi 01:50 da 3-qavat eshigini ochgan, terminaldagi sessiya 18 daqiqa faol bo'lgan.",
            "ru": "Журнал доступа: пропуск {target} открыл дверь 3-го этажа в 01:50, сессия на терминале была активна 18 минут.",
            "en": "Access log: {target}'s badge opened the 3rd-floor door at 01:50 and the terminal session stayed active for 18 minutes.",
        },
        "innocent_alibis": [
            {
                "uz": "Soat 21:00 da ofisdan chiqdim, turniket jurnalida vaqtim bor.",
                "ru": "Я вышел из офиса в 21:00, отметка есть в журнале турникета.",
                "en": "I badged out at 21:00. The turnstile log has the time.",
            },
            {
                "uz": "Tun bo'yi server xonasida navbatchilikda edim, u yerdagi kamera meni ko'rsatadi.",
                "ru": "Всю ночь дежурил в серверной, камера там меня видит.",
                "en": "I was on duty in the server room all night. The camera there shows me.",
            },
            {
                "uz": "Uyda edim, VPN ulanishim soat 02:00 da uzilgan.",
                "ru": "Был дома, моё VPN-соединение закрылось в 02:00.",
                "en": "I was at home. My VPN session closed at 02:00.",
            },
        ],
        "fraudster_alibis": [
            {
                "uz": "Tun bo'yi uyda hisobot yozdim. 3-qavatdagi terminalga yaqinlashmadim ham, 45 ming dollarni kim jo'natganini bilmayman.",
                "ru": "Всю ночь писал отчёт дома. К терминалу на 3-м этаже даже не подходил, кто отправил 45 тысяч долларов, не знаю.",
                "en": "I wrote reports at home all night. I never went near the 3rd-floor terminal, and I have no idea who sent the 45 thousand dollars.",
            },
            {
                "uz": "Kechqurun ishni tugatib ketdim. Bir narsani aytaman: 3-qavatda kechasi hech kim bo'lmaydi.",
                "ru": "Вечером закончил и ушёл. Скажу одно: на 3-м этаже ночью никого не бывает.",
                "en": "I finished in the evening and left. One thing I can tell you: nobody is ever on the 3rd floor at night.",
            },
        ],
    },
    {
        "code": "vendor_iban",
        "title": {"uz": "Almashtirilgan IBAN", "ru": "Подмена счёта поставщика", "en": "Swapped vendor IBAN"},
        "incident": {
            "uz": "Tushlik paytida pudratchining bank rekvizitlari begona hisobga almashtirildi. O'zgarish ichki ERP kaliti bilan imzolangan. Aniq vaqti hali aytilmagan.",
            "ru": "Во время обеда реквизиты подрядчика заменили на чужой счёт. Изменение подписано внутренним ключом ERP. Точное время пока не называли.",
            "en": "During lunch a contractor's bank details were switched to an outside account, signed with an internal ERP key. The exact time has not been shared.",
        },
        "evidence": {
            "uz": "ERP jurnali: rekvizitlar 13:20 da {target} ning kaliti bilan ikki marta tahrirlangan.",
            "ru": "Журнал ERP: реквизиты дважды изменены ключом {target} в 13:20.",
            "en": "ERP log: the bank details were edited twice with {target}'s key at 13:20.",
        },
        "innocent_alibis": [
            {
                "uz": "13:00 dan 14:00 gacha mijoz bilan Zoom uchrashuvida edim, yozuvi saqlangan.",
                "ru": "С 13:00 до 14:00 вёл звонок с клиентом в Zoom, запись сохранена.",
                "en": "From 13:00 to 14:00 I hosted a recorded Zoom call with a client.",
            },
            {
                "uz": "ERPda rekvizitlarni tahrirlash huquqim yo'q, faqat ko'rish rejimida ishlayman.",
                "ru": "У меня нет прав менять реквизиты в ERP, доступ только на чтение.",
                "en": "My ERP account is read-only. I can't edit bank details.",
            },
            {
                "uz": "Tushlikda hamkasblar bilan oshxonada edim, noutbukim qulflangan qolgan.",
                "ru": "В обед сидел с коллегами в столовой, ноутбук оставался заблокированным.",
                "en": "I had lunch in the cafeteria with colleagues. My laptop stayed locked.",
            },
        ],
        "fraudster_alibis": [
            {
                "uz": "13:20 da men faqat tizim yangilanishini tekshirayotgan edim, rekvizitlarga tegmadim.",
                "ru": "В 13:20 я только проверял обновление системы, реквизиты не трогал.",
                "en": "At 13:20 I was only checking a system update. I didn't touch the bank details.",
            },
            {
                "uz": "Tushlikda ofisda qoldim. Rostini aytsam, eski IBAN baribir noto'g'ri edi, men buni oldin aytgandim.",
                "ru": "В обед оставался в офисе. Честно говоря, старый IBAN всё равно был неверный, я об этом предупреждал.",
                "en": "I stayed in the office over lunch. To be honest, the old IBAN was wrong anyway. I had flagged it before.",
            },
        ],
    },
    {
        "code": "db_export",
        "title": {"uz": "Mijozlar bazasi sizib chiqdi", "ru": "Утечка базы клиентов", "en": "Client database leak"},
        "incident": {
            "uz": "Kechqurun VIP mijozlar ro'yxati faylga yuklab olinib, tashqi pochtaga yuborildi. Fayl hajmi va yuborilgan vaqt hali ma'lum qilinmagan.",
            "ru": "Вечером список VIP-клиентов выгрузили в файл и отправили на внешнюю почту. Размер файла и время отправки пока не сообщали.",
            "en": "In the evening the VIP client list was exported to a file and sent to an outside mailbox. The file size and the time it was sent have not been shared.",
        },
        "evidence": {
            "uz": "Pochta shlyuzi: 19:40 da {target} ning hisobidan 14 MB CSV fayl tashqi manzilga yuborilgan.",
            "ru": "Почтовый шлюз: в 19:40 с учётной записи {target} на внешний адрес ушёл CSV-файл на 14 МБ.",
            "en": "Mail gateway: at 19:40 a 14 MB CSV file went from {target}'s account to an outside address.",
        },
        "innocent_alibis": [
            {
                "uz": "18:30 da smenam tugab, hisobimdan chiqib ketdim.",
                "ru": "В 18:30 закончил смену и вышел из учётной записи.",
                "en": "My shift ended at 18:30 and I signed out.",
            },
            {
                "uz": "CRMga kirishim faqat kredit bo'limi bilan cheklangan, VIP ro'yxat menga yopiq.",
                "ru": "Мой доступ к CRM ограничен кредитным отделом, VIP-база для меня закрыта.",
                "en": "My CRM access covers retail loans only. The VIP list is closed to me.",
            },
            {
                "uz": "19:30 dan 20:15 gacha xavfsizlik yig'ilishida edim.",
                "ru": "С 19:30 до 20:15 был на совещании службы безопасности.",
                "en": "From 19:30 to 20:15 I was at the security briefing.",
            },
        ],
        "fraudster_alibis": [
            {
                "uz": "Men faqat oylik hisobot uchun kichik jadval oldim. 14 megabaytlik faylni men yubormaganman.",
                "ru": "Я брал только маленькую таблицу для отчёта. Файл на 14 мегабайт отправлял не я.",
                "en": "I only pulled a small table for the monthly report. I didn't send any 14-megabyte file.",
            },
            {
                "uz": "19:40 da allaqachon uyga ketayotgan edim, taksi chekim bor.",
                "ru": "В 19:40 я уже ехал домой, у меня есть чек такси.",
                "en": "By 19:40 I was already on my way home. I have the taxi receipt.",
            },
        ],
    },
    {
        "code": "payroll_ghost",
        "title": {"uz": "Ro'yxatdagi arvoh xodim", "ru": "Сотрудник-призрак в ведомости", "en": "The ghost on the payroll"},
        "incident": {
            "uz": "Uch oy davomida maosh ro'yxatida hech kim tanimaydigan xodim bor edi. Uning oyligi har oy bitta kartaga tushgan. Karta qaysi bankda va jami qancha pul ketgani hali aytilmagan.",
            "ru": "Три месяца в зарплатной ведомости числился сотрудник, которого никто не знает. Его зарплата каждый месяц уходила на одну карту. В каком банке карта и сколько всего ушло, пока не сообщали.",
            "en": "For three months the payroll listed an employee nobody has ever met. Every salary went to the same card. Which bank the card is with, and how much was paid in total, has not been shared.",
        },
        "evidence": {
            "uz": "Kadrlar tizimi: arvoh xodimni {target} ning logini qo'shgan, karta esa uning qarindoshi nomiga ochilgan.",
            "ru": "Кадровая система: «призрака» добавил логин {target}, а карта оформлена на его родственника.",
            "en": "HR system: {target}'s login added the ghost employee, and the card belongs to their relative.",
        },
        "innocent_alibis": [
            {
                "uz": "Men faqat ishga qabul suhbatlarini o'tkazaman, maosh ro'yxatiga kirishim yo'q.",
                "ru": "Я провожу только собеседования, доступа к ведомости у меня нет.",
                "en": "I only run job interviews. I have no access to payroll.",
            },
            {
                "uz": "Har oy ro'yxatni direktor bilan imzolaymiz, men faqat jami summani tekshiraman.",
                "ru": "Каждый месяц подписываем ведомость с директором, я сверяю только итог.",
                "en": "I sign the payroll with the director every month. I only check the total.",
            },
            {
                "uz": "Yanvardan beri ta'tilda edim, o'tgan hafta ishga qaytdim.",
                "ru": "С января я была в отпуске, вернулась на прошлой неделе.",
                "en": "I was on leave from January and came back last week.",
            },
        ],
        "fraudster_alibis": [
            {
                "uz": "Bu ismni birinchi marta eshityapman. Uning kartasi Kapitalbankda ekanini ham bilmasdim.",
                "ru": "Впервые слышу это имя. Я даже не знал, что его карта в Капиталбанке.",
                "en": "First time I hear that name. I didn't even know his card was with Kapitalbank.",
            },
            {
                "uz": "Ro'yxatni men tuzaman, lekin har bir ismni tekshirishga vaqtim yo'q. Uch oyda 18 million ba'zilar uchun katta pul emas.",
                "ru": "Ведомость составляю я, но проверять каждое имя некогда. 18 миллионов за три месяца для кого-то не такие уж деньги.",
                "en": "I build the payroll, but I can't check every name. 18 million over three months isn't much money for some people.",
            },
        ],
    },
    {
        "code": "sim_swap",
        "title": {"uz": "SIM-karta almashtirildi", "ru": "Перевыпуск SIM-карты", "en": "The SIM swap"},
        "incident": {
            "uz": "Aloqa do'konida mijozning SIM-kartasi pasportsiz qayta chiqarildi. Bir soatdan keyin uning bank ilovasidan pul yechildi. Qaysi kassada va qachon qilingani hali noma'lum.",
            "ru": "В салоне связи SIM-карту клиента перевыпустили без паспорта. Через час с его банковского приложения списали деньги. На какой кассе и когда это сделали, пока неизвестно.",
            "en": "At a phone shop a customer's SIM was reissued without a passport check. An hour later money left his banking app. Which counter did it, and when, is still unknown.",
        },
        "evidence": {
            "uz": "Do'kon jurnali: SIM 18:05 da {target} ning kassasida pasport skanisiz qayta chiqarilgan.",
            "ru": "Журнал салона: SIM перевыпущена в 18:05 на кассе {target} без скана паспорта.",
            "en": "Shop log: the SIM was reissued at 18:05 at {target}'s counter with no passport scan.",
        },
        "innocent_alibis": [
            {
                "uz": "Bugun faqat telefon sotdim, SIM chiqarish dasturiga kirmadim.",
                "ru": "Сегодня я только продавал телефоны, в программу выпуска SIM не заходил.",
                "en": "Today I only sold phones. I never opened the SIM issuing software.",
            },
            {
                "uz": "Kechki smenaga 19:00 da keldim, jurnalda vaqtim yozilgan.",
                "ru": "На вечернюю смену пришёл в 19:00, время есть в журнале.",
                "en": "I started the evening shift at 19:00. The log has my time.",
            },
            {
                "uz": "Men har doim pasport nusxasini tizimga yuklayman, buni istalgan buyurtmamda ko'rasiz.",
                "ru": "Я всегда загружаю копию паспорта, это видно в любом моём заказе.",
                "en": "I always upload a passport copy. You'll see it in any of my orders.",
            },
        ],
        "fraudster_alibis": [
            {
                "uz": "Soat oltidan keyin kassamga hech kim kelmadi, 18:05 da men tanaffusda edim.",
                "ru": "После шести ко мне на кассу никто не подходил, в 18:05 я был на перерыве.",
                "en": "Nobody came to my counter after six. At 18:05 I was on my break.",
            },
            {
                "uz": "Bizda pasportsiz SIM berilmaydi, qoida qat'iy. Doimiy mijozlarga ba'zan istisno bo'ladi, xolos.",
                "ru": "Без паспорта SIM не выдаём, правило строгое. Ну, постоянным клиентам иногда делают исключение.",
                "en": "We never issue SIMs without a passport, the rule is strict. Regulars sometimes get an exception, that's all.",
            },
        ],
    },
    {
        "code": "phantom_refunds",
        "title": {"uz": "Soxta qaytarimlar", "ru": "Фальшивые возвраты", "en": "Phantom refunds"},
        "incident": {
            "uz": "Internet-do'konda bir hafta ichida hech kim qaytarmagan tovarlar uchun pul qaytarildi. Hammasi bitta kartaga tushgan. Qaytarimlar soni va vaqti hali aytilmagan.",
            "ru": "В интернет-магазине за неделю провели возвраты за товары, которые никто не возвращал. Всё ушло на одну карту. Сколько было возвратов и когда, пока не говорили.",
            "en": "Over one week an online shop refunded orders nobody ever sent back. All the money went to one card. How many refunds and at what time has not been shared.",
        },
        "evidence": {
            "uz": "To'lov tizimi: 23 ta qaytarim {target} ning operator hisobidan, hammasi kechasi 23:00 dan keyin qilingan.",
            "ru": "Платёжная система: 23 возврата проведены с учётной записи {target}, все после 23:00.",
            "en": "Payment system: 23 refunds came from {target}'s operator account, all after 23:00.",
        },
        "innocent_alibis": [
            {
                "uz": "Men omborda ishlayman, to'lov paneliga kirishim yo'q.",
                "ru": "Я работаю на складе, доступа к платёжной панели нет.",
                "en": "I work in the warehouse. I have no access to the payment panel.",
            },
            {
                "uz": "Qaytarimni faqat omborchi tasdiqlagandan keyin qilaman, har birida tasdiq bor.",
                "ru": "Возврат провожу только после подтверждения склада, у каждого есть отметка.",
                "en": "I only refund after the warehouse confirms. Every one has that sign-off.",
            },
            {
                "uz": "O'tgan hafta kasal edim, shifokor ma'lumotnomasi bor.",
                "ru": "На прошлой неделе я болел, есть справка от врача.",
                "en": "I was ill last week. I have a doctor's note.",
            },
        ],
        "fraudster_alibis": [
            {
                "uz": "Men kunduzi ishlayman, kechasi qilingan qaytarimlarga aloqam yo'q.",
                "ru": "Я работаю днём, к ночным возвратам отношения не имею.",
                "en": "I work days. Refunds made at night have nothing to do with me.",
            },
            {
                "uz": "Bitta kartaga 23 marta qaytarim bo'lsa, bu tizim xatosi. Odam bunday qilmaydi.",
                "ru": "Если на одну карту 23 возврата, это сбой системы. Человек так не сделает.",
                "en": "23 refunds to one card is a system bug. No person would do that.",
            },
        ],
    },
    {
        "code": "gift_cards",
        "title": {"uz": "Direktor nomidan sovg'a kartalari", "ru": "Подарочные карты «для директора»", "en": "Gift cards for the boss"},
        "incident": {
            "uz": "Ofisdan kimdir direktor nomidan kelgan xat bo'yicha sovg'a kartalari sotib olib, kodlarini tashqi manzilga yubordi. Nechta karta olingani va xat qaysi manzildan kelgani tekshirilmoqda.",
            "ru": "Кто-то в офисе по письму «от директора» купил подарочные карты и отправил их коды на внешний адрес. Сколько карт купили и с какого адреса пришло письмо, ещё проверяют.",
            "en": "Someone in the office bought gift cards after an email 'from the director' and sent the codes to an outside address. How many cards, and which address the email came from, is still being checked.",
        },
        "evidence": {
            "uz": "Pochta serveri: direktor nomidagi xat {target} ning shaxsiy manzilidan yuborilgan, kodlar ham shu manzilga qaytgan.",
            "ru": "Почтовый сервер: письмо «директора» отправлено с личного адреса {target}, туда же вернулись коды.",
            "en": "Mail server: the 'director' email came from {target}'s personal address, and the codes went back to it.",
        },
        "innocent_alibis": [
            {
                "uz": "Xatni ko'rdim, lekin direktorga qo'ng'iroq qildim. U bunday narsa so'ramaganini aytdi.",
                "ru": "Я видел письмо, но позвонил директору. Он сказал, что ничего такого не просил.",
                "en": "I saw the email but called the director. He said he never asked for that.",
            },
            {
                "uz": "Menda xarid huquqi yo'q, korporativ karta faqat ofis menejerida.",
                "ru": "У меня нет права на покупки, корпоративная карта только у офис-менеджера.",
                "en": "I can't make purchases. Only the office manager has the company card.",
            },
            {
                "uz": "O'sha kuni filialda inventarizatsiya qildim, ofisda bo'lmadim.",
                "ru": "В тот день я был на инвентаризации в филиале, в офисе не был.",
                "en": "That day I was doing stocktaking at the branch, not in the office.",
            },
        ],
        "fraudster_alibis": [
            {
                "uz": "Direktor qirqta kartani shoshilinch so'rasa, savol berish noqulay-da.",
                "ru": "Если директор срочно просит сорок карт, задавать вопросы неудобно.",
                "en": "When the director urgently asks for forty cards, it feels awkward to ask questions.",
            },
            {
                "uz": "Xat odatdagidek edi, imzosi ham bor. Gmail'dan kelgani menga g'alati tuyulmadi.",
                "ru": "Письмо было обычное, с подписью. То, что оно с Gmail, мне странным не показалось.",
                "en": "The email looked normal and had a signature. It coming from Gmail didn't seem odd to me.",
            },
        ],
    },
    {
        "code": "atm_skimmer",
        "title": {"uz": "Bankomatdagi skimmer", "ru": "Скиммер в банкомате", "en": "The ATM skimmer"},
        "incident": {
            "uz": "Filial bankomatiga skimmer o'rnatilgan va ikki kun davomida karta ma'lumotlari o'g'irlangan. O'sha kuni kamera bir muddat o'chgan, qancha vaqtga ekani hali aytilmagan.",
            "ru": "В банкомат филиала поставили скиммер, два дня крали данные карт. В тот день камера на время отключалась, на сколько, пока не сообщали.",
            "en": "A skimmer was fitted to the branch ATM and card data was stolen for two days. The camera went off for a while that day. For how long has not been shared.",
        },
        "evidence": {
            "uz": "Xizmat jurnali: bankomat qopqog'i {target} ning kaliti bilan ochilgan, aynan o'sha paytda kamera 12 daqiqaga o'chirilgan.",
            "ru": "Сервисный журнал: крышку банкомата открыли ключом {target}, и ровно тогда камеру отключили на 12 минут.",
            "en": "Service log: the ATM cover was opened with {target}'s key, right when the camera was switched off for 12 minutes.",
        },
        "innocent_alibis": [
            {
                "uz": "Bankomatga xizmat ko'rsatish menga topshirilmagan, kalit faqat texnikda.",
                "ru": "Обслуживание банкомата не моя работа, ключ только у техника.",
                "en": "Servicing the ATM isn't my job. Only the technician has the key.",
            },
            {
                "uz": "O'sha kunlari kassada edim, kassa jurnalida har bir operatsiyam bor.",
                "ru": "В те дни я сидел на кассе, каждая моя операция есть в журнале.",
                "en": "I was at the till those days. Every transaction of mine is in the log.",
            },
            {
                "uz": "Men qo'riqchiman, har soatda aylanib chiqaman va buni daftarga yozaman.",
                "ru": "Я охранник, каждый час делаю обход и записываю его в журнал.",
                "en": "I'm the guard. I do a round every hour and write it down.",
            },
        ],
        "fraudster_alibis": [
            {
                "uz": "Kamera 12 daqiqa o'chgan bo'lsa, bu tok uzilishi bo'lsa kerak.",
                "ru": "Если камера не работала 12 минут, наверное, отключали свет.",
                "en": "If the camera was off for 12 minutes, it was probably a power cut.",
            },
            {
                "uz": "Men bankomatni faqat pul solganda ochaman, karta o'quvchi qismiga qaramayman ham.",
                "ru": "Я открываю банкомат только для загрузки денег, на картридер даже не смотрю.",
                "en": "I only open the ATM to load cash. I don't even look at the card reader.",
            },
        ],
    },
    {
        "code": "loan_fake_passport",
        "title": {"uz": "Begona pasportga kredit", "ru": "Кредит на чужой паспорт", "en": "A loan on someone else's passport"},
        "incident": {
            "uz": "Mikrokredit tashkilotida boshqa odamning pasporti bilan 30 million so'm kredit berildi. Ariza qaysi xodim orqali o'tgani va unda nimalar yetishmagani tekshirilmoqda.",
            "ru": "В микрокредитной организации выдали кредит на 30 миллионов сумов по чужому паспорту. Через кого прошла заявка и чего в ней не хватало, ещё проверяют.",
            "en": "A microfinance office gave a 30 million sum loan on someone else's passport. Which employee handled the application, and what was missing from it, is still being checked.",
        },
        "evidence": {
            "uz": "Kredit tizimi: ariza {target} ning hisobidan kiritilgan, pasport skani tahrirlangan, mijoz videosi yuklanmagan.",
            "ru": "Кредитная система: заявку внёс {target}, скан паспорта отредактирован, видео клиента не загружено.",
            "en": "Loan system: {target} entered the application, the passport scan was edited, and no client video was uploaded.",
        },
        "innocent_alibis": [
            {
                "uz": "Men faqat garovli kreditlar bilan ishlayman, bunday arizalar menga kelmaydi.",
                "ru": "Я работаю только с залоговыми кредитами, такие заявки ко мне не попадают.",
                "en": "I only handle secured loans. Applications like this never reach me.",
            },
            {
                "uz": "Har bir mijozni videoga olaman, yozuvlarim tizimda bor.",
                "ru": "Каждого клиента снимаю на видео, все записи есть в системе.",
                "en": "I record a video of every client. All of them are in the system.",
            },
            {
                "uz": "O'sha hafta o'qishda edim, sertifikatim bor.",
                "ru": "Ту неделю я был на обучении, есть сертификат.",
                "en": "I was on a training course that week. I have the certificate.",
            },
        ],
        "fraudster_alibis": [
            {
                "uz": "Video yuklash shart emas, bu shunchaki tavsiya. Ko'pchilik yuklamaydi.",
                "ru": "Загружать видео не обязательно, это просто рекомендация. Многие не загружают.",
                "en": "Uploading a video isn't required, it's only a recommendation. Lots of people skip it.",
            },
            {
                "uz": "Pasportdagi rasm biroz xira edi, lekin bunday narsa tez-tez bo'lib turadi.",
                "ru": "Фото в паспорте было мутноватое, но такое часто бывает.",
                "en": "The passport photo was a bit blurry, but that happens all the time.",
            },
        ],
    },
    {
        "code": "crypto_wallet",
        "title": {"uz": "Bo'shatilgan kripto hamyon", "ru": "Опустошённый криптокошелёк", "en": "The drained crypto wallet"},
        "incident": {
            "uz": "Kompaniyaning kripto hamyonidagi barcha mablag' tunda boshqa manzilga o'tkazildi. Hamyonni tiklash so'zlari ofis seyfida qog'ozda saqlanardi. Seyf qachon ochilgani hali aytilmagan.",
            "ru": "Ночью все средства с криптокошелька компании ушли на другой адрес. Фраза восстановления хранилась на бумаге в офисном сейфе. Когда открывали сейф, пока не сообщали.",
            "en": "Overnight every coin in the company's crypto wallet was moved to another address. The recovery phrase was kept on paper in the office safe. When the safe was opened has not been shared.",
        },
        "evidence": {
            "uz": "Seyf jurnali: seyf 23:10 da {target} ning kodi bilan ochilgan, 7 daqiqadan keyin hamyon bo'shatilgan.",
            "ru": "Журнал сейфа: сейф открыт кодом {target} в 23:10, через 7 минут кошелёк опустел.",
            "en": "Safe log: the safe was opened with {target}'s code at 23:10. Seven minutes later the wallet was empty.",
        },
        "innocent_alibis": [
            {
                "uz": "Seyf kodi menda yo'q, uni faqat ikki kishi biladi.",
                "ru": "Кода от сейфа у меня нет, его знают только двое.",
                "en": "I don't have the safe code. Only two people know it.",
            },
            {
                "uz": "Kechasi uyda edim, telefonim tun bo'yi uydagi Wi-Fi'ga ulangan.",
                "ru": "Ночью был дома, телефон всю ночь был подключён к домашнему Wi-Fi.",
                "en": "I was home that night. My phone stayed on the home Wi-Fi the whole time.",
            },
            {
                "uz": "Bu hamyonni hech qachon ishlatmaganman, men buxgalteriyada ishlayman.",
                "ru": "Я этим кошельком никогда не пользовался, я работаю в бухгалтерии.",
                "en": "I've never used that wallet. I work in accounting.",
            },
        ],
        "fraudster_alibis": [
            {
                "uz": "Seyfni oxirgi marta kechqurun soat o'n birlarda ko'rganman, hammasi joyida edi.",
                "ru": "Последний раз видел сейф около одиннадцати вечера, всё было на месте.",
                "en": "The last time I saw the safe was around eleven at night, and everything was fine.",
            },
            {
                "uz": "O'n ikki so'zni qog'ozda saqlash xato edi, men buni oldin aytgandim.",
                "ru": "Хранить двенадцать слов на бумаге было ошибкой, я говорил об этом.",
                "en": "Keeping those twelve words on paper was a mistake. I said so before.",
            },
        ],
    },
    {
        "code": "cafe_qr",
        "title": {"uz": "Kafedagi soxta QR kodlar", "ru": "Поддельные QR-коды в кафе", "en": "Fake QR codes at the café"},
        "incident": {
            "uz": "Kafe stollaridagi to'lov QR kodlari soxtasiga almashtirildi va bir kun davomida to'lovlar begona hisobga tushdi. Nechta stiker almashtirilgani va qachon ekani hali aniqlanmagan.",
            "ru": "QR-коды для оплаты на столах кафе подменили, и весь день деньги шли на чужой счёт. Сколько наклеек заменили и когда, пока не выяснили.",
            "en": "The payment QR codes on the café tables were swapped for fake ones, and for a whole day payments went to a stranger's account. How many stickers were swapped, and when, is still unknown.",
        },
        "evidence": {
            "uz": "Kamera: ochilishdan oldin 07:40 da {target} stollarga yangi stikerlar yopishtirgan, printer jurnalida 15 ta QR chop etilgan.",
            "ru": "Камера: в 07:40, до открытия, {target} клеил на столы новые наклейки, в журнале принтера 15 QR-кодов.",
            "en": "Camera: at 07:40, before opening, {target} stuck new stickers on the tables. The printer log shows 15 QR codes.",
        },
        "innocent_alibis": [
            {
                "uz": "Men kechki smenada ishlayman, kafe ochilgandan ancha keyin keldim.",
                "ru": "Я работаю в вечернюю смену и пришёл намного позже открытия.",
                "en": "I work the evening shift and arrived long after opening.",
            },
            {
                "uz": "Men faqat oshxonada ishlayman, zalga chiqmayman.",
                "ru": "Я работаю только на кухне, в зал не выхожу.",
                "en": "I only work in the kitchen. I never go out to the tables.",
            },
            {
                "uz": "Kassani har kuni men yopaman. Kecha tushum kam bo'lganini birinchi bo'lib men aytdim.",
                "ru": "Кассу каждый день закрываю я. Это я первым сказал, что вчера выручка была меньше.",
                "en": "I close the till every day. I was the first to say takings were low yesterday.",
            },
        ],
        "fraudster_alibis": [
            {
                "uz": "Ertalab stollarni artdim, xolos. O'n beshta stikerni almashtirishga vaqtim bo'lmasdi.",
                "ru": "Утром я только протёр столы. Поменять пятнадцать наклеек я бы не успел.",
                "en": "I only wiped the tables in the morning. I wouldn't have had time to swap fifteen stickers.",
            },
            {
                "uz": "Yangi QR kodlar eskisidan ancha aniq chiqqan, buni mijozlar ham aytdi.",
                "ru": "Новые QR-коды напечатаны куда чётче старых, клиенты тоже это заметили.",
                "en": "The new QR codes print much sharper than the old ones. Customers noticed too.",
            },
        ],
    },
    {
        "code": "courier_receipts",
        "title": {"uz": "Kuryer va soxta cheklar", "ru": "Курьер и фальшивые чеки", "en": "The courier's fake receipts"},
        "incident": {
            "uz": "Naqd pulga yetkazilgan buyurtmalarning bir qismi puli kassaga tushmadi. Mijozlardagi cheklar haqiqiyga o'xshaydi, lekin tizimda yo'q. Nechta buyurtma ekani hali aytilmagan.",
            "ru": "Часть заказов с оплатой наличными не дошла до кассы. Чеки у клиентов выглядят настоящими, но в системе их нет. Сколько заказов, пока не говорили.",
            "en": "Money from some cash-on-delivery orders never reached the till. The customers' receipts look real but aren't in the system. How many orders has not been shared.",
        },
        "evidence": {
            "uz": "Marshrut jurnali: yo'qolgan 9 ta buyurtmaning barchasi {target} ning marshrutida, cheklar uning planshetidagi eski ilovadan chiqarilgan.",
            "ru": "Журнал маршрутов: все 9 пропавших заказов на маршруте {target}, чеки напечатаны из старого приложения на его планшете.",
            "en": "Route log: all 9 missing orders were on {target}'s route, and the receipts came from an old app on their tablet.",
        },
        "innocent_alibis": [
            {
                "uz": "Men faqat karta orqali to'lanadigan buyurtmalarni olib boraman.",
                "ru": "Я вожу только заказы с оплатой картой.",
                "en": "I only deliver orders paid by card.",
            },
            {
                "uz": "Har bir chekim tizimga o'zi tushadi, tekshirib ko'ring.",
                "ru": "Каждый мой чек сам попадает в систему, проверьте.",
                "en": "Every receipt I print lands in the system automatically. Check it.",
            },
            {
                "uz": "O'sha kuni mashinam ta'mirda edi, ishga chiqmadim.",
                "ru": "В тот день машина была в ремонте, я не выходил на линию.",
                "en": "My car was in the garage that day. I didn't work.",
            },
        ],
        "fraudster_alibis": [
            {
                "uz": "To'qqizta buyurtma uchun hammasini menga yuklash adolatdan emas.",
                "ru": "Вешать на меня все девять заказов несправедливо.",
                "en": "Blaming me for all nine orders isn't fair.",
            },
            {
                "uz": "Planshetdagi ilova ba'zan eski versiyada chek chiqaradi, bu mening aybim emas.",
                "ru": "Приложение на планшете иногда печатает чек в старой версии, я тут ни при чём.",
                "en": "The tablet app sometimes prints receipts from the old version. That's not on me.",
            },
        ],
    },
]

# What bots say when questioned or when someone writes in the chat. Lines don't repeat
# within one game while unused ones remain.
INNOCENT_REPLIES = [
    {
        "uz": "Turniket va kamera yozuvlarini tekshiring, hammasi mos keladi.",
        "ru": "Проверьте турникет и камеры, всё сходится.",
        "en": "Check the turnstile and the cameras. It all lines up.",
    },
    {
        "uz": "O'sha paytda boshqa ish bilan band edim, hamkasblarim tasdiqlaydi.",
        "ru": "В то время я был занят другим, коллеги подтвердят.",
        "en": "I was busy with something else then. My colleagues will confirm it.",
    },
    {
        "uz": "{other} ning gapini yana o'qing. Unda e'lon qilinmagan tafsilot bor.",
        "ru": "Перечитайте слова {other}. Там есть деталь, которую никто не объявлял.",
        "en": "Read what {other} said again. There's a detail nobody announced.",
    },
    {
        "uz": "Mening huquqlarim cheklangan, bunday ishni qila olmasdim.",
        "ru": "У меня ограниченный доступ, я бы такое сделать не смог.",
        "en": "My access is limited. I couldn't have done that.",
    },
    {
        "uz": "Meni bemalol tekshiring, yashiradigan narsam yo'q.",
        "ru": "Проверяйте меня, скрывать мне нечего.",
        "en": "Go ahead and check me. I have nothing to hide.",
    },
    {
        "uz": "Men faqat e'londa yozilganini bilaman, boshqa tafsilot bilmayman.",
        "ru": "Я знаю только то, что было в объявлении, больше ничего.",
        "en": "I only know what was in the announcement. Nothing more.",
    },
]

FRAUDSTER_REPLIES = [
    {
        "uz": "Nega hamma menga qarayapti? {other} ham o'sha paytda tizimda edi.",
        "ru": "Почему все смотрят на меня? {other} тоже был в системе в это время.",
        "en": "Why is everyone looking at me? {other} was in the system then too.",
    },
    {
        "uz": "Bu tizim xatosi, men hech narsa qilmadim.",
        "ru": "Это сбой системы, я ничего не делал.",
        "en": "It's a system glitch. I didn't do anything.",
    },
    {
        "uz": "Vaqtni behuda ketkazmang, {other} dan so'rang.",
        "ru": "Не тратьте время, спросите лучше {other}.",
        "en": "Don't waste time on me. Ask {other}.",
    },
    {
        "uz": "Men bu yerda ko'p yildan beri ishlayman, menga ishonsangiz bo'ladi.",
        "ru": "Я здесь работаю много лет, мне можно доверять.",
        "en": "I've worked here for years. You can trust me.",
    },
    {
        "uz": "Aniq vaqtini eslay olmayman, lekin men u yerda emasdim.",
        "ru": "Точное время не помню, но меня там не было.",
        "en": "I can't recall the exact time, but I wasn't there.",
    },
    {
        "uz": "Bu bo'limga umuman aloqam yo'q, nega menga savol beryapsiz?",
        "ru": "Я к этому отделу вообще не отношусь, почему спрашиваете меня?",
        "en": "I have nothing to do with that department. Why ask me?",
    },
]
