# Cactus — Google Play release kit

Everything Play Console asks for, ready to copy. Generated graphics are in this folder.

| Item | Value / file |
|---|---|
| Application ID | `uz.cactus.app` (permanent) |
| Version | `1.0.0` (versionCode `1`). Bump `version:` in `pubspec.yaml` for every upload (e.g. `1.0.1+2`). |
| Target SDK | 36 (Android 16), min SDK 24 |
| App icon 512×512 | `play-icon-512.png` |
| Feature graphic 1024×500 | `feature-graphic-1024x500.png` |
| Phone screenshots | **You take them:** 2–8 screenshots (portrait, 9:16, at least 1080 px wide). Suggested: home path, investigation, call simulation, result with stat growth, trophies, leagues. |
| Privacy policy URL | `https://api.example.com/privacy/` |
| Account deletion URL | `https://api.example.com/account/delete/` |
| Contact email | `support@example.com` |
| Category | Education (alternative: Game → Educational) |

---

## 1. Create the upload key (once — keep it forever)

Run this yourself; it asks for a password, which only you should know:

```powershell
keytool -genkey -v -keystore $env:USERPROFILE\cactus-upload-keystore.jks -storetype JKS -keyalg RSA -keysize 2048 -validity 10000 -alias upload
```

(`keytool` ships with Android Studio: `"C:\Program Files\Android\Android Studio\jbr\bin\keytool.exe"` if it is not on PATH.)

Then create `mobile/android/key.properties` (git-ignored, never share it):

```properties
storePassword=<your-store-password>
keyPassword=<your-key-password>
keyAlias=upload
storeFile=/path/to/cactus-upload-keystore.jks
```

Back up the `.jks` file and the password (password manager + offline copy). With Play App Signing, Google keeps the real app-signing key, and a lost upload key can be reset through Play support. Keeping the backup still saves weeks.

## 2. Build the bundle

```bash
cd mobile && flutter build appbundle --release --dart-define=API_BASE_URL=https://api.example.com
```

Upload `build/app/outputs/bundle/release/app-release.aab`. Without `key.properties` the build is signed with the debug key, and Play rejects it.

## 3. Play Console checklist

1. **Create app:** name `Cactus: Anti-Fraud Detective`, default language Uzbek (or English), type **App**, **Free**.
2. **Testing first.** New *personal* developer accounts must run a **closed test with at least 12 testers for 14 days** before they can publish to production. Upload the `.aab` to *Closed testing* and invite the testers by email or Google Group.
3. **App content:**
   - *Privacy policy:* URL above.
   - *App access:* choose **"All or some functionality is restricted"** and add login instructions with a **test account** (username + password) for Google's reviewers. Create that account in the app beforehand and keep it active.
   - *Ads:* **No ads**.
   - *Content rating:* fill the IARC questionnaire. Category is Education/Reference. There is no violence, sexual content, gambling or user-to-user chat with strangers. The simulated fraud dialogues are scripted or AI-generated training content.
   - *Target audience:* **18+** (corporate training). This keeps the app out of the Families policy.
   - *Data safety:* see section 4.
   - *Account deletion:* URL above. In the app it is under Profile → Settings → Delete account.
   - *Government / financial features:* none (the app is a training game; it does not handle real money).
4. **Store listing:** texts from section 5, graphics from this folder, your screenshots.

## 4. Data safety form (matches the privacy policy and the code)

**Does the app collect or share user data?** Yes, it collects data. It does not share it for advertising.
**Is data encrypted in transit?** Answer **No** for now: the server uses plain HTTP. Switch to **Yes** after the domain and HTTPS are set up. That is strongly recommended before production.
**Can users request deletion?** Yes, in the app and at the account deletion URL.

| Data type | Collected | Shared | Optional? | Purpose |
|---|---|---|---|---|
| Personal info → Email address | Yes | No | Required | Account management |
| Personal info → Name (display name / username) | Yes | No | Required | App functionality, Account management |
| Personal info → Other info (organization / department) | Yes | No | Optional | App functionality |
| App activity → App interactions (cases played, verdicts, scores) | Yes | No | Required | App functionality, Analytics (in-app stats) |
| App activity → Other user-generated content (messages typed in training dialogues) | Yes | **Yes**: sent to Google Gemini / OpenRouter to generate the simulated caller's reply | Required | App functionality |
| Audio → Voice or sound recordings | **No**. Speech is converted to text on the device by the phone's speech service, and only text is sent. | — | — | — |
| App info and performance → Crash logs / diagnostics | No | — | — | — |
| Device or other IDs | No | — | — | — |

Permissions to justify if asked: **RECORD_AUDIO**, used only after the user taps the microphone button in the voice-call training. **INTERNET**, used to talk to the game server.

## 5. Store listing texts

Title: **Cactus: Anti-Fraud Detective** (28/30 characters)

### O'zbekcha
**Qisqa tavsif (80):** Firibgarlarni fosh eting: soxta SMS, qo'ng'iroq va to'lovlarni o'yinda o'rganing

**To'liq tavsif:**
Cactus — firibgarlikka qarshi detektiv o'yini. Bu yerda o'rganish g'alabaga intilishning tabiiy natijasi.

Har bir ish — real hayotdagi tuzoq: yutuqli SMS, "bankdan" qo'ng'iroq, soxta to'lov cheki, qalbaki hujjat. Dalillarni toping, suhbatdoshni savolga tuting, tekshiruv vositalarini ishlating va hukm chiqaring: haqiqiy xodimmi yoki firibgar?

• 4 ta qobiliyat: Ziyraklik, Sezgi, Tezlik, Matonat. Ular qanday o'ynashingizga qarab o'sadi va o'yinni o'zgartiradi.
• Shahar obro'si (0–100), haftalik va oylik reytinglar, Shon-sharaf zali.
• 11 ta yutuq, oddiydan afsonaviygacha.
• Jonli qo'ng'iroq simulyatsiyasi: firibgar sizga bosim o'tkazadi, siz esa xotirjam qolasiz.
• Mavsumiy boss: har ikki oyda eng murakkab hujum.
• O'zbek, rus va ingliz tillarida.

Jamoangiz bilan o'ynang: rahbarlar jamoaning qaysi sohalarda kuchli ekanini ko'radi.
Cactus — qancha ko'p o'ynasangiz, sizni aldash shuncha qiyin.

### Русский
**Краткое описание (80):** Разоблачайте мошенников: учитесь распознавать SMS, звонки и фальшивые платежи

**Полное описание:**
Cactus — детективная игра против мошенничества, где обучение становится побочным эффектом желания победить.

Каждое дело — реальная схема: выигрышные SMS, звонок «из банка», фальшивый чек, поддельный документ. Ищите улики, задавайте вопросы собеседнику, используйте инструменты проверки и выносите вердикт: настоящий сотрудник или мошенник?

• 4 навыка — Внимание, Интуиция, Скорость, Стойкость — растут от вашего стиля игры и меняют саму игру.
• Репутация в городе (0–100), недельные и месячные рейтинги, Зал славы.
• 11 достижений — от обычных до мифических.
• Симуляция живого звонка: мошенник давит, а вы сохраняете хладнокровие.
• Сезонный босс — самая сложная атака каждые два месяца.
• Узбекский, русский и английский языки.

Играйте командой: руководители видят, в чём команда сильна.
Cactus — чем больше играете, тем сложнее вас обмануть.

### English
**Short description (80):** Catch scammers: learn to spot fake SMS, calls and payments in a detective game

**Full description:**
Cactus is an anti-fraud detective game where learning is the side effect of wanting to win.

Every case is a real-world trap: prize SMS, a "bank" phone call, a fake payment receipt, a forged document. Find the clues, question the caller, use verification tools and deliver your verdict: genuine colleague or fraudster?

• 4 character stats (Awareness, Intuition, Speed, Resilience) grow with the way you play and change the game itself.
• City reputation (0–100), weekly and monthly leaderboards, and a Hall of Fame.
• 11 achievements, from Common to Mythic.
• Live call simulation: the fraudster applies pressure, you stay calm.
• A seasonal final boss, the toughest attack, every two months.
• Uzbek, Russian and English.

Play as a team: managers see where the team is strong.
Cactus: the more you play, the harder it is to fool you.

## 6. Before going to production (recommended)

- **HTTPS:** point a domain at the server, add a Let's Encrypt certificate, then:
  - set `productionBaseUrl` in `lib/core/config/app_env.dart` to `https://…`;
  - set `android:usesCleartextTraffic` in `AndroidManifest.xml` to `false`;
  - update the privacy policy and account-deletion URLs;
  - set the Data safety "encrypted in transit" answer to **Yes**.
- **Server:** deploy the latest backend (`git pull && docker compose up -d --build`) so `/privacy/` and `/account/delete/` exist before you submit.
