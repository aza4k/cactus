"""
Canonical GDD Constants for Cactus:
- Layer 1: 100 Levels, 5 Epochs, Glicko/K-Factor ELO, Cognitive Calibration
- Layer 2: 4 RPG Stats (0-50), Level Perks (10/20/30-35/50), 5 Synergies
- Layer 3: City Reputation (0-100), 6 Tiers, 5 Weighted Factors, Content Gates
- Layer 7: 11 Story Achievements across 6 Rarity Tiers
"""

EPOCHS = [
    {"epoch": 1, "min_level": 1, "max_level": 20, "xp_step": 100, "en": "Rookie Era", "ru": "Эра Новичка", "uz": "Yangi Boshlovchi Davri"},
    {"epoch": 2, "min_level": 21, "max_level": 40, "xp_step": 250, "en": "Analyst Era", "ru": "Эра Аналитика", "uz": "Analitik Davri"},
    {"epoch": 3, "min_level": 41, "max_level": 60, "xp_step": 500, "en": "Detective Era", "ru": "Эра Детектива", "uz": "Detektiv Davri"},
    {"epoch": 4, "min_level": 61, "max_level": 80, "xp_step": 1000, "en": "Expert Era", "ru": "Эра Эксперта", "uz": "Ekspert Davri"},
    {"epoch": 5, "min_level": 81, "max_level": 100, "xp_step": 2000, "en": "Master Era", "ru": "Эра Мастера", "uz": "Usta Davri"},
]


def build_level_thresholds() -> list[dict]:
    levels = []
    cum_xp = 0
    for lvl in range(1, 101):
        levels.append({"level": lvl, "cumulative_xp": cum_xp})
        if lvl < 20:
            cum_xp += 100
        elif lvl < 40:
            cum_xp += 250
        elif lvl < 60:
            cum_xp += 500
        elif lvl < 80:
            cum_xp += 1000
        else:
            cum_xp += 2000
    return levels


LEVEL_THRESHOLDS = build_level_thresholds()

STAT_PERK_DEFINITIONS = {
    "awareness": [
        {
            "level": 10,
            "code": "subtle_pulse",
            "en": {"name": "Forensic Focus", "desc": "Shows how many clues a case hides."},
            "ru": {"name": "Фокус эксперта", "desc": "Показывает, сколько в деле улик."},
            "uz": {"name": "Ekspert nigohi", "desc": "Ishda nechta belgi borligini ko'rsatadi."},
        },
        {
            "level": 20,
            "code": "missed_clue_map",
            "en": {"name": "Clue Map", "desc": "After a case, shows what you missed."},
            "ru": {"name": "Карта улик", "desc": "После дела показывает пропущенное."},
            "uz": {"name": "Dalillar xaritasi", "desc": "Ishdan keyin o'tkazib yuborilganini ko'rsatadi."},
        },
        {
            "level": 30,
            "code": "attention_zone",
            "en": {"name": "Sector Alert", "desc": "Points to the key area of a case."},
            "ru": {"name": "Сектор внимания", "desc": "Указывает главное место в деле."},
            "uz": {"name": "Diqqat sektori", "desc": "Ishdagi eng muhim joyni ko'rsatadi."},
        },
        {
            "level": 50,
            "code": "eagle_eye",
            "en": {"name": "Eagle Eye", "desc": "Once a day, freeze timers for 10 s."},
            "ru": {"name": "Орлиный глаз", "desc": "Раз в день: стоп таймеров на 10 с."},
            "uz": {"name": "Burgut ko'zi", "desc": "Kuniga bir marta taymerni 10 soniya to'xtatadi."},
        },
    ],
    "intuition": [
        {
            "level": 10,
            "code": "gut_feeling",
            "en": {"name": "Gut Feeling", "desc": "A hint at the start: off or routine."},
            "ru": {"name": "Чутьё", "desc": "Подсказка в начале: подозрительно или нет."},
            "uz": {"name": "Ichki sezgi", "desc": "Boshida ishora: shubhali yoki odatiy."},
        },
        {
            "level": 20,
            "code": "sixth_sense",
            "en": {"name": "Sixth Sense", "desc": "Once per case: Legit or Suspect."},
            "ru": {"name": "Шестое чувство", "desc": "Раз за дело: «чисто» или «подозрительно»."},
            "uz": {"name": "Oltinchi sezgi", "desc": "Har ishda bir marta: toza yoki shubhali."},
        },
        {
            "level": 35,
            "code": "verdict_eliminator",
            "en": {"name": "Narrowing", "desc": "Removes one wrong tactic in the verdict."},
            "ru": {"name": "Метод исключения", "desc": "Убирает один неверный вариант."},
            "uz": {"name": "Saralash", "desc": "Hukmda bitta noto'g'ri variantni olib tashlaydi."},
        },
        {
            "level": 50,
            "code": "profiler_mode",
            "en": {"name": "Profiler Mode", "desc": "Shows the caller's style before the case."},
            "ru": {"name": "Режим профайлера", "desc": "Стиль собеседника до начала дела."},
            "uz": {"name": "Profayler rejimi", "desc": "Ish oldidan suhbatdosh uslubini ko'rsatadi."},
        },
    ],
    "speed": [
        {
            "level": 10,
            "code": "timer_slow_15",
            "en": {"name": "Steady Pace", "desc": "Call and transfer timers run 15% slower."},
            "ru": {"name": "Хладнокровие", "desc": "Таймеры звонков и переводов на 15% медленнее."},
            "uz": {"name": "Vazminlik", "desc": "Qo'ng'iroq va o'tkazma taymeri 15% sekin."},
        },
        {
            "level": 20,
            "code": "artificial_deadline_tag",
            "en": {"name": "Fake Deadline", "desc": "Marks made-up deadlines."},
            "ru": {"name": "Ложный срок", "desc": "Помечает выдуманные сроки."},
            "uz": {"name": "Soxta muddat", "desc": "To'qima muddatlarni belgilaydi."},
        },
        {
            "level": 35,
            "code": "quick_verify",
            "en": {"name": "Quick Verify", "desc": "One check per case costs no turn."},
            "ru": {"name": "Быстрая проверка", "desc": "Одна проверка за дело без траты хода."},
            "uz": {"name": "Tezkor tekshiruv", "desc": "Har ishda bitta tekshiruv navbatsiz."},
        },
        {
            "level": 50,
            "code": "timer_slow_30",
            "en": {"name": "Reflex", "desc": "All timers run 30% slower."},
            "ru": {"name": "Рефлекс", "desc": "Все таймеры на 30% медленнее."},
            "uz": {"name": "Refleks", "desc": "Barcha taymerlar 30% sekin."},
        },
    ],
    "resilience": [
        {
            "level": 10,
            "code": "urgency_highlight",
            "en": {"name": "Pressure Marker", "desc": "Highlights rushing and threats in the chat."},
            "ru": {"name": "Маркер давления", "desc": "Подсвечивает спешку и угрозы в чате."},
            "uz": {"name": "Bosim markeri", "desc": "Chatdagi shoshiltirish va tahdidni belgilaydi."},
        },
        {
            "level": 20,
            "code": "authority_claim_flag",
            "en": {"name": "Rank Check", "desc": "Reminds you to verify when a boss is named."},
            "ru": {"name": "Проверка статуса", "desc": "Напоминает проверить, если ссылаются на начальство."},
            "uz": {"name": "Lavozim tekshiruvi", "desc": "Rahbar nomi tilga olinsa, tekshirishni eslatadi."},
        },
        {
            "level": 35,
            "code": "take_a_breath",
            "en": {"name": "Breather", "desc": "A 2 s pause after a pressure streak."},
            "ru": {"name": "Передышка", "desc": "Пауза 2 с после серии давления."},
            "uz": {"name": "Nafas", "desc": "Ketma-ket bosimdan keyin 2 soniya pauza."},
        },
        {
            "level": 50,
            "code": "iron_mind",
            "en": {"name": "Iron Mind", "desc": "Pressure hits you 40% weaker."},
            "ru": {"name": "Железный разум", "desc": "Давление на вас на 40% слабее."},
            "uz": {"name": "Temir iroda", "desc": "Bosim sizga 40% kam ta'sir qiladi."},
        },
    ],
}

SYNERGY_DEFINITIONS = [
    {
        "code": "the_profiler",
        "requirements": {"awareness": 30, "intuition": 30},
        "en": {"name": "Profiler", "desc": "A caller profile card before each case."},
        "ru": {"name": "Профайлер", "desc": "Карточка собеседника перед делом."},
        "uz": {"name": "Profayler", "desc": "Har ish oldidan suhbatdosh kartasi."},
    },
    {
        "code": "pressure_proof",
        "requirements": {"speed": 30, "resilience": 30},
        "en": {"name": "Pressure Proof", "desc": "Slower timer plus pressure marker."},
        "ru": {"name": "Непробиваемый", "desc": "Медленный таймер и маркер давления."},
        "uz": {"name": "Bosimga qalqon", "desc": "Sekin taymer va bosim markeri."},
    },
    {
        "code": "detective_mode",
        "requirements": {"awareness": 25, "intuition": 25, "speed": 25, "resilience": 25},
        "en": {"name": "Detective Mode", "desc": "Replay past cases without timers."},
        "ru": {"name": "Режим детектива", "desc": "Переигрывайте прошлые дела без таймера."},
        "uz": {"name": "Detektiv rejimi", "desc": "Eski ishlarni taymersiz qayta o'ynang."},
    },
    {
        "code": "master_investigator",
        "requirements": {"awareness": 40, "intuition": 40, "speed": 40, "resilience": 40},
        "en": {"name": "Master Investigator", "desc": "A gold ring around your avatar."},
        "ru": {"name": "Мастер-следователь", "desc": "Золотое кольцо вокруг аватара."},
        "uz": {"name": "Usta tergovchi", "desc": "Avatar atrofida oltin halqa."},
    },
    {
        "code": "the_untouchable",
        "requirements": {"awareness": 50, "intuition": 50, "speed": 50, "resilience": 50},
        "en": {"name": "The Untouchable", "desc": "All four skills at 50. Hall of Fame."},
        "ru": {"name": "Неприкасаемый", "desc": "Все четыре навыка на 50. Зал славы."},
        "uz": {"name": "Daxlsiz", "desc": "To'rtala ko'nikma 50 da. Shon-sharaf zali."},
    },
]

REPUTATION_TIERS = [
    {
        "min": 0,
        "max": 20,
        "code": "newcomer",
        "badge_metal": "gray",
        "en": {"title": "Newcomer", "summary": "Your first steps. You're not on public boards yet."},
        "ru": {"title": "Новичок", "summary": "Первые шаги. В публичных рейтингах вас пока нет."},
        "uz": {"title": "Yangi detektiv", "summary": "Ilk qadamlar. Ommaviy reytingda hali ko'rinmaysiz."},
    },
    {
        "min": 21,
        "max": 40,
        "code": "cautious_resident",
        "badge_metal": "bronze",
        "en": {"title": "Cautious Resident", "summary": "Bronze badge. You show up on the weekly board."},
        "ru": {"title": "Осторожный житель", "summary": "Бронзовый знак. Вы в недельном рейтинге."},
        "uz": {"title": "Ehtiyotkor fuqaro", "summary": "Bronza nishon. Haftalik reytingda ko'rinasiz."},
    },
    {
        "min": 41,
        "max": 70,
        "code": "district_detective",
        "badge_metal": "silver",
        "en": {"title": "District Detective", "summary": "Silver badge. Scammers use harder tricks."},
        "ru": {"title": "Районный детектив", "summary": "Серебряный знак. Мошенники хитрее."},
        "uz": {"title": "Hudud detektivi", "summary": "Kumush nishon. Firibgarlar ayyorroq bo'ladi."},
    },
    {
        "min": 71,
        "max": 90,
        "code": "city_legend",
        "badge_metal": "gold",
        "en": {"title": "City Legend", "summary": "Gold badge. At 80 the seasonal boss opens."},
        "ru": {"title": "Легенда города", "summary": "Золотой знак. С 80 открывается сезонный босс."},
        "uz": {"title": "Shahar afsonasi", "summary": "Oltin nishon. 80 da mavsumiy boss ochiladi."},
    },
    {
        "min": 91,
        "max": 99,
        "code": "untouchable",
        "badge_metal": "platinum",
        "en": {"title": "The Untouchable", "summary": "Platinum badge. A permanent spot on the all-time board."},
        "ru": {"title": "Неприкасаемый", "summary": "Платиновый знак. Место в общем рейтинге навсегда."},
        "uz": {"title": "Daxlsiz", "summary": "Platina nishon. Umumiy reytingda doimiy o'rin."},
    },
    {
        "min": 100,
        "max": 100,
        "code": "hall_of_fame",
        "badge_metal": "crown",
        "en": {"title": "Hall of Fame", "summary": "Cactus crown and a certificate."},
        "ru": {"title": "Зал славы", "summary": "Корона Cactus и сертификат."},
        "uz": {"title": "Shon-sharaf zali", "summary": "Cactus toji va sertifikat."},
    },
]

ACHIEVEMENT_DEFINITIONS = [
    {
        "code": "first_blood",
        "short_tag": "1ST",
        "rarity": "common",
        "display_order": 1,
        "baseline_pct": 84.6,
        "en": {
            "name": "First Catch",
            "trigger": "Expose your first scammer.",
            "story": "Welcome to the hunt. The exact moment you saw through the lie and called it out.",
        },
        "ru": {
            "name": "Первый улов",
            "trigger": "Разоблачите первого мошенника.",
            "story": "Добро пожаловать на охоту. Момент, когда вы впервые распознали обман.",
        },
        "uz": {
            "name": "Ilk o'lja",
            "trigger": "Birinchi firibgarni fosh qiling.",
            "story": "Ovga xush kelibsiz! Yolg'onni payqab, uni fosh qilgan ilk tergovingiz.",
        },
    },
    {
        "code": "calibrated",
        "short_tag": "CAL",
        "rarity": "common",
        "display_order": 2,
        "baseline_pct": 74.8,
        "en": {
            "name": "Calibrated",
            "trigger": "Finish all 5 placement cases.",
            "story": "Your neural baseline and initial ELO rating are locked in. You are officially an active investigator.",
        },
        "ru": {
            "name": "Откалиброван",
            "trigger": "Пройдите все 5 вводных дел.",
            "story": "Ваш стартовый рейтинг ELO и базовый профиль навыков официально сформированы.",
        },
        "uz": {
            "name": "Sozlangan",
            "trigger": "5 ta boshlang'ich ishni tugating.",
            "story": "Boshlang'ich ELO reytingingiz va qobiliyatlar bazangiz to'liq shakllandi.",
        },
    },
    {
        "code": "seven_days_standing",
        "short_tag": "7D",
        "rarity": "uncommon",
        "display_order": 3,
        "baseline_pct": 44.2,
        "en": {
            "name": "Seven Days",
            "trigger": "Play 7 days in a row.",
            "story": "Seven straight days of sharp vigilance without missing a single shift.",
        },
        "ru": {
            "name": "Семь дней",
            "trigger": "Играйте 7 дней подряд.",
            "story": "Неделя ежедневной практики бдительности без единого пропуска.",
        },
        "uz": {
            "name": "Yetti kun",
            "trigger": "7 kun ketma-ket o'ynang.",
            "story": "Biror kunni ham qoldirmasdan 7 kun davomida hushyorlikni saqladingiz.",
        },
    },
    {
        "code": "pattern_recognized",
        "short_tag": "TAG",
        "rarity": "uncommon",
        "display_order": 4,
        "baseline_pct": 39.5,
        "en": {
            "name": "Pattern Spotted",
            "trigger": "Name the same tactic in 5 different cases.",
            "story": "Different faces, different stories — same psychological trap. And you saw right through it.",
        },
        "ru": {
            "name": "Узнал приём",
            "trigger": "Узнайте одну тактику в 5 разных делах.",
            "story": "Разные легенды и голоса, но один психологический прием — вы видите его насквозь.",
        },
        "uz": {
            "name": "Usul tanildi",
            "trigger": "Bitta usulni 5 xil ishda toping.",
            "story": "Qiyofalar va hikoyalar har xil, ammo psixologik tuzoq bitta — siz uni yodlab oldingiz.",
        },
    },
    {
        "code": "sherlock",
        "short_tag": "SHR",
        "rarity": "rare",
        "display_order": 5,
        "baseline_pct": 17.9,
        "en": {
            "name": "Sherlock",
            "trigger": "Find every clue in 10 cases in a row.",
            "story": "Not a single forged digit or spoofed header escaped your examination across ten straight cases.",
        },
        "ru": {
            "name": "Шерлок",
            "trigger": "Найдите все улики в 10 делах подряд.",
            "story": "Десять дел подряд ни одна деталь и ни один поддельный штамп не укрылись от вас.",
        },
        "uz": {
            "name": "Sherlok",
            "trigger": "10 ta ishda ketma-ket barcha belgilarni toping.",
            "story": "O'nta ish ketma-ket: birorta soxta raqam yoki yashirin belgi ko'zingizdan qochmadi.",
        },
    },
    {
        "code": "pressure_cooker",
        "short_tag": "PRO",
        "rarity": "rare",
        "display_order": 6,
        "baseline_pct": 21.8,
        "en": {
            "name": "Under Pressure",
            "trigger": "Expose 20 scammers who rushed you.",
            "story": "Twenty artificial countdowns ignored. Resistance to urgency is now your trained reflex.",
        },
        "ru": {
            "name": "Под давлением",
            "trigger": "Разоблачите 20 мошенников, которые торопили.",
            "story": "Двадцать раз вас пытались поторопить угрозами, и двадцать раз вы сохранили хладнокровие.",
        },
        "uz": {
            "name": "Bosim ostida",
            "trigger": "Shoshiltirgan 20 firibgarni fosh qiling.",
            "story": "Yigirma marta hoziroq bajaring! degan bosimga uchmadingiz — bu endi haqiqiy refleks.",
        },
    },
    {
        "code": "trollmaster",
        "short_tag": "TRL",
        "rarity": "epic",
        "display_order": 7,
        "baseline_pct": 7.1,
        "en": {
            "name": "Trollmaster",
            "trigger": "Keep a scammer talking for 20+ messages.",
            "story": "You exhausted every manipulation script in the fraudster's playbook for twenty full messages.",
        },
        "ru": {
            "name": "Тролль-мастер",
            "trigger": "Продержите мошенника 20+ сообщений.",
            "story": "Вы заставили мошенника исчерпать все уловки на протяжении двадцати сообщений подряд.",
        },
        "uz": {
            "name": "Trollmaster",
            "trigger": "Firibgarni 20+ xabar gapirtiring.",
            "story": "Firibgar barcha hiylalarini ishlatib charchadi — 20 ta xabarlik suhbat haqiqiy trofey!",
        },
    },
    {
        "code": "unbreakable",
        "short_tag": "INV",
        "rarity": "epic",
        "display_order": 8,
        "baseline_pct": 4.9,
        "en": {
            "name": "Unbreakable",
            "trigger": "30 days without a wrong verdict (medium+).",
            "story": "Thirty days of flawless operational judgment — zero missed threats, zero false alarms.",
        },
        "ru": {
            "name": "Несокрушимый",
            "trigger": "30 дней без ошибок (средний+).",
            "story": "Тридцать дней безупречных решений: ни одного пропущенного мошенника или ложной тревоги.",
        },
        "uz": {
            "name": "Yengilmas",
            "trigger": "30 kun xatosiz hukm (o'rta+).",
            "story": "O'ttiz kunlik benuqson aniqlik: na bitta firibgar o'tdi, na haqiqiy xodim nohaq ayblandi.",
        },
    },
    {
        "code": "boss_slayer",
        "short_tag": "BSS",
        "rarity": "legendary",
        "display_order": 9,
        "baseline_pct": 2.4,
        "en": {
            "name": "Boss Slayer",
            "trigger": "Beat the seasonal boss.",
            "story": "You dismantled the season's most sophisticated multi-channel attack. Three consecutive wins grant 'Serial Slayer'.",
        },
        "ru": {
            "name": "Победитель босса",
            "trigger": "Победите сезонного босса.",
            "story": "Вы отразили комбинированную атаку сезона. Три победы подряд дают титул Serial Slayer.",
        },
        "uz": {
            "name": "Boss yenguvchi",
            "trigger": "Mavsumiy bossni yenging.",
            "story": "Mavsumning eng xavfli hujumi bartaraf etildi!",
        },
    },
    {
        "code": "city_legend",
        "short_tag": "LEG",
        "rarity": "legendary",
        "display_order": 10,
        "baseline_pct": 1.1,
        "en": {
            "name": "City Legend",
            "trigger": "Reach the all-time top 100.",
            "story": "Verified top-tier fraud detection elite across every organization in Cactus City.",
        },
        "ru": {
            "name": "Легенда города",
            "trigger": "Войдите в топ-100 за всё время.",
            "story": "Подтвержденная элита антифрод-экспертизы среди всех организаций платформы.",
        },
        "uz": {
            "name": "Shahar afsonasi",
            "trigger": "Umumiy top-100 ga kiring.",
            "story": "Cactus City'dagi barcha tashkilotlar orasida eng kuchli 100 detektiv safidasiz.",
        },
    },
    {
        "code": "hall_of_fame",
        "short_tag": "HTF",
        "rarity": "mythic",
        "display_order": 11,
        "baseline_pct": 0.4,
        "en": {
            "name": "Hall of Fame",
            "trigger": "Reputation 100, every skill over 35, accuracy over 88%.",
            "story": "Permanent Cactus Crown avatar frame and certified corporate Anti-Fraud Mastery.",
        },
        "ru": {
            "name": "Зал славы",
            "trigger": "Репутация 100, навыки выше 35, точность выше 88%.",
            "story": "Вечная рамка Короны Cactus и официальный сертификат высшего мастерства.",
        },
        "uz": {
            "name": "Shon-sharaf zali",
            "trigger": "Obro' 100, ko'nikmalar 35 dan, aniqlik 88% dan yuqori.",
            "story": "Abadiy Kaktus Toji ramkasi va oliy darajadagi Anti-Frod Ekspert sertifikati sohibi.",
        },
    },
]

CALIBRATION_QUESTIONS = {
    "q1": {
        "en": "Have you ever run into phone or online scams before?",
        "ru": "Сталкивались ли вы с телефонными или интернет-мошенниками?",
        "uz": "Telefon yoki internetda firibgarlarga duch kelganmisiz?",
        "options": [
            {"id": "novice", "elo": 650, "stat_bonus": {"awareness": 3, "intuition": 3, "speed": 3, "resilience": 3},
             "en": "New to this — starting from scratch", "ru": "Почти не знаком — хочу разобраться с нуля", "uz": "Deyarli bilmayman — noldan o'rganmoqchiman"},
            {"id": "aware", "elo": 850, "stat_bonus": {"awareness": 5, "intuition": 4, "speed": 4, "resilience": 5},
             "en": "I recognize basic prize & SMS scams", "ru": "Знаю простые СМС и звонки из банка", "uz": "Oddiy yutuqli SMS va qo'ng'iroqlarni bilaman"},
            {"id": "experienced", "elo": 1050, "stat_bonus": {"awareness": 7, "intuition": 7, "speed": 6, "resilience": 6},
             "en": "I always check links and sender addresses", "ru": "Всегда проверяю ссылки и адреса", "uz": "Havola va yuboruvchini doim tekshiraman"},
            {"id": "specialist", "elo": 1200, "stat_bonus": {"awareness": 9, "intuition": 8, "speed": 8, "resilience": 9},
             "en": "I work in banking, IT, or security", "ru": "Работаю в банке, ИТ или безопасности", "uz": "Bank, IT yoki xavfsizlik sohasida ishlayman"},
        ],
    },
    "q2": {
        "en": "What do you do when someone rushes you for an SMS code or payment?",
        "ru": "Что вы делаете, когда вас торопят назвать СМС-код или перевести деньги?",
        "uz": "Kimdir shoshiltirib SMS kod yoki pul so'rasa nima qilasiz?",
        "options": [
            {"id": "rushed", "elo_mod": -80, "stat_bonus": {"speed": 2, "resilience": 1},
             "en": "I sometimes get nervous when rushed", "ru": "Иногда теряюсь, когда сильно торопят", "uz": "Shoshiltirishsa biroz hayajonlanib qolaman"},
            {"id": "balanced", "elo_mod": 20, "stat_bonus": {"awareness": 3, "resilience": 3},
             "en": "I stop and look closely at the message", "ru": "Останавливаюсь и проверяю детали", "uz": "To'xtab, xabarni diqqat bilan tekshiraman"},
            {"id": "strict", "elo_mod": 120, "stat_bonus": {"awareness": 4, "intuition": 3, "resilience": 5},
             "en": "I hang up and call back myself", "ru": "Кладу трубку и перезваниваю сам", "uz": "Go'shakni qo'yib, o'zim qayta qo'ng'iroq qilaman"},
        ],
    },
}
