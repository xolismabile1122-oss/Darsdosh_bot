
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
    u = c.execute("SELECT * FROM users WHERE id=%s", (m.from_user.id,)).fetchone()
    if u:
        await m.answer(f"Qaytganingizdan xursandmiz, {u['name']}! 👋", reply_markup=menu()); return
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=f"{i}-sinf", callback_data=f"sinf:{i}") for i in range(5,12)]])
    await m.answer("Assalomu alaykum! DARSDOSH botiga xush kelibsiz 🎓\nNechanchi sinfda o'qiysiz?", reply_markup=kb)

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
    kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=f"{i}-sinf", callback_data=f"sinf:{i}") for i in range(5,12)]])
    await cb.message.answer("Nechanchi sinfdasiz?", reply_markup=kb); await cb.answer()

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
    SimpleRequestHandler(dispatcher=dp, bot=bot).register(app, path="/webhook")
    setup_application(app, dp, bot=bot)
    app.on_startup.append(on_startup)
    web.run_app(app, host="0.0.0.0", port=int(os.getenv("PORT", "10000")))

if __name__ == "__main__":
    main()
