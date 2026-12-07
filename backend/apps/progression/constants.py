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
            "en": {"name": "Forensic Focus", "desc": "At the start of a case shows how many red flags it hides, so you know how much to look for."},
            "ru": {"name": "Фокус эксперта", "desc": "В начале дела показывает, сколько в нём скрыто улик, — вы знаете, сколько искать."},
            "uz": {"name": "Ekspert nigohi", "desc": "Ish boshida unda nechta shubhali belgi yashiringanini ko'rsatadi — qancha izlash kerakligini bilasiz."},
        },
        {
            "level": 20,
            "code": "missed_clue_map",
            "en": {"name": "Post-Case Clue Map", "desc": "Reveals exact locations of missed red flags after every investigation."},
            "ru": {"name": "Карта улик", "desc": "После расследования показывает точное расположение пропущенных зацепок."},
            "uz": {"name": "Dalillar xaritasi", "desc": "Har bir tergovdan so'ng e'tibordan chetda qolgan barcha signallar joyini ko'rsatadi."},
        },
        {
            "level": 30,
            "code": "attention_zone",
            "en": {"name": "Sector Alert", "desc": "Indicates which section of the workspace holds a critical anomaly at scenario start."},
            "ru": {"name": "Сектор внимания", "desc": "В начале дела указывает область экрана, требующую особого внимания."},
            "uz": {"name": "Diqqat sektori", "desc": "Ish boshida ekranning qaysi qismida muhim anomaliya borligiga ishora beradi."},
        },
        {
            "level": 50,
            "code": "eagle_eye",
            "en": {"name": "Eagle Eye", "desc": "Freeze all pressure timers for 10 seconds once per day to inspect every detail."},
            "ru": {"name": "Орлиный глаз", "desc": "Раз в день останавливает все таймеры на 10 секунд для детального осмотра."},
            "uz": {"name": "Burgut ko'zi (Eagle Eye)", "desc": "Kuniga 1 marta barcha taymerlarni 10 soniyaga muzlatib, detallarni xotirjam tekshirish imkoni."},
        },
    ],
    "intuition": [
        {
            "level": 10,
            "code": "gut_feeling",
            "en": {"name": "Gut Feeling", "desc": "Subtle behavioral signal at case start ('Something feels off' / 'Seems routine')."},
            "ru": {"name": "Чутье", "desc": "Начальный сигнал интуиции перед диалогом (Что-то не так / Выглядит штатно)."},
            "uz": {"name": "Ichki sezgi (Gut Feeling)", "desc": "Ssenariy boshida dastlabki xulq-atvor signali (Nimadir shubhali / Odatiy ko'rinmoqda)."},
        },
        {
            "level": 20,
            "code": "sixth_sense",
            "en": {"name": "Sixth Sense", "desc": "Once per session, request a behavioral one-word read (Legit / Suspect)."},
            "ru": {"name": "Шестое чувство", "desc": "Раз за сессию дает однословную поведенческую оценку собеседника."},
            "uz": {"name": "Oltinchi sezgi (Sixth Sense)", "desc": "Sessiyada 1 marta suhbat ohangiga ko'ra bir so'zlik tahlil olish imkoni."},
        },
        {
            "level": 35,
            "code": "verdict_eliminator",
            "en": {"name": "Tactic Narrowing", "desc": "Eliminates one incorrect manipulation tactic option on hard verdict screens."},
            "ru": {"name": "Метод исключения", "desc": "Убирает один заведомо неверный вариант тактики на экране вердикта."},
            "uz": {"name": "Taktik saralash", "desc": "Hukm ekranida bitta noto'g'ri manipulyatsiya variantini avtomatik olib tashlaydi."},
        },
        {
            "level": 50,
            "code": "profiler_mode",
            "en": {"name": "Profiler Mode", "desc": "Displays a pre-case psychological communication profile of the counterparty."},
            "ru": {"name": "Режим профайлера", "desc": "Перед началом дела открывает психологический профиль стиля общения собеседника."},
            "uz": {"name": "Profayler rejimi", "desc": "Ish boshlanishidan oldin suhbatdoshning psixologik muloqot profilini ochib beradi."},
        },
    ],
    "speed": [
        {
            "level": 10,
            "code": "timer_slow_15",
            "en": {"name": "Composed Tempo", "desc": "High-pressure countdown timers run 15% slower during phone and wire cases."},
            "ru": {"name": "Хладнокровный темп", "desc": "Таймеры давления в звонках и переводах идут на 15% медленнее."},
            "uz": {"name": "Vazmin sur'at", "desc": "Qo'ng'iroq va o'tkazma ssenariylaridagi bosim taymeri 15% sekinroq yuradi."},
        },
        {
            "level": 20,
            "code": "artificial_deadline_tag",
            "en": {"name": "False Urgency Detector", "desc": "Flags artificial deadlines when a counterparty escalates time pressure."},
            "ru": {"name": "Детектор ложной срочности", "desc": "Помечает искусственные дедлайны при попытке поторопить вас."},
            "uz": {"name": "Sun'iy shoshilinchlik detektori", "desc": "Firibgar vaqt bilan qo'rqitganda bu sun'iy bosim ekanini ko'rsatadi."},
        },
        {
            "level": 35,
            "code": "quick_verify",
            "en": {"name": "Quick Verify", "desc": "Execute one verification tool per session instantly without spending a turn."},
            "ru": {"name": "Мгновенная проверка", "desc": "Один инструмент проверки за сессию срабатывает мгновенно без траты хода."},
            "uz": {"name": "Tezkor tekshiruv (Quick Verify)", "desc": "Sessiyada 1 ta tekshiruv asbobini navbat (turn) sarflamasdan darhol ishlatish."},
        },
        {
            "level": 50,
            "code": "timer_slow_30",
            "en": {"name": "Tactical Reflex", "desc": "All scenario pressure timers run at 70% speed across the platform."},
            "ru": {"name": "Тактический рефлекс", "desc": "Все таймеры давления в игре идут на скорости 70%."},
            "uz": {"name": "Taktik refleks", "desc": "Barcha ssenariylardagi bosim taymerlari 70% tezlikka tushiriladi."},
        },
    ],
    "resilience": [
        {
            "level": 10,
            "code": "urgency_highlight",
            "en": {"name": "Coercion Highlighter", "desc": "Subtly underlines urgency & fear phrases ('immediately', 'account blocked') in transcripts."},
            "ru": {"name": "Маркер давления", "desc": "Подсвечивает фразы срочности и запугивания прямо в тексте диалога."},
            "uz": {"name": "Bosim markeri", "desc": "Matndagi shoshiltirish va qo'rqitish so'zlarini (hoziroq, bloklanadi) ajratib ko'rsatadi."},
        },
        {
            "level": 20,
            "code": "authority_claim_flag",
            "en": {"name": "Authority Audit", "desc": "Displays verification reminder whenever executive or regulator authority is invoked."},
            "ru": {"name": "Аудит авторитета", "desc": "Напоминает о регламенте проверки при ссылках на руководство или ЦБ."},
            "uz": {"name": "Avtoritet nazorati", "desc": "Rahbariyat yoki davlat organi nomi bilan bosim qilinganda tekshiruv eslatmasini chiqaradi."},
        },
        {
            "level": 35,
            "code": "take_a_breath",
            "en": {"name": "Cognitive Reset", "desc": "Automatically pauses 2 seconds after 3 rapid pressure tactics ('High pressure — take a breath')."},
            "ru": {"name": "Передышка", "desc": "Делает 2-секундную паузу после серии атак давлением, сбивая темп манипулятора."},
            "uz": {"name": "Sovuq aql pauzasi", "desc": "Ketma-ket bosimdan so'ng manipulyatsiya ritmini buzish uchun 2 soniyalik sokin pauza beradi."},
        },
        {
            "level": 50,
            "code": "iron_mind",
            "en": {"name": "Iron Mind", "desc": "Passive armor: manipulation penalties and pressure drain have 40% reduced impact."},
            "ru": {"name": "Железный разум", "desc": "Пассивная защита: эффективность любых манипуляций снижена на 40%."},
            "uz": {"name": "Temir iroda (Iron Mind)", "desc": "Passiv qalqon: barcha psixologik manipulyatsiya va bosim ta'siri 40% ga kamayadi."},
        },
    ],
}

SYNERGY_DEFINITIONS = [
    {
        "code": "the_profiler",
        "requirements": {"awareness": 30, "intuition": 30},
        "en": {"name": "The Profiler", "desc": "Unlocks pre-case behavioral archetype card analyzing communication patterns."},
        "ru": {"name": "Профайлер", "desc": "Открывает карточку поведенческого архетипа собеседника перед началом дела."},
        "uz": {"name": "Profayler", "desc": "Ssenariy oldidan suhbatdoshning xulq-atvor arxetipi kartasini ochadi."},
    },
    {
        "code": "pressure_proof",
        "requirements": {"speed": 30, "resilience": 30},
        "en": {"name": "Pressure Proof", "desc": "Combines timer slowdown and coercion highlighting under extreme deadline attacks."},
        "ru": {"name": "Непробиваемый", "desc": "Объединяет замедление таймера и подсветку манипуляций в стрессовых делах."},
        "uz": {"name": "Bosimga Qalqon", "desc": "Kuchli vaqt bosimi ostida taymer sekinlashishi va manipulyatsiya markerini birlashtiradi."},
    },
    {
        "code": "detective_mode",
        "requirements": {"awareness": 25, "intuition": 25, "speed": 25, "resilience": 25},
        "en": {"name": "Detective Mode", "desc": "Replay any past investigation from your archive with zero timers or pressure."},
        "ru": {"name": "Режим Детектива", "desc": "Позволяет переиграть любое прошлое дело без таймеров для свободного разбора."},
        "uz": {"name": "Detektiv Rejimi", "desc": "Tarixdagi istalgan tergovni taymer va bosimsiz qayta tahlil qilish imkonini beradi."},
    },
    {
        "code": "master_investigator",
        "requirements": {"awareness": 40, "intuition": 40, "speed": 40, "resilience": 40},
        "en": {"name": "Master Investigator", "desc": "Grants the elite Gold Ring avatar aura across leaderboards and corporate team views."},
        "ru": {"name": "Мастер-Следователь", "desc": "Дает элитное золотое кольцо вокруг аватара в рейтинге и командном профиле."},
        "uz": {"name": "Usta Tergovchi", "desc": "Reyting va jamoa oynasida avataringiz atrofida elit Oltin Halqa aurasini yoqadi."},
    },
    {
        "code": "the_untouchable",
        "requirements": {"awareness": 50, "intuition": 50, "speed": 50, "resilience": 50},
        "en": {"name": "The Untouchable", "desc": "Maxed all 4 stats (50/50). Permanent induction into the Cactus Hall of Fame."},
        "ru": {"name": "Неприкасаемый", "desc": "Все 4 навыка на максимуме (50/50). Вечное место в Зале Славы Cactus."},
        "uz": {"name": "Qo'l Yetmas (The Untouchable)", "desc": "Barcha 4 qobiliyat 50/50 maksimumda. Cactus Shon-sharaf zalida abadiy o'rin."},
    },
]

REPUTATION_TIERS = [
    {
        "min": 0,
        "max": 20,
        "code": "newcomer",
        "badge_metal": "gray",
        "en": {"title": "The Newcomer", "summary": "New arrival in Cactus City. Basic attacks target you; hidden from public boards."},
        "ru": {"title": "Новичок", "summary": "Вы только прибыли в Cactus City. Профиль еще не виден в публичных рейтингах."},
        "uz": {"title": "Yangi Detektiv", "summary": "Cactus City'dagi ilk qadamlar. Firibgarlar eng sodda usullarni sinaydi."},
    },
    {
        "min": 21,
        "max": 40,
        "code": "cautious_resident",
        "badge_metal": "bronze",
        "en": {"title": "The Cautious Resident", "summary": "Bronze standing. Crude tricks fail on you; visible on weekly leaderboards."},
        "ru": {"title": "Осторожный Житель", "summary": "Бронзовый знак. Простые уловки больше не работают; вы в недельном рейтинге."},
        "uz": {"title": "Ehtiyotkor Fuqaro", "summary": "Bronza darajasi. Oddiy tuzoqlarni payqaysiz va haftalik reytingda ko'rinasiz."},
    },
    {
        "min": 41,
        "max": 70,
        "code": "district_detective",
        "badge_metal": "silver",
        "en": {"title": "The District Detective", "summary": "Silver badge. Fraudsters upgrade tactics; Reputation 50+ unlocks Expert cases."},
        "ru": {"title": "Районный Детектив", "summary": "Серебряный знак. Мошенники усложняют схемы; с 50+ открываются Экспертные дела."},
        "uz": {"title": "Hudud Detektivi", "summary": "Kumush nishon. Firibgarlar murakkab usulga o'tadi; 50+ da Ekspert ishlar ochiladi."},
    },
    {
        "min": 71,
        "max": 90,
        "code": "city_legend",
        "badge_metal": "gold",
        "en": {"title": "The City Legend", "summary": "Gold glow standing. Featured in City Activity Feed; 80+ unlocks Seasonal Boss."},
        "ru": {"title": "Легенда Города", "summary": "Золотое свечение. Ваши дела в ленте города; с 80+ доступен Сезонный Босс."},
        "uz": {"title": "Shahar Afsonasi", "summary": "Oltin nishon. Natijalaringiz shahar lentasida chiqadi; 80+ da Mavsumiy Boss ochiladi."},
    },
    {
        "min": 91,
        "max": 99,
        "code": "untouchable",
        "badge_metal": "platinum",
        "en": {"title": "The Untouchable", "summary": "Animated platinum pulse. Permanent all-time board presence & adaptive AI scenarios."},
        "ru": {"title": "Неприкасаемый", "summary": "Платиновый импульс. Вечный общий рейтинг и доступ к закрытым бета-сценариям."},
        "uz": {"title": "Qo'l Yetmas Ekspert", "summary": "Platina puls nishoni. Umumiy reytingda doimiy o'rin va eng murakkab AI ssenariylar."},
    },
    {
        "min": 100,
        "max": 100,
        "code": "hall_of_fame",
        "badge_metal": "crown",
        "en": {"title": "THE UNTOUCHABLE • Hall of Fame", "summary": "Cactus Crown frame & verified professional Anti-Fraud Certificate."},
        "ru": {"title": "ЗАЛ СЛАВЫ • Корона Cactus", "summary": "Анимированная корона Cactus и именной профессиональный сертификат."},
        "uz": {"title": "SHON-SHARAF ZALI • Cactus Toji", "summary": "Abadiy Kaktus Toji ramkasi va rasmiy kasbiy Anti-Frod sertifikati."},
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
            "name": "First Blood",
            "trigger": "Successfully identify your very first fraudster in any scenario.",
            "story": "Welcome to the hunt. The exact moment you saw through the lie and called it out.",
        },
        "ru": {
            "name": "Первая Кровь",
            "trigger": "Успешно разоблачите своего первого мошенника в любом сценарии.",
            "story": "Добро пожаловать на охоту. Момент, когда вы впервые распознали обман.",
        },
        "uz": {
            "name": "Ilk Fosh Etish",
            "trigger": "Istalgan ssenariyda birinchi marta firibgarni to'g'ri fosh eting.",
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
            "trigger": "Complete all 5 placement calibration investigations.",
            "story": "Your neural baseline and initial ELO rating are locked in. You are officially an active investigator.",
        },
        "ru": {
            "name": "Откалиброван",
            "trigger": "Завершите все 5 калибровочных расследований.",
            "story": "Ваш стартовый рейтинг ELO и базовый профиль навыков официально сформированы.",
        },
        "uz": {
            "name": "Kalibrlangan Agent",
            "trigger": "Barcha 5 ta saralash tergovini yakunlang.",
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
            "name": "Seven Days Standing",
            "trigger": "Maintain a 7-day consecutive investigation streak.",
            "story": "Seven straight days of sharp vigilance without missing a single shift.",
        },
        "ru": {
            "name": "Семь Дней в Строю",
            "trigger": "Поддерживайте серию из 7 дней подряд с завершенными делами.",
            "story": "Неделя ежедневной практики бдительности без единого пропуска.",
        },
        "uz": {
            "name": "Yetti Kun Safda",
            "trigger": "Ketma-ket 7 kun davomida uzluksiz tergov o'tkazing.",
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
            "name": "Pattern Recognized",
            "trigger": "Correctly identify the same manipulation tactic across 5 different scenarios.",
            "story": "Different faces, different stories — same psychological trap. And you saw right through it.",
        },
        "ru": {
            "name": "Паттерн Распознан",
            "trigger": "Верно определите одну и ту же тактику манипуляции в 5 разных делах.",
            "story": "Разные легенды и голоса, но один психологический прием — вы видите его насквозь.",
        },
        "uz": {
            "name": "Uslub Tanildi",
            "trigger": "5 ta turli ssenariyda bir xil manipulyatsiya taktikasini aniq toping.",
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
            "trigger": "Uncover 100% of available clues in 10 consecutive investigations.",
            "story": "Not a single forged digit or spoofed header escaped your examination across ten straight cases.",
        },
        "ru": {
            "name": "Шерлок",
            "trigger": "Найдите 100% всех доступных улик в 10 расследованиях подряд.",
            "story": "Десять дел подряд ни одна деталь и ни один поддельный штамп не укрылись от вас.",
        },
        "uz": {
            "name": "Sherlok",
            "trigger": "Ketma-ket 10 ta tergovda mavjud barcha (100%) dalillarni toping.",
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
            "name": "Pressure Cooker",
            "trigger": "Correctly expose 20 fraudsters who used artificial urgency tactics against you.",
            "story": "Twenty artificial countdowns ignored. Resistance to urgency is now your trained reflex.",
        },
        "ru": {
            "name": "Под Давлением",
            "trigger": "Разоблачите 20 мошенников, применявших тактику искусственной срочности.",
            "story": "Двадцать раз вас пытались поторопить угрозами, и двадцать раз вы сохранили хладнокровие.",
        },
        "uz": {
            "name": "Bosim Ustasi",
            "trigger": "Sun'iy shoshilinchlik bosimini qo'llagan 20 ta firibgarni fosh eting.",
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
            "trigger": "Keep an AI fraudster engaged for 20+ turns before closing the case.",
            "story": "You exhausted every manipulation script in the fraudster's playbook for twenty full messages.",
        },
        "ru": {
            "name": "Тролль-Мастер",
            "trigger": "Удерживайте диалог с мошенником 20 и более ходов до вынесения вердикта.",
            "story": "Вы заставили мошенника исчерпать все уловки на протяжении двадцати сообщений подряд.",
        },
        "uz": {
            "name": "Trollmaster",
            "trigger": "Hukm chiqarishdan oldin AI firibgarni 20+ xabar davomida savolga tutib ushlab turing.",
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
            "trigger": "30 consecutive active days at Medium+ difficulty without a single wrong verdict.",
            "story": "Thirty days of flawless operational judgment — zero missed threats, zero false alarms.",
        },
        "ru": {
            "name": "Несокрушимый",
            "trigger": "30 активных дней подряд на уровне Medium+ без единого ошибочного вердикта.",
            "story": "Тридцать дней безупречных решений: ни одного пропущенного мошенника или ложной тревоги.",
        },
        "uz": {
            "name": "Yengilmas",
            "trigger": "O'rta+ qiyinlikda 30 kun ketma-ket birorta ham xato hukm chiqarmang.",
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
            "trigger": "Defeat the multi-vector Seasonal Final Boss scenario (Reputation 80+ required).",
            "story": "You dismantled the season's most sophisticated multi-channel attack. Three consecutive wins grant 'Serial Slayer'.",
        },
        "ru": {
            "name": "Убийца Боссов",
            "trigger": "Победите финального Сезонного Босса (требуется Репутация 80+).",
            "story": "Вы отразили комбинированную атаку сезона. Три победы подряд дают титул Serial Slayer.",
        },
        "uz": {
            "name": "Boss Yenguvchi",
            "trigger": "Mavsumiy Final Boss ko'p qatlamli hujumini yenging (Obro' 80+).",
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
            "trigger": "Reach the Top 100 on the All-Time Global Leaderboard.",
            "story": "Verified top-tier fraud detection elite across every organization in Cactus City.",
        },
        "ru": {
            "name": "Легенда Города",
            "trigger": "Войдите в Топ-100 глобального рейтинга за все время.",
            "story": "Подтвержденная элита антифрод-экспертизы среди всех организаций платформы.",
        },
        "uz": {
            "name": "Shahar Afsonasi (Top 100)",
            "trigger": "Barcha davrlar bo'yicha Global Top-100 reytingiga kiring.",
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
            "trigger": "Reach Reputation 100 with all stats >35 and lifetime accuracy >88%.",
            "story": "Permanent Cactus Crown avatar frame and certified corporate Anti-Fraud Mastery.",
        },
        "ru": {
            "name": "Зал Славы Cactus",
            "trigger": "Достигните Репутации 100 при всех навыках >35 и точности >88%.",
            "story": "Вечная рамка Короны Cactus и официальный сертификат высшего мастерства.",
        },
        "uz": {
            "name": "Shon-sharaf Zali",
            "trigger": "Barcha ko'nikmalar >35 va aniqlik >88% bilan Obro' 100 ga chiqing.",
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
