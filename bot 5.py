
import asyncio, os
import psycopg
from psycopg.rows import dict_row
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

TOKEN = os.getenv("BOT_TOKEN", "BU_YERGA_TOKEN_YOZING")
bot = Bot(TOKEN)
dp = Dispatcher()
class Baza:
    """Ulanish uzilsa (Neon uxlab qolsa) o'zi qayta ulanadi."""
    def __init__(self):
        self.ulan()
    def ulan(self):
        self.db = psycopg.connect(os.environ["DATABASE_URL"], autocommit=True, row_factory=dict_row)
    def execute(self, sql, params=None):
        for urinish in range(2):
            try:
                cur = self.db.cursor()
                cur.execute(sql, params or ())
                return cur
            except psycopg.OperationalError:
                if urinish == 1: raise
                try: self.db.close()
                except Exception: pass
                self.ulan()
c = Baza()
c.execute("CREATE TABLE IF NOT EXISTS users(id BIGINT PRIMARY KEY, name TEXT, sinf INTEGER, coins INTEGER DEFAULT 0)")
c.execute("CREATE TABLE IF NOT EXISTS questions(id SERIAL PRIMARY KEY, user_id BIGINT, fan TEXT, text TEXT, status TEXT DEFAULT 'ochiq')")
c.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS role TEXT DEFAULT 'oquvchi'")
c.execute("CREATE TABLE IF NOT EXISTS books(id SERIAL PRIMARY KEY, user_id BIGINT, title TEXT, author TEXT, status TEXT DEFAULT 'mavjud')")

FANLAR = ["Matematika","Ingliz tili","Fizika","Kimyo","Tarix"]
# 5 fan x 6 mavzu = 30 ta tayanch mavzu. Matnlarni keyin to'ldirib borasiz.
MAVZULAR = {
 "Matematika": ["Kasrlar","Foizlar","Tenglamalar","Daraja","Geometriya asoslari","Proporsiya"],
 "Ingliz tili": ["Present Simple","Past Simple","To be fe'li","Artikllar","Modal fe'llar","Savol tuzish"],
 "Fizika": ["Tezlik","Kuch","Bosim","Energiya","Elektr toki","Issiqlik"],
 "Kimyo": ["Atom","Molekula","Kislotalar","Tuzlar","Oksidlar","Davriy jadval"],
 "Tarix": ["Qadimgi dunyo","Amir Temur","Buyuk ipak yo'li","Xonliklar","Mustaqillik","Ikkinchi jahon urushi"],
}
MATN = {
 "Kasrlar": "Kasr — butunning bir qismi.\n1) Surat yuqorida, maxraj pastda.\n2) Maxraj nechta bo'lakligini bildiradi.\n3) Qo'shishda maxrajlar tenglashtiriladi.\nMisol: 1/2 + 1/4 = 3/4",
 "Foizlar": "Foiz — yuzdan bir qism.\n1) 1% = 1/100.\n2) Sonning foizini topish: son x foiz / 100.\nMisol: 200 ning 10% i = 20",
 "Present Simple": "Har kuni takrorlanadigan ishlar uchun.\n1) I/You/We/They + fe'l.\n2) He/She/It + fe'l + s.\nMisol: He plays football every day.",
}
def mavzu_matni(m):
    return MATN.get(m, f"📌 {m}\n\nBu mavzuning tayanch matni tez orada qo'shiladi.\nTushunmagan joyingizni 'Darsdosh (savol-javob)' bo'limida so'rang.")

class Holat(StatesGroup):
    sinf = State(); savol_fan = State(); savol = State(); javob = State(); kitob_nomi = State(); kitob_muallif = State()

def menu():
    return ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="📚 Tayanch mavzular"), KeyboardButton(text="🤝 Darsdosh (savol-javob)")],
        [KeyboardButton(text="📖 Kitoblar katalogi"), KeyboardButton(text="🪙 Mening koinlarim va reyting")],
        [KeyboardButton(text="👤 Profilim")]], resize_keyboard=True)

def fanlar_kb(prefix):
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=f, callback_data=f"{prefix}:{f}")] for f in FANLAR])

def coin(uid, n):
    c.execute("UPDATE users SET coins=coins+%s WHERE id=%s", (n, uid))

@dp.message(CommandStart())
async def start(m: Message, state: FSMContext):
    from aiogram.types import WebAppInfo
    base = os.getenv("RENDER_EXTERNAL_URL", "")
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🚀 Ilovani ochish", web_app=WebAppInfo(url=base + "/app"))]])
    await m.answer(
        "Assalomu alaykum! DARSDOSHga xush kelibsiz 🎓\n\n"
        "Bu yerda darsda qolib ketgan mavzuni 3-5 daqiqada tiklaysiz, "
        "qiyin mavzuni qadam-baqadam tushunasiz, test bilan o'zingizni sinaysiz "
        "va faolligingiz uchun koin yig'asiz.\n\n"
        "Boshlash uchun ilovani oching 👇", reply_markup=kb)
    await m.answer("Botning o'zidan ham foydalanishingiz mumkin:", reply_markup=menu())

@dp.callback_query(F.data.startswith("sinf:"))
async def sinf_tanla(cb: CallbackQuery):
    sinf = int(cb.data.split(":")[1])
    c.execute("INSERT INTO users(id,name,sinf) VALUES(%s,%s,%s) ON CONFLICT (id) DO UPDATE SET name=EXCLUDED.name, sinf=EXCLUDED.sinf",
              (cb.from_user.id, cb.from_user.first_name, sinf))
    await cb.message.answer(f"{sinf}-sinf tanlandi ✅ Endi menyudan tanlang:", reply_markup=menu()); await cb.answer()

# --- Tayanch mavzular ---
@dp.message(F.text == "📚 Tayanch mavzular")
async def tayanch(m: Message):
    await m.answer("Qaysi fandan tayanch mavzu kerak? Har mavzu 3-5 daqiqada o'qiladi.", reply_markup=fanlar_kb("fan"))

@dp.callback_query(F.data.startswith("fan:"))
async def mavzular(cb: CallbackQuery):
    fan = cb.data.split(":",1)[1]
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=t, callback_data=f"mavzu:{t}")] for t in MAVZULAR[fan]])
    await cb.message.answer(f"{fan} — tayanch mavzular:", reply_markup=kb); await cb.answer()

@dp.callback_query(F.data.startswith("mavzu:"))
async def mavzu(cb: CallbackQuery):
    await cb.message.answer(mavzu_matni(cb.data.split(":",1)[1])); await cb.answer()

# --- Darsdosh savol-javob ---
@dp.message(F.text == "🤝 Darsdosh (savol-javob)")
async def darsdosh(m: Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="❓ Savol berish", callback_data="savol_ber")],
        [InlineKeyboardButton(text="💬 Savollarga javob berish (+10 koin)", callback_data="savollar")]])
    await m.answer("Tengdoshlar yordami: savol bering yoki boshqalarga yordam berib koin yig'ing.", reply_markup=kb)

@dp.callback_query(F.data == "savol_ber")
async def savol_fan(cb: CallbackQuery, state: FSMContext):
    await state.set_state(Holat.savol_fan)
    await cb.message.answer("Savol qaysi fandan?", reply_markup=fanlar_kb("savolfan")); await cb.answer()

@dp.callback_query(F.data.startswith("savolfan:"))
async def savol_yoz(cb: CallbackQuery, state: FSMContext):
    await state.update_data(fan=cb.data.split(":",1)[1]); await state.set_state(Holat.savol)
    await cb.message.answer("Savolingizni yozib yuboring:"); await cb.answer()

@dp.message(Holat.savol)
async def savol_saqlash(m: Message, state: FSMContext):
    fan = (await state.get_data())["fan"]; await state.clear()
    c.execute("INSERT INTO questions(user_id,fan,text) VALUES(%s,%s,%s)", (m.from_user.id, fan, m.text))
    await m.answer("Savolingiz joylandi ✅ Tengdoshlaringiz javob beradi.", reply_markup=menu())

@dp.callback_query(F.data == "savollar")
async def savollar(cb: CallbackQuery):
    rows = c.execute("SELECT * FROM questions WHERE status='ochiq' AND user_id!=%s ORDER BY id DESC LIMIT 10", (cb.from_user.id,)).fetchall()
    if not rows:
        await cb.message.answer("Hozircha ochiq savollar yo'q. Keyinroq qarang 🙂"); await cb.answer(); return
    for q in rows:
        kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="✍️ Javob berish", callback_data=f"javob:{q['id']}")]])
        await cb.message.answer(f"❓ [{q['fan']}] {q['text']}", reply_markup=kb)
    await cb.answer()

@dp.callback_query(F.data.startswith("javob:"))
async def javob_yoz(cb: CallbackQuery, state: FSMContext):
    await state.update_data(qid=int(cb.data.split(":")[1])); await state.set_state(Holat.javob)
    await cb.message.answer("Javobingizni yozing:"); await cb.answer()

@dp.message(Holat.javob)
async def javob_saqlash(m: Message, state: FSMContext):
    qid = (await state.get_data())["qid"]; await state.clear()
    q = c.execute("SELECT * FROM questions WHERE id=%s", (qid,)).fetchone()
    if not q or q["status"] != "ochiq":
        await m.answer("Bu savolga allaqachon javob berilgan."); return
    c.execute("UPDATE questions SET status='yopiq' WHERE id=%s", (qid,))
    coin(m.from_user.id, 10)
    try: await bot.send_message(q["user_id"], f"💬 Savolingizga javob keldi:\nSavol: {q['text']}\nJavob: {m.text}")
    except: pass
    await m.answer("Rahmat! +10 koin oldingiz 🪙", reply_markup=menu())

# --- Kitoblar katalogi ---
@dp.message(F.text == "📖 Kitoblar katalogi")
async def kitoblar(m: Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📚 Kitoblarni ko'rish", callback_data="kitob_royxat")],
        [InlineKeyboardButton(text="➕ Kitob qo'shish", callback_data="kitob_qosh")]])
    await m.answer("Badiiy va qo'shimcha kitoblar almashinuvi maktab kutubxonasi orqali o'tadi.", reply_markup=kb)

@dp.callback_query(F.data == "kitob_royxat")
async def kitob_royxat(cb: CallbackQuery):
    rows = c.execute("SELECT * FROM books WHERE status='mavjud' ORDER BY id DESC LIMIT 20").fetchall()
    if not rows:
        await cb.message.answer("Katalog hozircha bo'sh. Birinchi bo'lib kitob qo'shing!"); await cb.answer(); return
    for b in rows:
        kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🙋 Menga kerak", callback_data=f"kitob_ol:{b['id']}")]])
        await cb.message.answer(f"📖 {b['title']} — {b['author']}", reply_markup=kb)
    await cb.answer()

@dp.callback_query(F.data.startswith("kitob_ol:"))
async def kitob_ol(cb: CallbackQuery):
    b = c.execute("SELECT * FROM books WHERE id=%s", (int(cb.data.split(":")[1]),)).fetchone()
    if b:
        try: await bot.send_message(b["user_id"], f"📖 '{b['title']}' kitobingiz {cb.from_user.first_name}ga kerak. Almashinuvni kutubxona orqali kelishing.")
        except: pass
    await cb.message.answer("So'rov yuborildi ✅ Kitobni kutubxona orqali olasiz."); await cb.answer()

@dp.callback_query(F.data == "kitob_qosh")
async def kitob_qosh(cb: CallbackQuery, state: FSMContext):
    await state.set_state(Holat.kitob_nomi); await cb.message.answer("Kitob nomini yozing:"); await cb.answer()

@dp.message(Holat.kitob_nomi)
async def kitob_muallif(m: Message, state: FSMContext):
    await state.update_data(title=m.text); await state.set_state(Holat.kitob_muallif)
    await m.answer("Muallifini yozing:")

@dp.message(Holat.kitob_muallif)
async def kitob_saqlash(m: Message, state: FSMContext):
    title = (await state.get_data())["title"]; await state.clear()
    c.execute("INSERT INTO books(user_id,title,author) VALUES(%s,%s,%s)", (m.from_user.id, title, m.text))
    coin(m.from_user.id, 5)
    await m.answer("Kitob katalogga qo'shildi ✅ +5 koin 🪙", reply_markup=menu())

# --- Koin va reyting ---
@dp.message(F.text == "🪙 Mening koinlarim va reyting")
async def koinlar(m: Message):
    u = c.execute("SELECT * FROM users WHERE id=%s", (m.from_user.id,)).fetchone()
    top = c.execute("SELECT name,sinf,coins FROM users ORDER BY coins DESC LIMIT 10").fetchall()
    txt = f"🪙 Sizning koinlaringiz: {u['coins'] if u else 0}\n\n🏆 Reyting:\n"
    txt += "\n".join(f"{i+1}. {t['name']} ({t['sinf']}-sinf) — {t['coins']} koin" for i,t in enumerate(top)) or "Hali hech kim yo'q"
    txt += "\n\nOy yakunida eng faol o'quvchilar kitob va sovg'alar oladi 🎁"
    await m.answer(txt)

# --- Profil ---
@dp.message(F.text == "👤 Profilim")
async def profil(m: Message):
    u = c.execute("SELECT * FROM users WHERE id=%s", (m.from_user.id,)).fetchone()
    if not u: await m.answer("Avval /start bosing."); return
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="Sinfni o'zgartirish", callback_data="sinf_ozgartir")]])
    await m.answer(f"👤 {u['name']}\n🎓 {u['sinf']}-sinf\n🪙 {u['coins']} koin", reply_markup=kb)

@dp.callback_query(F.data == "sinf_ozgartir")
async def sinf_ozgartir(cb: CallbackQuery):
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=f"{i}-sinf", callback_data=f"sinf:{i}") for i in range(6,12)]])
    await cb.message.answer("Nechanchi sinfdasiz?", reply_markup=kb); await cb.answer()


# --- Mini App ---
import hashlib, hmac, json as _json
from urllib.parse import parse_qsl

def tg_user(init_data):
    """Telegram imzosini tekshirib, foydalanuvchini qaytaradi."""
    if not init_data: return None
    juft = dict(parse_qsl(init_data))
    imzo = juft.pop("hash", "")
    tekshiruv = "\n".join(f"{k}={juft[k]}" for k in sorted(juft))
    kalit = hmac.new(b"WebAppData", TOKEN.encode(), hashlib.sha256).digest()
    hisob = hmac.new(kalit, tekshiruv.encode(), hashlib.sha256).hexdigest()
    if hisob != imzo: return None
    return _json.loads(juft.get("user", "{}"))

MINIAPP_HTML = '<!DOCTYPE html><html lang="uz"><head><meta charset="UTF-8">\n<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1">\n<title>Darsdosh</title><script src="https://telegram.org/js/telegram-web-app.js"></script>\n<style>\n*{box-sizing:border-box;font-family:-apple-system,system-ui,sans-serif}\nbody{margin:0;background:#111;color:#f5f1e8;padding:16px 16px 90px}\nh1{font-size:34px;margin:8px 0} h2{font-size:22px} .sub{color:#b9b3a4;line-height:1.5}\n.card{background:#1d1d24;border:1px solid #2c2c38;border-radius:18px;padding:16px;margin:12px 0}\n.btn{display:block;width:100%;padding:15px;border:0;border-radius:14px;background:#2b3a8f;color:#fff;font-size:16px;font-weight:700;margin:8px 0;cursor:pointer}\n.btn.alt{background:#26262f;color:#f5f1e8}.btn.sel{background:#e8b93e;color:#111}\n.row{display:flex;gap:8px;flex-wrap:wrap}.row .btn{flex:1;min-width:70px}\n.tabs{display:flex;gap:6px;margin:12px 0}.tabs button{flex:1;padding:10px 4px;border-radius:10px;border:0;background:#26262f;color:#ccc;font-weight:600}\n.tabs button.on{background:#2b3a8f;color:#fff}\nli{margin:8px 0;line-height:1.5}.coin{color:#e8b93e;font-weight:800}\n.opt{text-align:left}.ok{background:#1e6b3a!important}.bad{background:#8f2b2b!important}\n.nav{position:fixed;left:0;right:0;bottom:0;background:#17171e;display:flex;padding:10px;gap:8px}\n.nav button{flex:1;padding:12px;border:0;border-radius:12px;background:#26262f;color:#fff;font-weight:700}\n.hide{display:none}\n</style></head><body>\n<div id="ekran"></div>\n<div class="nav hide" id="nav">\n<button onclick="bosh()">🏠 Bosh</button><button onclick="fanlar()">📚 Fanlar</button><button onclick="profil()">👤 Profil</button>\n</div>\n<script>\nconst tg=window.Telegram?.WebApp; tg?.ready(); tg?.expand();\nconst KONTENT={"Matematika": [{"nom": "Hosila", "qisqa": ["Hosila funksiyaning o\'zgarish tezligini bildiradi.", "(x^n)\' = n·x^(n-1)", "O\'zgarmas sonning hosilasi 0 ga teng."], "qadamlar": ["Darajani oldinga ko\'paytuvchi qilib tushiring.", "Darajani 1 ga kamaytiring.", "O\'zgarmas had yo\'qoladi."], "faktlar": ["(x^3)\' = 3x^2", "(5x)\' = 5", "(7)\' = 0"], "test": [{"savol": "(x^4)\' nechaga teng?", "variantlar": ["4x^3", "x^3", "4x", "x^5"], "togri": 0, "izoh": "Daraja 4 oldinga tushadi, daraja 3 bo\'ladi."}, {"savol": "(3x^2)\' nechaga teng?", "variantlar": ["3x", "6x", "6x^2", "x"], "togri": 1, "izoh": "3·2=6, daraja 1 ga kamayadi: 6x."}, {"savol": "(10)\' nechaga teng?", "variantlar": ["10", "1", "0", "x"], "togri": 2, "izoh": "O\'zgarmas son o\'zgarmaydi, tezligi 0."}]}, {"nom": "Integral", "qisqa": ["Integral hosilaning teskarisi: yuzani topadi.", "∫x^n dx = x^(n+1)/(n+1) + C", "Oxiriga +C qo\'shish shart."], "qadamlar": ["Darajani 1 ga oshiring.", "Yangi darajaga bo\'ling.", "+C yozishni unutmang."], "faktlar": ["∫x dx = x^2/2 + C", "∫5 dx = 5x + C"], "test": [{"savol": "∫x^2 dx = ?", "variantlar": ["2x + C", "x^3/3 + C", "x^3 + C", "x/3 + C"], "togri": 1, "izoh": "Daraja 3 bo\'ladi va 3 ga bo\'linadi."}, {"savol": "∫7 dx = ?", "variantlar": ["7x + C", "7 + C", "x + C", "0"], "togri": 0, "izoh": "O\'zgarmas son x ga ko\'payadi."}, {"savol": "Nega +C yoziladi?", "variantlar": ["Bezash uchun", "Hosilada o\'zgarmas yo\'qolgani uchun", "Majburiy emas", "Xato"], "togri": 1, "izoh": "Har xil o\'zgarmaslar bir xil hosila beradi."}]}, {"nom": "Logarifm", "qisqa": ["log_a(b) — a ni nechanchi darajaga ko\'tarsak b chiqadi, shuni bildiradi.", "log_2(8) = 3, chunki 2^3 = 8.", "Ko\'paytma logarifmi yig\'indiga aylanadi."], "qadamlar": ["Asosni yozing.", "Natija qaysi daraja ekanini toping.", "Tekshiring: asos^javob = son bo\'lishi kerak."], "faktlar": ["log_3(9)=2", "log_10(1000)=3", "ln e = 1"], "test": [{"savol": "log_2(16) = ?", "variantlar": ["4", "8", "2", "16"], "togri": 0, "izoh": "2^4=16."}, {"savol": "log_5(25) = ?", "variantlar": ["5", "2", "25", "1"], "togri": 1, "izoh": "5^2=25."}, {"savol": "log_10(100) = ?", "variantlar": ["10", "100", "2", "1"], "togri": 2, "izoh": "10^2=100."}]}, {"nom": "Trigonometriya", "qisqa": ["sin^2x + cos^2x = 1 — asosiy ayniyat.", "sin 30° = 1/2, cos 60° = 1/2.", "tg x = sin x / cos x."], "qadamlar": ["Burchakni aniqlang.", "Jadval qiymatini eslang.", "Ayniyat bilan tekshiring."], "faktlar": ["sin 90° = 1", "cos 0° = 1", "tg 45° = 1"], "test": [{"savol": "sin 30° = ?", "variantlar": ["1/2", "1", "0", "√3/2"], "togri": 0, "izoh": "30 gradusda sinus yarmiga teng."}, {"savol": "sin^2x+cos^2x = ?", "variantlar": ["0", "2", "1", "x"], "togri": 2, "izoh": "Asosiy trigonometrik ayniyat."}, {"savol": "tg 45° = ?", "variantlar": ["0", "1", "1/2", "2"], "togri": 1, "izoh": "sin va cos teng bo\'lgani uchun nisbat 1."}]}, {"nom": "Ehtimollik", "qisqa": ["Ehtimollik = qulay holatlar / barcha holatlar.", "Qiymati 0 bilan 1 orasida bo\'ladi.", "Tanga tashlashda gerb ehtimoli 1/2."], "qadamlar": ["Barcha holatlarni sanang.", "Qulay holatlarni sanang.", "Bo\'ling."], "faktlar": ["P = m/n", "0 ≤ P ≤ 1"], "test": [{"savol": "Tanga tashlansa gerb ehtimoli?", "variantlar": ["1", "1/2", "1/4", "0"], "togri": 1, "izoh": "2 holatdan 1 tasi qulay."}, {"savol": "Kubikda 6 chiqish ehtimoli?", "variantlar": ["1/6", "1/2", "6", "1"], "togri": 0, "izoh": "6 holatdan 1 tasi."}, {"savol": "Ehtimollik 1,5 bo\'lishi mumkinmi?", "variantlar": ["Ha", "Yo\'q"], "togri": 1, "izoh": "Ehtimollik 1 dan oshmaydi."}]}], "Ingliz tili": [{"nom": "Present Perfect", "qisqa": ["O\'tgan ish, natijasi hozir muhim bo\'lsa ishlatiladi.", "have/has + V3 (uchinchi shakl).", "already, just, ever, never bilan ko\'p keladi."], "qadamlar": ["Ega I/you/we/they bo\'lsa have, he/she/it bo\'lsa has.", "Fe\'lning 3-shaklini qo\'ying.", "Vaqt aniq aytilmasligi kerak."], "faktlar": ["I have finished.", "She has just come.", "Have you ever been to London?"], "test": [{"savol": "She ___ her homework already.", "variantlar": ["have done", "has done", "did do", "does"], "togri": 1, "izoh": "She bilan has ishlatiladi."}, {"savol": "I have ___ seen this film.", "variantlar": ["ever", "never", "yesterday", "ago"], "togri": 1, "izoh": "Inkor ma\'noda never keladi."}, {"savol": "Present Perfect formulasi?", "variantlar": ["have/has + V3", "will + V1", "am + V-ing", "did + V1"], "togri": 0, "izoh": "have/has va fe\'lning 3-shakli."}]}, {"nom": "Conditionals", "qisqa": ["Shart gaplar: If + shart, natija.", "1-tur: If + Present Simple, will + V1.", "2-tur: If + Past Simple, would + V1."], "qadamlar": ["Shart realmi yoki xayoliymi, aniqlang.", "Real bo\'lsa 1-tur, xayoliy bo\'lsa 2-tur.", "If qismida will ishlatilmaydi."], "faktlar": ["If it rains, I will stay home.", "If I were rich, I would travel."], "test": [{"savol": "If it rains tomorrow, we ___ at home.", "variantlar": ["will stay", "would stay", "stay yesterday", "stayed"], "togri": 0, "izoh": "Real shart: will ishlatiladi."}, {"savol": "If I ___ you, I would study more.", "variantlar": ["am", "were", "will be", "be"], "togri": 1, "izoh": "2-turda were ishlatiladi."}, {"savol": "If qismida qaysi ishlatilmaydi?", "variantlar": ["Present Simple", "Past Simple", "will"], "togri": 2, "izoh": "If dan keyin will qo\'yilmaydi."}]}, {"nom": "Passive Voice", "qisqa": ["Ish kim tomonidan qilingani emas, o\'zi muhim bo\'lsa ishlatiladi.", "be + V3 formulasi.", "Zamon be fe\'lida ko\'rinadi."], "qadamlar": ["Obyektni gap boshiga oling.", "Zamonga mos be qo\'ying.", "Fe\'lning 3-shaklini yozing."], "faktlar": ["The house was built in 2020.", "English is spoken here."], "test": [{"savol": "The letter ___ yesterday.", "variantlar": ["sent", "was sent", "sends", "send"], "togri": 1, "izoh": "O\'tgan zamon passivi: was + V3."}, {"savol": "Passive formulasi?", "variantlar": ["be + V3", "have + V1", "will + be", "do + V3"], "togri": 0, "izoh": "be fe\'li va 3-shakl."}, {"savol": "This book ___ by many students.", "variantlar": ["read", "is read", "reads", "reading"], "togri": 1, "izoh": "Hozirgi zamon passivi: is + V3."}]}, {"nom": "Reported Speech", "qisqa": ["Birovning gapini yetkazishda zamon bir qadam orqaga suriladi.", "Present Simple → Past Simple.", "today → that day, tomorrow → the next day."], "qadamlar": ["Aytgan odamning gapini oling.", "Zamonni orqaga suring.", "Olmosh va vaqt so\'zlarini o\'zgartiring."], "faktlar": ["He said he was busy.", "She said she would come."], "test": [{"savol": "He said: \'I am tired\' → He said he ___ tired.", "variantlar": ["is", "was", "am", "be"], "togri": 1, "izoh": "Present Past ga aylanadi."}, {"savol": "\'I will help\' → He said he ___ help.", "variantlar": ["will", "would", "can", "shall"], "togri": 1, "izoh": "will would ga aylanadi."}, {"savol": "tomorrow reported speechda?", "variantlar": ["that day", "the next day", "yesterday", "today"], "togri": 1, "izoh": "Ertaga keyingi kunga aylanadi."}]}, {"nom": "Modal fe\'llar", "qisqa": ["can — qila olish, must — shart, should — maslahat.", "Modal dan keyin fe\'l to siz keladi.", "Uchinchi shaxsda s qo\'shilmaydi."], "qadamlar": ["Ma\'noni aniqlang: imkoniyat, majburiyat yoki maslahat.", "Modal ni tanlang.", "Fe\'lni asosiy shaklda qo\'ying."], "faktlar": ["You should rest.", "He can swim.", "We must go."], "test": [{"savol": "You look tired. You ___ rest.", "variantlar": ["should", "must to", "cans", "should to"], "togri": 0, "izoh": "Maslahat uchun should."}, {"savol": "He ___ speak English well.", "variantlar": ["cans", "can", "can to", "is can"], "togri": 1, "izoh": "can dan keyin s ham, to ham yo\'q."}, {"savol": "Students ___ wear uniform. (qoida)", "variantlar": ["should to", "must", "can to", "mights"], "togri": 1, "izoh": "Majburiyat: must."}]}]};\nlet ME={name:tg?.initDataUnsafe?.user?.first_name||"Mehmon",coins:0,sinf:null,role:null};\nlet tanlov={role:"oquvchi",sinf:11};\nconst E=document.getElementById(\'ekran\');\nasync function api(yol,body){\n  try{const r=await fetch(yol,{method:\'POST\',headers:{\'Content-Type\':\'application/json\'},\n    body:JSON.stringify({initData:tg?.initData||"",...body})});return await r.json();}catch(e){return {};}\n}\nasync function boshlanish(){\n  const m=await api(\'/api/me\',{});\n  if(m && m.sinf){ME={...ME,...m};bosh();}else{salom();}\n}\nfunction salom(){\n  E.innerHTML=`<h1>DARSDOSH</h1><p class="sub">Assalomu alaykum, ${ME.name}! 👋<br>\n  Qolib ketgan mavzuni tez tiklang, qiyinini qadam-baqadam tushuning, test bilan sinang.</p>\n  <div class="card"><b>Siz kimsiz?</b><div class="row" id="rol"></div></div>\n  <div class="card"><b>Nechanchi sinf?</b><div class="row" id="sinf"></div></div>\n  <button class="btn" onclick="boshlash()">Boshlash 🚀</button>`;\n  chiz();\n}\nfunction chiz(){\n  document.getElementById(\'rol\').innerHTML=[["oquvchi","🎓 O\'quvchi"],["oqituvchi","👩\u200d🏫 O\'qituvchi"]]\n    .map(([v,t])=>`<button class="btn alt ${tanlov.role==v?\'sel\':\'\'}" onclick="tanlov.role=\'${v}\';chiz()">${t}</button>`).join(\'\');\n  document.getElementById(\'sinf\').innerHTML=[6,7,8,9,10,11]\n    .map(s=>`<button class="btn alt ${tanlov.sinf==s?\'sel\':\'\'}" onclick="tanlov.sinf=${s};chiz()">${s}</button>`).join(\'\');\n}\nasync function boshlash(){\n  ME={...ME,...tanlov};\n  await api(\'/api/profile\',{role:tanlov.role,sinf:tanlov.sinf});\n  bosh();\n}\nfunction bosh(){\n  document.getElementById(\'nav\').classList.remove(\'hide\');\n  if(ME.role==\'oqituvchi\'){\n    E.innerHTML=`<h2>👩\u200d🏫 O\'qituvchi paneli</h2><p class="sub">${ME.sinf}-sinf bo\'yicha tahlil shu yerda chiqadi.\n    Hozircha demo: o\'quvchilar test ishlagach, qiyin mavzular ro\'yxati shu yerda paydo bo\'ladi.</p>\n    <div class="card">📊 Qiyin mavzular<br><span class="sub">Ma\'lumot yig\'ilmoqda</span></div>\n    <div class="card">🧑\u200d🎓 Qiynalayotgan o\'quvchilar<br><span class="sub">Ma\'lumot yig\'ilmoqda</span></div>`;\n    return;\n  }\n  E.innerHTML=`<h2>Salom, ${ME.name}! 👋</h2>\n  <p class="sub">${ME.sinf}-sinf · <span class="coin">🪙 ${ME.coins||0} koin</span></p>\n  <div class="card"><b>Bugun nima qilamiz?</b>\n  <button class="btn" onclick="fanlar()">📚 Mavzuni tiklash</button>\n  <button class="btn alt" onclick="fanlar()">🧩 Qadam-baqadam tushunish</button>\n  <button class="btn alt" onclick="fanlar()">⚡ Tezkor faktlar</button>\n  <button class="btn alt" onclick="fanlar()">✍️ Test bilan sinash</button></div>\n  <p class="sub">Demo kontent: 11-sinf Matematika va Ingliz tili to\'liq tayyor. Boshqa fanlar tez orada.</p>`;\n}\nfunction fanlar(){\n  document.getElementById(\'nav\').classList.remove(\'hide\');\n  E.innerHTML=`<h2>Fan tanlang</h2>`+Object.keys(KONTENT).map(f=>\n   `<button class="btn alt" onclick="mavzular(\'${f}\')">${f==\'Matematika\'?\'🔢\':\'🇬🇧\'} ${f}</button>`).join(\'\')\n   +["Fizika","Kimyo","Tarix","Biologiya"].map(f=>`<button class="btn alt" onclick="alert(\'Tez orada qo\\\\\'shiladi\')">${f} · tez orada</button>`).join(\'\');\n}\nfunction mavzular(fan){\n  E.innerHTML=`<h2>${fan}</h2>`+KONTENT[fan].map((m,i)=>\n   `<button class="btn alt" onclick="mavzu(\'${fan}\',${i},\'qisqa\')">${i+1}. ${m.nom}</button>`).join(\'\');\n}\nfunction mavzu(fan,i,yorliq){\n  const m=KONTENT[fan][i];\n  let ich=\'\';\n  if(yorliq==\'qisqa\') ich=\'<ul>\'+m.qisqa.map(x=>`<li>${x}</li>`).join(\'\')+\'</ul>\';\n  if(yorliq==\'qadam\') ich=\'<ol>\'+m.qadamlar.map(x=>`<li>${x}</li>`).join(\'\')+\'</ol>\';\n  if(yorliq==\'fakt\') ich=\'<ul>\'+m.faktlar.map(x=>`<li><b>${x}</b></li>`).join(\'\')+\'</ul>\';\n  if(yorliq==\'test\') ich=m.test.map((t,ti)=>`<div class="card"><b>${ti+1}. ${t.savol}</b>`+\n    t.variantlar.map((v,vi)=>`<button class="btn alt opt" onclick="javob(this,${vi},${t.togri},\'${t.izoh.replace(/\'/g,"")}\')">${v}</button>`).join(\'\')+\n    `<p class="sub izoh"></p></div>`).join(\'\');\n  E.innerHTML=`<h2>${m.nom}</h2><div class="tabs">`+\n   [[\'qisqa\',\'Qisqa\'],[\'qadam\',\'Qadamlar\'],[\'fakt\',\'Faktlar\'],[\'test\',\'Test\']]\n   .map(([v,t])=>`<button class="${yorliq==v?\'on\':\'\'}" onclick="mavzu(\'${fan}\',${i},\'${v}\')">${t}</button>`).join(\'\')\n   +`</div><div class="card">${ich}</div>\n   <button class="btn alt" onclick="mavzular(\'${fan}\')">← Mavzularga qaytish</button>`;\n  window.scrollTo(0,0);\n}\nfunction javob(btn,tan,togri,izoh){\n  const karta=btn.parentElement;\n  karta.querySelectorAll(\'button\').forEach(b=>b.disabled=true);\n  btn.classList.add(tan==togri?\'ok\':\'bad\');\n  if(tan!=togri) karta.querySelectorAll(\'button\')[togri].classList.add(\'ok\');\n  karta.querySelector(\'.izoh\').textContent=(tan==togri?\'✅ To‘g‘ri! \':\'❌ Nega xato? \')+izoh;\n}\nfunction profil(){\n  E.innerHTML=`<h2>👤 Profilim</h2><div class="card">\n  <p><b>${ME.name}</b></p><p class="sub">${ME.role==\'oqituvchi\'?"O\'qituvchi":"O\'quvchi"} · ${ME.sinf}-sinf</p>\n  <p class="coin">🪙 ${ME.coins||0} koin</p></div>\n  <button class="btn alt" onclick="salom()">Rol va sinfni o\'zgartirish</button>`;\n}\nboshlanish();\n</script></body></html>'

async def miniapp_sahifa(request):
    return web.Response(text=MINIAPP_HTML, content_type="text/html")

async def api_me(request):
    data = await request.json()
    u = tg_user(data.get("initData", ""))
    if not u: return web.json_response({})
    qator = c.execute("SELECT name,sinf,coins,role FROM users WHERE id=%s", (u["id"],)).fetchone()
    return web.json_response(qator or {})

async def api_profile(request):
    data = await request.json()
    u = tg_user(data.get("initData", ""))
    if not u: return web.json_response({"ok": False})
    c.execute("INSERT INTO users(id,name,sinf,role) VALUES(%s,%s,%s,%s) "
              "ON CONFLICT (id) DO UPDATE SET name=EXCLUDED.name, sinf=EXCLUDED.sinf, role=EXCLUDED.role",
              (u["id"], u.get("first_name", ""), int(data["sinf"]), data["role"]))
    return web.json_response({"ok": True})

# --- Render uchun webhook rejimi ---
from aiohttp import web
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application

async def on_startup(app):
    base = os.getenv("RENDER_EXTERNAL_URL", "")
    if base:
        await bot.set_webhook(base + "/webhook")
        print("Webhook:", base + "/webhook")

async def health(request):
    return web.Response(text="Darsdosh bot ishlayapti")

def main():
    app = web.Application()
    app.router.add_get("/", health)
    app.router.add_get("/app", miniapp_sahifa)
    app.router.add_post("/api/me", api_me)
    app.router.add_post("/api/profile", api_profile)
    SimpleRequestHandler(dispatcher=dp, bot=bot).register(app, path="/webhook")
    setup_application(app, dp, bot=bot)
    app.on_startup.append(on_startup)
    web.run_app(app, host="0.0.0.0", port=int(os.getenv("PORT", "10000")))

if __name__ == "__main__":
    main()
