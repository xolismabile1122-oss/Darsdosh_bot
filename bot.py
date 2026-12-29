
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

# ===== Majburiy obuna: @darsdosh_uzb =====
import time as _time
from aiogram import BaseMiddleware
KANAL = "@darsdosh_uzb"
_obuna_kesh = {}
async def obunachimi(uid):
    if _obuna_kesh.get(uid, 0) > _time.time():
        return True
    try:
        a = await bot.get_chat_member(KANAL, uid)
        ok = a.status in ("member", "administrator", "creator")
    except Exception:
        ok = False
    if ok:
        _obuna_kesh[uid] = _time.time() + 600
    return ok
def obuna_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📢 Kanalga obuna bo'lish", url="https://t.me/darsdosh_uzb")],
        [InlineKeyboardButton(text="✅ Obuna bo'ldim, tekshirish", callback_data="obuna_tekshir")]])
OBUNA_MATN = ("Botdan foydalanish uchun avval kanalimizga obuna bo'ling 👇\n\n"
              "Obuna bo'lgach «Tekshirish» tugmasini bosing.")
class ObunaMiddleware(BaseMiddleware):
    async def __call__(self, handler, event, data):
        user = getattr(event, "from_user", None)
        if user is None or adminmi(user.id):
            return await handler(event, data)
        if isinstance(event, CallbackQuery) and event.data == "obuna_tekshir":
            return await handler(event, data)
        if await obunachimi(user.id):
            return await handler(event, data)
        if isinstance(event, CallbackQuery):
            await event.answer("Avval kanalga obuna bo'ling", show_alert=True)
            await event.message.answer(OBUNA_MATN, reply_markup=obuna_kb())
        else:
            await event.answer(OBUNA_MATN, reply_markup=obuna_kb())
        return None
dp.message.outer_middleware(ObunaMiddleware())
dp.callback_query.outer_middleware(ObunaMiddleware())
@dp.callback_query(F.data == "obuna_tekshir")
async def obuna_tekshir(cb: CallbackQuery):
    _obuna_kesh.pop(cb.from_user.id, None)
    if await obunachimi(cb.from_user.id):
        await cb.answer("Rahmat! ✅")
        await cb.message.answer("Obuna tasdiqlandi ✅ Endi botdan foydalanishingiz mumkin.",
                                reply_markup=menu())
    else:
        await cb.answer("Hali obuna bo'lmabsiz, avval kanalga kiring", show_alert=True)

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
c.execute("CREATE TABLE IF NOT EXISTS ai_messages(id SERIAL PRIMARY KEY, user_id BIGINT, role TEXT, text TEXT, sana TIMESTAMP DEFAULT NOW())")
c.execute("CREATE TABLE IF NOT EXISTS ai_chats(id SERIAL PRIMARY KEY, user_id BIGINT, title TEXT, sana TIMESTAMP DEFAULT NOW())")
c.execute("ALTER TABLE ai_messages ADD COLUMN IF NOT EXISTS chat_id INTEGER")
c.execute("CREATE TABLE IF NOT EXISTS results(id SERIAL PRIMARY KEY, user_id BIGINT, fan TEXT, mavzu TEXT, togri INTEGER, jami INTEGER, sana TIMESTAMP DEFAULT NOW())")
c.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS role TEXT DEFAULT 'oquvchi'")
for _ustun in ["viloyat TEXT","tuman TEXT","maktab INTEGER","harf TEXT"]:
    c.execute(f"ALTER TABLE users ADD COLUMN IF NOT EXISTS {_ustun}")
c.execute("CREATE TABLE IF NOT EXISTS books(id SERIAL PRIMARY KEY, user_id BIGINT, title TEXT, author TEXT, status TEXT DEFAULT 'mavjud')")
c.execute("ALTER TABLE books ADD COLUMN IF NOT EXISTS requested_by BIGINT")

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
    # Ilovadagi pastki menyu bilan bir xil tartib: Bosh, Kitoblar, Sovg'a, Chat, AI, Profil
    return ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="🏠 Bosh sahifa"), KeyboardButton(text="📖 Kitoblar"), KeyboardButton(text="🎁 Sovg'a")],
        [KeyboardButton(text="💬 Chat"), KeyboardButton(text="🤖 AI yordamchi"), KeyboardButton(text="👤 Profilim")],
        [KeyboardButton(text="🪙 Reyting"), KeyboardButton(text="❌ Amalni bekor qilish")]], resize_keyboard=True)

def ilova_tugma(matn="🚀 Ilovani ochish"):
    from aiogram.types import WebAppInfo
    base = os.getenv("RENDER_EXTERNAL_URL", "")
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=matn, web_app=WebAppInfo(url=base + "/app"))]])

def fanlar_kb(prefix):
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=f, callback_data=f"{prefix}:{f}")] for f in FANLAR])

def profil_qator(uid):
    return c.execute("SELECT * FROM users WHERE id=%s",(uid,)).fetchone()
def maktab_toliqmi(u):
    return bool(u and u.get("viloyat") and u.get("tuman") and u.get("maktab"))
def _tuman_norm(col):
    return f"trim(regexp_replace(lower({col}),'(shahri|shahar|tumani|tuman)','','g'))"
MAKTAB_SHART=f"us.viloyat=me.viloyat AND {_tuman_norm('us.tuman')}={_tuman_norm('me.tuman')} AND us.maktab=me.maktab"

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
@dp.message(F.text.in_({"📚 Tayanch mavzular","📚 Fanlar"}))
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
@dp.message(F.text.in_({"🤝 Darsdosh (savol-javob)","🤝 Savol-javob"}))
async def darsdosh(m: Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="❓ Savol berish", callback_data="savol_ber")],
        [InlineKeyboardButton(text="💬 Savollarga javob berish", callback_data="savollar")]])
    await m.answer("Tengdoshlar yordami: savol bering yoki boshqalarga yordam bering.", reply_markup=kb)

@dp.callback_query(F.data == "savol_ber")
async def savol_fan(cb: CallbackQuery, state: FSMContext):
    await state.set_state(Holat.savol_fan)
    await cb.message.answer("Savol qaysi fandan?", reply_markup=fanlar_kb("savolfan")); await cb.answer()

@dp.callback_query(F.data.startswith("savolfan:"))
async def savol_yoz(cb: CallbackQuery, state: FSMContext):
    await state.update_data(fan=cb.data.split(":",1)[1]); await state.set_state(Holat.savol)
    await cb.message.answer("Savolingizni yozib yuboring:"); await cb.answer()

@dp.message(Holat.savol, F.text, ~F.text.startswith("/"), F.text != "❌ Amalni bekor qilish")
async def savol_saqlash(m: Message, state: FSMContext):
    fan = (await state.get_data())["fan"]; await state.clear()
    c.execute("INSERT INTO questions(user_id,fan,text) VALUES(%s,%s,%s)", (m.from_user.id, fan, m.text))
    await m.answer("Savolingiz joylandi ✅ Tengdoshlaringiz javob beradi.", reply_markup=menu())

@dp.callback_query(F.data == "savollar")
async def savollar(cb: CallbackQuery):
    rows = c.execute(f"SELECT q.* FROM questions q JOIN users us ON us.id=q.user_id JOIN users me ON me.id=%s WHERE {MAKTAB_SHART} AND q.status='ochiq' AND q.user_id!=%s ORDER BY q.id DESC LIMIT 10", (cb.from_user.id,cb.from_user.id)).fetchall()
    if not rows:
        await cb.message.answer("Hozircha ochiq savollar yo'q. Keyinroq qarang 🙂"); await cb.answer(); return
    for q in rows:
        kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="✍️ Javob berish", callback_data=f"javob:{q['id']}"),
            InlineKeyboardButton(text="⚠️ Shikoyat", callback_data=f"shikoyat:{q['id']}")]])
        await cb.message.answer(f"❓ [{q['fan']}] {q['text']}", reply_markup=kb)
    await cb.answer()

@dp.callback_query(F.data.startswith("javob:"))
async def javob_yoz(cb: CallbackQuery, state: FSMContext):
    await state.update_data(qid=int(cb.data.split(":")[1])); await state.set_state(Holat.javob)
    await cb.message.answer("Javobingizni yozing:"); await cb.answer()

@dp.message(Holat.javob, F.text, ~F.text.startswith("/"), F.text != "❌ Amalni bekor qilish")
async def javob_saqlash(m: Message, state: FSMContext):
    qid = (await state.get_data())["qid"]; await state.clear()
    q = c.execute("SELECT * FROM questions WHERE id=%s", (qid,)).fetchone()
    if not q or q["user_id"]==m.from_user.id:
        await m.answer("Bu savolga javob yozib bo'lmaydi."); return
    xato=javob_tekshir(m.from_user.id,qid,m.text)
    if xato:
        await m.answer("⚠️ "+xato); return
    aid=c.execute("INSERT INTO answers(qid,user_id,text) VALUES(%s,%s,%s) RETURNING id",
                  (qid,m.from_user.id,m.text)).fetchone()["id"]
    kb=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="✅ Foydali deb belgilash",callback_data=f"foydali:{aid}")]])
    try: await bot.send_message(q["user_id"], f"💬 Savolingizga javob keldi:\nSavol: {q['text']}\nJavob: {m.text}", reply_markup=kb)
    except: pass
    await m.answer("Rahmat! Savol egasi foydali deb belgilasa, rahmat olasiz", reply_markup=menu())

# --- Kitoblar katalogi ---
@dp.message(F.text.in_({"📖 Kitoblar katalogi","📖 Kitoblar"}))
async def kitoblar(m: Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📚 Kitoblarni ko'rish", callback_data="kitob_royxat")],
        [InlineKeyboardButton(text="➕ Kitob qo'shish", callback_data="kitob_qosh")]])
    await m.answer("Badiiy va qo'shimcha kitoblar almashinuvi maktab kutubxonasi orqali o'tadi.", reply_markup=kb)

@dp.callback_query(F.data == "kitob_royxat")
async def kitob_royxat(cb: CallbackQuery):
    rows = c.execute(f"SELECT b.* FROM books b JOIN users us ON us.id=b.user_id JOIN users me ON me.id=%s WHERE {MAKTAB_SHART} AND b.status='mavjud' ORDER BY b.id DESC LIMIT 20",(cb.from_user.id,)).fetchall()
    if not rows:
        await cb.message.answer("Katalog hozircha bo'sh. Birinchi bo'lib kitob qo'shing!"); await cb.answer(); return
    for b in rows:
        kb = InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="🙋 Menga kerak", callback_data=f"kitob_ol:{b['id']}")]])
        await cb.message.answer(f"📖 {b['title']} — {b['author']}", reply_markup=kb)
    await cb.answer()

@dp.callback_query(F.data.startswith("kitob_ol:"))
async def kitob_ol(cb: CallbackQuery):
    bid=int(cb.data.split(":")[1])
    javob = await kitob_band_qil(cb.from_user.id, bid)
    await cb.message.answer(javob)
    await cb.answer()

@dp.callback_query(F.data.startswith("kitob_ha:"))
async def kitob_ha(cb: CallbackQuery):
    bid=int(cb.data.split(":")[1])
    b=c.execute("SELECT * FROM books WHERE id=%s",(bid,)).fetchone()
    if b:
        c.execute("UPDATE books SET status='yolda',holat_sana=NOW() WHERE id=%s",(bid,))
        try: await bot.send_message(b["requested_by"], f"✅ '{b['title']}' kitobi egasi rozi, kutubxonaga yo'lda! Kelganda xabar beramiz.")
        except: pass
    await cb.message.answer("Rahmat! 3 kun ichida kutubxonaga olib boring, bo'lmasa so'rov bekor bo'ladi.")
    await cb.answer()

@dp.callback_query(F.data.startswith("kitob_yoq:"))
async def kitob_yoq(cb: CallbackQuery):
    bid=int(cb.data.split(":")[1])
    b=c.execute("SELECT * FROM books WHERE id=%s",(bid,)).fetchone()
    if b and b["requested_by"]:
        try: await bot.send_message(b["requested_by"], f"😔 '{b['title']}' kitobini egasi hozir bera olmas ekan. Boshqa kitob tanlab ko'ring.")
        except: pass
        c.execute("UPDATE books SET requested_by=NULL WHERE id=%s",(bid,))
    await cb.message.answer("Tushunarli, so'ragan odamga xabar ketdi.")
    await cb.answer()

@dp.callback_query(F.data == "kitob_qosh")
async def kitob_qosh(cb: CallbackQuery, state: FSMContext):
    await state.set_state(Holat.kitob_nomi); await cb.message.answer("Kitob nomini yozing:"); await cb.answer()

@dp.message(Holat.kitob_nomi, F.text, ~F.text.startswith("/"), F.text != "❌ Amalni bekor qilish")
async def kitob_muallif(m: Message, state: FSMContext):
    await state.update_data(title=m.text); await state.set_state(Holat.kitob_muallif)
    await m.answer("Muallifini yozing:")

@dp.message(Holat.kitob_muallif, F.text, ~F.text.startswith("/"), F.text != "❌ Amalni bekor qilish")
async def kitob_saqlash(m: Message, state: FSMContext):
    title = (await state.get_data())["title"]; await state.clear()
    bor=c.execute("SELECT id FROM books WHERE user_id=%s AND lower(title)=lower(%s)",(m.from_user.id,title)).fetchone()
    if bor:
        await m.answer("Bu kitobni allaqachon qo'shgansiz.", reply_markup=menu()); return
    c.execute("INSERT INTO books(user_id,title,author,status) VALUES(%s,%s,%s,'tekshiruvda')", (m.from_user.id, title, m.text))
    await m.answer("Kitob yuborildi 📚 Kutubxonachi tasdiqlagach katalogda chiqadi. Kimdir olib o\'qisa, 10 coin olasiz.", reply_markup=menu())

# --- Koin va reyting ---
@dp.message(F.text.in_({"🪙 Mening koinlarim va reyting","🪙 Reyting"}))
async def koinlar(m: Message):
    u = c.execute("SELECT * FROM users WHERE id=%s", (m.from_user.id,)).fetchone()
    top = c.execute(f"""SELECT us.name,us.sinf,us.harf,us.coins FROM users us JOIN users me ON me.id=%s
        WHERE {MAKTAB_SHART} AND us.role='oquvchi' ORDER BY us.coins DESC LIMIT 10""",(m.from_user.id,)).fetchall() if maktab_toliqmi(u) else []
    txt = f"🪙 Sizning koinlaringiz: {u['coins'] if u else 0}\n\n🏆 Maktabingiz reytingi:\n" if maktab_toliqmi(u) else "🪙 Koinlaringiz: "+str(u['coins'] if u else 0)+"\n\nReyting uchun ilovada maktabingizni kiriting: /start"
    txt += "\n".join(f"{i+1}. {t['name']} ({t['sinf']}-sinf) — {t['coins']} koin" for i,t in enumerate(top)) or "Hali hech kim yo'q"
    umumiy = c.execute("SELECT name,sinf,harf,maktab,coins FROM users WHERE role='oquvchi' ORDER BY coins DESC, name LIMIT 20").fetchall()
    txt += "\n\n🌍 Umumiy reyting (barcha o'quvchilar):\n" + "\n".join(
        f"{i+1}. {t['name']} ({t['maktab'] or '?'}-maktab, {t['sinf'] or '?'}-{t['harf'] or ''}) — {t['coins']} koin" for i,t in enumerate(umumiy))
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

MINIAPP_HTML = '<!DOCTYPE html><html lang="uz"><head><meta charset="UTF-8">\n<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1">\n<title>Darsdosh</title><script src="https://telegram.org/js/telegram-web-app.js"></script>\n<style>\n*{box-sizing:border-box;font-family:-apple-system,system-ui,sans-serif;-webkit-tap-highlight-color:transparent}\nbody{margin:0;background:linear-gradient(180deg,#EEF0FF 0,#FAF7F0 260px);color:#1c1c28;padding:16px 16px 110px;min-height:100vh}\nh1{font-size:40px;margin:14px 0;color:#24307A;letter-spacing:2px}\nh2{font-size:24px;color:#1E2761;margin:14px 0 8px}\n.sub{color:#7a7a8c;line-height:1.55;font-size:14px}\n.card{background:#fff;border-radius:22px;padding:18px;margin:12px 0;box-shadow:0 6px 20px rgba(36,48,122,.09)}\n.btn{display:block;width:100%;padding:16px;border:0;border-radius:16px;background:linear-gradient(135deg,#2B3A9E,#24307A);color:#fff;font-size:16px;font-weight:700;margin:8px 0;cursor:pointer;box-shadow:0 6px 16px rgba(36,48,122,.25)}\n.btn:active{transform:scale(.98)}\n.btn.alt{background:#EEF0FA;color:#24307A;box-shadow:none}\n.btn.sel{background:linear-gradient(135deg,#F2C94C,#E8B93E);color:#111}\n.grid{display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:14px 0}\n.tile{border:0;border-radius:24px;padding:22px 12px;cursor:pointer;text-align:left;color:#fff;box-shadow:0 8px 20px rgba(0,0,0,.14)}\n.tile:active{transform:scale(.97)}\n.tile .ic{font-size:36px;display:block;margin-bottom:10px}\n.tile b{font-size:16px;line-height:1.3}\n.tile:nth-child(4n+1){background:linear-gradient(135deg,#5B6CFF,#24307A)}\n.tile:nth-child(4n+2){background:linear-gradient(135deg,#FF9A5A,#F26D3D)}\n.tile:nth-child(4n+3){background:linear-gradient(135deg,#2EC4A6,#14957B)}\n.tile:nth-child(4n+4){background:linear-gradient(135deg,#B45CFF,#7B2CBF)}\n.hero{background:linear-gradient(135deg,#24307A,#4A5BD8);border-radius:26px;padding:22px;color:#fff;box-shadow:0 12px 28px rgba(36,48,122,.35);margin:6px 0 4px}\n.hero h2{color:#fff;margin:0 0 6px;font-size:27px}\n.hero .sub{color:#C9D1FF}\n.hero .coinbig{font-size:34px;font-weight:800;color:#FFD94D;margin-top:10px}\n.row{display:flex;gap:8px;flex-wrap:wrap}.row .btn{flex:1;min-width:64px}\n.tabs{display:flex;gap:6px;margin:12px 0;background:#fff;padding:5px;border-radius:16px;box-shadow:0 4px 14px rgba(36,48,122,.08)}\n.tabs button{flex:1;padding:11px 2px;border-radius:12px;border:0;background:transparent;color:#24307A;font-weight:700;font-size:14px}\n.tabs button.on{background:#24307A;color:#fff}\nli{margin:9px 0;line-height:1.55}\n.coin{color:#B8860B;font-weight:800}\n.opt{text-align:left}.ok{background:#2E9E5B!important;color:#fff!important}.bad{background:#D64545!important;color:#fff!important}\n.nav{position:fixed;left:12px;right:12px;bottom:14px;background:rgba(255,255,255,.96);display:flex;padding:8px;gap:4px;border-radius:24px;box-shadow:0 10px 30px rgba(20,25,70,.22);z-index:15}\n.nav button{flex:1;padding:10px 1px;border:0;border-radius:16px;background:transparent;color:#24307A;font-weight:700;font-size:11px;line-height:1.5}\n.nav button:active{background:#EEF0FA}\n.hide{display:none}\ninput{width:100%;padding:15px;border:2px solid #E3E6F5;border-radius:16px;font-size:16px;margin:6px 0;background:#fff;outline:none}\ninput:focus{border-color:#5B6CFF}\n.badge{background:#E8B93E;color:#111;border-radius:20px;padding:3px 10px;font-size:13px;font-weight:800}\n.band{background:#eee;color:#888}\n.chat{display:flex;flex-direction:column;gap:8px;margin:12px 0}\n.msg{max-width:85%;padding:13px 16px;border-radius:20px;line-height:1.5;white-space:pre-wrap;word-break:break-word}\n.msg.men{align-self:flex-end;background:linear-gradient(135deg,#2B3A9E,#24307A);color:#fff;border-bottom-right-radius:6px}\n.msg.ai{align-self:flex-start;background:#fff;box-shadow:0 4px 14px rgba(36,48,122,.1);border-bottom-left-radius:6px}\n.sendrow{position:fixed;left:0;right:0;bottom:86px;background:#FAF7F0;display:flex;gap:8px;padding:10px 16px 22px;z-index:20}\n.sendrow input{flex:1;margin:0}.sendrow button{width:64px;margin:0}\n.chathead{display:flex;align-items:center;gap:8px}\n.chathead h2{flex:1;margin:0}\n.iconbtn{border:0;background:#fff;color:#24307A;border-radius:14px;padding:11px 15px;font-size:17px;font-weight:700;box-shadow:0 4px 14px rgba(36,48,122,.1)}\n.dots span{display:inline-block;width:8px;height:8px;border-radius:50%;background:#24307A;margin:0 2px;animation:sakrash 1.2s infinite}\n.dots span:nth-child(2){animation-delay:.15s}.dots span:nth-child(3){animation-delay:.3s}\n@keyframes sakrash{0%,60%,100%{transform:translateY(0);opacity:.4}30%{transform:translateY(-6px);opacity:1}}\n.chatrow{display:block;width:100%;text-align:left;background:#fff;border:0;border-radius:18px;padding:16px;margin:8px 0;box-shadow:0 4px 14px rgba(36,48,122,.08);font-size:15px}\nbody{overflow-x:hidden}svg{fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round;max-width:100%}.tile .ic{display:flex;margin-bottom:12px}.tile .ic svg{width:36px;height:36px}.nav svg{width:23px;height:23px;display:block;margin:0 auto 3px}.coinbig svg{width:30px;height:30px;vertical-align:-4px}.card,.tile,.btn,.chatrow,h1,h2,p,li,b{overflow-wrap:break-word}.btn{white-space:normal;line-height:1.35;min-width:0}.row .btn{min-width:0;padding:13px 6px;font-size:14.5px}.grid{grid-template-columns:repeat(2,minmax(0,1fr))}.tile{min-width:0;padding:20px 14px}.tile b{display:block;font-size:15.5px}.nav button{min-width:0;font-size:10.5px;padding:9px 0}.tabs button{min-width:0;overflow-wrap:break-word;padding:11px 1px}input{min-width:0}</style></head><body>\n<div id="ekran"></div>\n<div class="nav hide" id="nav">\n<button onclick="bosh()"><svg viewBox="0 0 24 24"><path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/><path d="M9.5 21v-6h5v6"/></svg>Bosh</button><button onclick="fanlar()"><svg viewBox="0 0 24 24"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V2H6.5A2.5 2.5 0 0 0 4 4.5z"/><path d="M4 19.5A2.5 2.5 0 0 0 6.5 22H20v-5"/></svg>Fanlar</button>\n<button onclick="savollar()"><svg viewBox="0 0 24 24"><circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.8-3.4 3.4-5 6.5-5s5.7 1.6 6.5 5"/><path d="M16 5.2a3.5 3.5 0 0 1 0 5.9M17.8 15.3c2 .6 3.3 2.1 3.8 4.7"/></svg>Savollar</button><button onclick="kitoblar()"><svg viewBox="0 0 24 24"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V2H6.5A2.5 2.5 0 0 0 4 4.5z"/><path d="M4 19.5A2.5 2.5 0 0 0 6.5 22H20v-5"/></svg>Kitoblar</button><button onclick="aiMenyu()"><svg viewBox="0 0 24 24"><path d="M12 3l1.9 5.6 5.6 1.9-5.6 1.9L12 17.5l-1.9-5.6L4.5 10l5.6-1.9z"/><path d="M18.5 15.5l.7 2 2 .7-2 .7-.7 2-.7-2-2-.7 2-.7z"/></svg>AI</button><button onclick="profil()"><svg viewBox="0 0 24 24"><circle cx="12" cy="8" r="4"/><path d="M4.5 21c.9-4 3.9-6 7.5-6s6.6 2 7.5 6"/></svg>Profil</button>\n</div>\n<script>\nconst tg=window.Telegram?.WebApp; tg?.ready(); tg?.expand();\nconst IC={bosh:`<svg viewBox="0 0 24 24"><path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/><path d="M9.5 21v-6h5v6"/></svg>`,kitob:`<svg viewBox="0 0 24 24"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V2H6.5A2.5 2.5 0 0 0 4 4.5z"/><path d="M4 19.5A2.5 2.5 0 0 0 6.5 22H20v-5"/></svg>`,savol:`<svg viewBox="0 0 24 24"><circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.8-3.4 3.4-5 6.5-5s5.7 1.6 6.5 5"/><path d="M16 5.2a3.5 3.5 0 0 1 0 5.9M17.8 15.3c2 .6 3.3 2.1 3.8 4.7"/></svg>`,ai:`<svg viewBox="0 0 24 24"><path d="M12 3l1.9 5.6 5.6 1.9-5.6 1.9L12 17.5l-1.9-5.6L4.5 10l5.6-1.9z"/><path d="M18.5 15.5l.7 2 2 .7-2 .7-.7 2-.7-2-2-.7 2-.7z"/></svg>`,profil:`<svg viewBox="0 0 24 24"><circle cx="12" cy="8" r="4"/><path d="M4.5 21c.9-4 3.9-6 7.5-6s6.6 2 7.5 6"/></svg>`,tiklash:`<svg viewBox="0 0 24 24"><path d="M3 12a9 9 0 1 0 2.6-6.3L3 8"/><path d="M3 3v5h5"/></svg>`,qadam:`<svg viewBox="0 0 24 24"><path d="M10 6h11M10 12h11M10 18h11"/><circle cx="4.5" cy="6" r="1.3"/><circle cx="4.5" cy="12" r="1.3"/><circle cx="4.5" cy="18" r="1.3"/></svg>`,fakt:`<svg viewBox="0 0 24 24"><path d="M13 2 4.5 13.5H11L10 22l8.5-11.5H12z"/></svg>`,test:`<svg viewBox="0 0 24 24"><rect x="4" y="4" width="16" height="16" rx="3.5"/><path d="m8.5 12.5 2.5 2.5 4.5-5"/></svg>`,matem:`<svg viewBox="0 0 24 24"><path d="M18.5 5H7l6.5 7L7 19h11.5"/></svg>`,til:`<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3c2.5 2.6 3.8 5.7 3.8 9s-1.3 6.4-3.8 9c-2.5-2.6-3.8-5.7-3.8-9S9.5 5.6 12 3z"/></svg>`,fizika:`<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="1.6"/><ellipse cx="12" cy="12" rx="9.5" ry="4"/><ellipse cx="12" cy="12" rx="9.5" ry="4" transform="rotate(60 12 12)"/><ellipse cx="12" cy="12" rx="9.5" ry="4" transform="rotate(120 12 12)"/></svg>`,kimyo:`<svg viewBox="0 0 24 24"><path d="M10 3h4M10 3v6l-5.4 9A2 2 0 0 0 6.3 21h11.4a2 2 0 0 0 1.7-3L14 9V3"/><path d="M7.6 15h8.8"/></svg>`,tarix:`<svg viewBox="0 0 24 24"><path d="M3 21h18M5 21v-7M9.7 21v-7M14.3 21v-7M19 21v-7"/><path d="M2.5 14 12 5l9.5 9z"/></svg>`,bio:`<svg viewBox="0 0 24 24"><path d="M5 19C5 10.5 11.5 4.5 20 4c-.5 8.5-6.5 15-15 15z"/><path d="M5 19c2.8-5.8 6.8-9.3 11-11"/></svg>`,koin:`<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="4.5"/></svg>`};const FANIC={Matematika:IC.matem,"Ingliz tili":IC.til,Fizika:IC.fizika,Kimyo:IC.kimyo,Tarix:IC.tarix,Biologiya:IC.bio};\nconst KONTENT={"Matematika": [{"nom": "Hosila", "qisqa": ["Hosila funksiyaning o\'zgarish tezligini bildiradi.", "(x^n)\' = n·x^(n-1)", "O\'zgarmas sonning hosilasi 0 ga teng."], "qadamlar": ["Darajani oldinga ko\'paytuvchi qilib tushiring.", "Darajani 1 ga kamaytiring.", "O\'zgarmas had yo\'qoladi."], "faktlar": ["(x^3)\' = 3x^2", "(5x)\' = 5", "(7)\' = 0"], "test": [{"savol": "(x^4)\' nechaga teng?", "variantlar": ["4x^3", "x^3", "4x", "x^5"], "togri": 0, "izoh": "Daraja 4 oldinga tushadi, daraja 3 bo\'ladi."}, {"savol": "(3x^2)\' nechaga teng?", "variantlar": ["3x", "6x", "6x^2", "x"], "togri": 1, "izoh": "3·2=6, daraja 1 ga kamayadi: 6x."}, {"savol": "(10)\' nechaga teng?", "variantlar": ["10", "1", "0", "x"], "togri": 2, "izoh": "O\'zgarmas son o\'zgarmaydi, tezligi 0."}]}, {"nom": "Integral", "qisqa": ["Integral hosilaning teskarisi: yuzani topadi.", "∫x^n dx = x^(n+1)/(n+1) + C", "Oxiriga +C qo\'shish shart."], "qadamlar": ["Darajani 1 ga oshiring.", "Yangi darajaga bo\'ling.", "+C yozishni unutmang."], "faktlar": ["∫x dx = x^2/2 + C", "∫5 dx = 5x + C"], "test": [{"savol": "∫x^2 dx = ?", "variantlar": ["2x + C", "x^3/3 + C", "x^3 + C", "x/3 + C"], "togri": 1, "izoh": "Daraja 3 bo\'ladi va 3 ga bo\'linadi."}, {"savol": "∫7 dx = ?", "variantlar": ["7x + C", "7 + C", "x + C", "0"], "togri": 0, "izoh": "O\'zgarmas son x ga ko\'payadi."}, {"savol": "Nega +C yoziladi?", "variantlar": ["Bezash uchun", "Hosilada o\'zgarmas yo\'qolgani uchun", "Majburiy emas", "Xato"], "togri": 1, "izoh": "Har xil o\'zgarmaslar bir xil hosila beradi."}]}, {"nom": "Logarifm", "qisqa": ["log_a(b) — a ni nechanchi darajaga ko\'tarsak b chiqadi, shuni bildiradi.", "log_2(8) = 3, chunki 2^3 = 8.", "Ko\'paytma logarifmi yig\'indiga aylanadi."], "qadamlar": ["Asosni yozing.", "Natija qaysi daraja ekanini toping.", "Tekshiring: asos^javob = son bo‘lishi kerak."], "faktlar": ["log_3(9)=2", "log_10(1000)=3", "ln e = 1"], "test": [{"savol": "log_2(16) = ?", "variantlar": ["4", "8", "2", "16"], "togri": 0, "izoh": "2^4=16."}, {"savol": "log_5(25) = ?", "variantlar": ["5", "2", "25", "1"], "togri": 1, "izoh": "5^2=25."}, {"savol": "log_10(100) = ?", "variantlar": ["10", "100", "2", "1"], "togri": 2, "izoh": "10^2=100."}]}, {"nom": "Trigonometriya", "qisqa": ["sin^2x + cos^2x = 1 — asosiy ayniyat.", "sin 30° = 1/2, cos 60° = 1/2.", "tg x = sin x / cos x."], "qadamlar": ["Burchakni aniqlang.", "Jadval qiymatini eslang.", "Ayniyat bilan tekshiring."], "faktlar": ["sin 90° = 1", "cos 0° = 1", "tg 45° = 1"], "test": [{"savol": "sin 30° = ?", "variantlar": ["1/2", "1", "0", "√3/2"], "togri": 0, "izoh": "30 gradusda sinus yarmiga teng."}, {"savol": "sin^2x+cos^2x = ?", "variantlar": ["0", "2", "1", "x"], "togri": 2, "izoh": "Asosiy trigonometrik ayniyat."}, {"savol": "tg 45° = ?", "variantlar": ["0", "1", "1/2", "2"], "togri": 1, "izoh": "sin va cos teng bo\'lgani uchun nisbat 1."}]}, {"nom": "Ehtimollik", "qisqa": ["Ehtimollik = qulay holatlar / barcha holatlar.", "Qiymati 0 bilan 1 orasida bo\'ladi.", "Tanga tashlashda gerb ehtimoli 1/2."], "qadamlar": ["Barcha holatlarni sanang.", "Qulay holatlarni sanang.", "Bo\'ling."], "faktlar": ["P = m/n", "0 ≤ P ≤ 1"], "test": [{"savol": "Tanga tashlansa gerb ehtimoli?", "variantlar": ["1", "1/2", "1/4", "0"], "togri": 1, "izoh": "2 holatdan 1 tasi qulay."}, {"savol": "Kubikda 6 chiqish ehtimoli?", "variantlar": ["1/6", "1/2", "6", "1"], "togri": 0, "izoh": "6 holatdan 1 tasi."}, {"savol": "Ehtimollik 1,5 bo‘lishi mumkinmi?", "variantlar": ["Ha", "Yo\'q"], "togri": 1, "izoh": "Ehtimollik 1 dan oshmaydi."}]}], "Ingliz tili": [{"nom": "Present Perfect", "qisqa": ["O\'tgan ish, natijasi hozir muhim bo\'lsa ishlatiladi.", "have/has + V3 (uchinchi shakl).", "already, just, ever, never bilan ko\'p keladi."], "qadamlar": ["Ega I/you/we/they bo\'lsa have, he/she/it bo\'lsa has.", "Fe\'lning 3-shaklini qo\'ying.", "Vaqt aniq aytilmasligi kerak."], "faktlar": ["I have finished.", "She has just come.", "Have you ever been to London?"], "test": [{"savol": "She ___ her homework already.", "variantlar": ["have done", "has done", "did do", "does"], "togri": 1, "izoh": "She bilan has ishlatiladi."}, {"savol": "I have ___ seen this film.", "variantlar": ["ever", "never", "yesterday", "ago"], "togri": 1, "izoh": "Inkor ma\'noda never keladi."}, {"savol": "Present Perfect formulasi?", "variantlar": ["have/has + V3", "will + V1", "am + V-ing", "did + V1"], "togri": 0, "izoh": "have/has va fe\'lning 3-shakli."}]}, {"nom": "Conditionals", "qisqa": ["Shart gaplar: If + shart, natija.", "1-tur: If + Present Simple, will + V1.", "2-tur: If + Past Simple, would + V1."], "qadamlar": ["Shart realmi yoki xayoliymi, aniqlang.", "Real bo\'lsa 1-tur, xayoliy bo\'lsa 2-tur.", "If qismida will ishlatilmaydi."], "faktlar": ["If it rains, I will stay home.", "If I were rich, I would travel."], "test": [{"savol": "If it rains tomorrow, we ___ at home.", "variantlar": ["will stay", "would stay", "stay yesterday", "stayed"], "togri": 0, "izoh": "Real shart: will ishlatiladi."}, {"savol": "If I ___ you, I would study more.", "variantlar": ["am", "were", "will be", "be"], "togri": 1, "izoh": "2-turda were ishlatiladi."}, {"savol": "If qismida qaysi ishlatilmaydi?", "variantlar": ["Present Simple", "Past Simple", "will"], "togri": 2, "izoh": "If dan keyin will qo\'yilmaydi."}]}, {"nom": "Passive Voice", "qisqa": ["Ish kim tomonidan qilingani emas, o\'zi muhim bo\'lsa ishlatiladi.", "be + V3 formulasi.", "Zamon be fe\'lida ko\'rinadi."], "qadamlar": ["Obyektni gap boshiga oling.", "Zamonga mos be qo\'ying.", "Fe\'lning 3-shaklini yozing."], "faktlar": ["The house was built in 2020.", "English is spoken here."], "test": [{"savol": "The letter ___ yesterday.", "variantlar": ["sent", "was sent", "sends", "send"], "togri": 1, "izoh": "O\'tgan zamon passivi: was + V3."}, {"savol": "Passive formulasi?", "variantlar": ["be + V3", "have + V1", "will + be", "do + V3"], "togri": 0, "izoh": "be fe\'li va 3-shakl."}, {"savol": "This book ___ by many students.", "variantlar": ["read", "is read", "reads", "reading"], "togri": 1, "izoh": "Hozirgi zamon passivi: is + V3."}]}, {"nom": "Reported Speech", "qisqa": ["Birovning gapini yetkazishda zamon bir qadam orqaga suriladi.", "Present Simple → Past Simple.", "today → that day, tomorrow → the next day."], "qadamlar": ["Aytgan odamning gapini oling.", "Zamonni orqaga suring.", "Olmosh va vaqt so\'zlarini o\'zgartiring."], "faktlar": ["He said he was busy.", "She said she would come."], "test": [{"savol": "He said: \'I am tired\' → He said he ___ tired.", "variantlar": ["is", "was", "am", "be"], "togri": 1, "izoh": "Present Past ga aylanadi."}, {"savol": "\'I will help\' → He said he ___ help.", "variantlar": ["will", "would", "can", "shall"], "togri": 1, "izoh": "will would ga aylanadi."}, {"savol": "tomorrow reported speechda?", "variantlar": ["that day", "the next day", "yesterday", "today"], "togri": 1, "izoh": "Ertaga keyingi kunga aylanadi."}]}, {"nom": "Modal fe\'llar", "qisqa": ["can — qila olish, must — shart, should — maslahat.", "Modal dan keyin fe\'l to siz keladi.", "Uchinchi shaxsda s qo\'shilmaydi."], "qadamlar": ["Ma\'noni aniqlang: imkoniyat, majburiyat yoki maslahat.", "Modal ni tanlang.", "Fe\'lni asosiy shaklda qo\'ying."], "faktlar": ["You should rest.", "He can swim.", "We must go."], "test": [{"savol": "You look tired. You ___ rest.", "variantlar": ["should", "must to", "cans", "should to"], "togri": 0, "izoh": "Maslahat uchun should."}, {"savol": "He ___ speak English well.", "variantlar": ["cans", "can", "can to", "is can"], "togri": 1, "izoh": "can dan keyin s ham, to ham yo\'q."}, {"savol": "Students ___ wear uniform. (qoida)", "variantlar": ["should to", "must", "can to", "mights"], "togri": 1, "izoh": "Majburiyat: must."}]}]};\nlet ME={name:tg?.initDataUnsafe?.user?.first_name||"Mehmon",coins:0,sinf:null,role:null};\nlet tanlov={role:"oquvchi",sinf:11};\nlet testHolat={javob:0,togri:0,fan:"",mavzu:"",jami:0};\nconst E=document.getElementById(\'ekran\');\nasync function api(yol,body){\n  try{const r=await fetch(yol,{method:\'POST\',headers:{\'Content-Type\':\'application/json\'},\n    body:JSON.stringify({initData:tg?.initData||"",...body})});return await r.json();}catch(e){return {};}\n}\nasync function boshlanish(){\n  const m=await api(\'/api/me\',{});\n  if(m&&m.sinf){ME={...ME,...m};bosh();}else salom();\n}\nfunction salom(){\n  document.getElementById(\'nav\').classList.add(\'hide\');\n  E.innerHTML=`<h1>DARSDOSH</h1><p class="sub">Assalomu alaykum, ${ME.name}! 👋<br>\n  Qolib ketgan mavzuni tez tiklang, qiyinini qadam-baqadam tushuning, test bilan sinang va koin yig\'ing.</p>\n  <div class="card"><b>Siz kimsiz?</b><div class="row" id="rol"></div></div>\n  <div class="card"><b>Nechanchi sinf?</b><div class="row" id="sinf"></div></div>\n  <button class="btn" onclick="boshlash()">Boshlash 🚀</button>`;\n  chiz();\n}\nfunction chiz(){\n  document.getElementById(\'rol\').innerHTML=[["oquvchi","🎓 O\'quvchi"],["oqituvchi","👩\u200d🏫 O\'qituvchi"],["kutubxonachi","📚 Kutubxonachi"]]\n    .map(([v,t])=>`<button class="btn alt ${tanlov.role==v?\'sel\':\'\'}" onclick="tanlov.role=\'${v}\';chiz()">${t}</button>`).join(\'\');\n  document.getElementById(\'sinf\').innerHTML=[6,7,8,9,10,11]\n    .map(s=>`<button class="btn alt ${tanlov.sinf==s?\'sel\':\'\'}" onclick="tanlov.sinf=${s};chiz()">${s}</button>`).join(\'\');\n}\nasync function boshlash(){ME={...ME,...tanlov};await api(\'/api/profile\',{role:tanlov.role,sinf:tanlov.sinf});bosh();}\nasync function bosh(){\n  document.getElementById(\'nav\').classList.remove(\'hide\');\n  const m=await api(\'/api/me\',{}); if(m&&m.coins!==undefined)ME={...ME,...m};\n  if(ME.role==\'oqituvchi\'){oqituvchi();return;}\n  if(ME.role==\'kutubxonachi\'){kutubxonachi();return;}\n  E.innerHTML=`<div class="hero"><h2>Salom, ${ME.name}! 👋</h2>\n  <p class="sub">${ME.sinf}-sinf · Bugun qaysi mavzuni yengamiz?</p>\n  <div class="coinbig">${IC.koin} ${ME.coins||0}</div></div>\n  <div class="grid">\n   <button class="tile" onclick="rejimBoshla(\'tiklash\')"><span class="ic">${IC.tiklash}</span><b>Mavzuni tiklash</b></button>\n   <button class="tile" onclick="rejimBoshla(\'qadam\')"><span class="ic">${IC.qadam}</span><b>Qadam-baqadam</b></button>\n   <button class="tile" onclick="rejimBoshla(\'fakt\')"><span class="ic">${IC.fakt}</span><b>Tezkor faktlar</b></button>\n   <button class="tile" onclick="rejimBoshla(\'test\')"><span class="ic">${IC.test}</span><b>Test bilan sinash</b></button>\n  </div>\n  <button class="btn" onclick="quiz()">🎲 Aralash quiz (5 savol)</button>\n  <div class="card"><b>📈 Natijalarim</b><div id="natija"><p class="sub">Yuklanmoqda...</p></div></div>\n  <p class="sub">Demo kontent: 11-sinf Matematika va Ingliz tili to\'liq tayyor.</p>`;\n  const r=await api(\'/api/results\',{});\n  const el=document.getElementById(\'natija\'); if(!el)return;\n  if(!r.royxat||!r.royxat.length){el.innerHTML=\'<p class="sub">Hali test ishlamadingiz. Birinchi testni ishlab, koin yig\\\'ing!</p>\';return;}\n  el.innerHTML=r.royxat.map(x=>`<p>${x.fan} · ${x.mavzu} — <b>${x.togri}/${x.jami}</b></p>`).join(\'\')\n    +`<p class="sub">O\'rtacha natija: <b>${r.ortacha}%</b></p>`;\n}\nasync function oqituvchi(){\n  E.innerHTML=`<h2>👩\u200d🏫 O\'qituvchi paneli</h2><p class="sub">${ME.sinf}-sinf bo\'yicha tahlil</p><div id="tahlil"><p class="sub">Yuklanmoqda...</p></div>`;\n  const r=await api(\'/api/teacher\',{sinf:ME.sinf});\n  const el=document.getElementById(\'tahlil\'); if(!el)return;\n  let h=\'<div class="card"><b>📊 Eng qiyin mavzular</b>\';\n  h+=(r.mavzular&&r.mavzular.length)?r.mavzular.map(x=>`<p>${x.fan} · ${x.mavzu} — o\'rtacha <b>${x.foiz}%</b> (${x.soni} urinish)</p>`).join(\'\'):\'<p class="sub">Hali ma\\\'lumot yo\\\'q. O\\\'quvchilar test ishlagach chiqadi.</p>\';\n  h+=\'</div><div class="card"><b>🧑\u200d🎓 E\\\'tibor kerak o\\\'quvchilar</b>\';\n  h+=(r.oquvchilar&&r.oquvchilar.length)?r.oquvchilar.map(x=>`<p>${x.name} — o\'rtacha <b>${x.foiz}%</b></p>`).join(\'\'):\'<p class="sub">Hali ma\\\'lumot yo\\\'q.</p>\';\n  el.innerHTML=h+\'</div>\';\n}\nfunction fanlar(){\n  document.getElementById(\'nav\').classList.remove(\'hide\');\n  E.innerHTML=`<h2>📕 Darslikdan mavzu qidirish</h2>\n  <input placeholder="Mavzu nomini yozing, masalan: hosila" oninput="darslikQidir(this.value)">\n  <div id="qidiruv"></div><h2>Fan tanlang</h2><div class="grid">`\n   +Object.keys(KONTENT).map(f=>`<button class="tile" onclick="mavzular(\'${f}\')"><span class="ic">${FANIC[f]||IC.kitob}</span><b>${f}</b></button>`).join(\'\')\n   +["Fizika","Kimyo","Tarix","Biologiya"].map(f=>`<button class="tile" onclick="alert(\'Tez orada qo\\\\\'shiladi\')"><span class="ic">${FANIC[f]||IC.kitob}</span><b>${f}</b><br><span class="sub">tez orada</span></button>`).join(\'\')\n   +`</div>`;\n  darslikQidir(\'\');\n}\nfunction mavzular(fan){\n  E.innerHTML=`<h2>${fan}</h2>`+KONTENT[fan].map((m,i)=>\n   `<button class="btn alt" onclick="mavzu(\'${fan}\',${i},\'qisqa\')">${i+1}. ${m.nom}</button>`).join(\'\');\n}\nfunction mavzu(fan,i,yorliq){\n  const m=KONTENT[fan][i]; let ich=\'\';\n  if(yorliq==\'qisqa\')ich=\'<ul>\'+m.qisqa.map(x=>`<li>${x}</li>`).join(\'\')+\'</ul>\';\n  if(yorliq==\'qadam\')ich=\'<ol>\'+m.qadamlar.map(x=>`<li>${x}</li>`).join(\'\')+\'</ol>\';\n  if(yorliq==\'fakt\')ich=\'<ul>\'+m.faktlar.map(x=>`<li><b>${x}</b></li>`).join(\'\')+\'</ul>\';\n  if(yorliq==\'test\'){\n    testHolat={javob:0,togri:0,fan:fan,mavzu:m.nom,jami:m.test.length};\n    ich=m.test.map((t,ti)=>`<div class="card"><b>${ti+1}. ${t.savol}</b>`+\n      t.variantlar.map((v,vi)=>`<button class="btn alt opt" onclick="javob(this,${vi},${t.togri},\'${t.izoh.replace(/\'/g,"")}\')">${v}</button>`).join(\'\')+\n      `<p class="sub izoh"></p></div>`).join(\'\')+\'<div id="yakun"></div>\';\n  }\n  E.innerHTML=`<h2>${m.nom}</h2><div class="tabs">`\n   +[[\'qisqa\',\'Qisqa\'],[\'qadam\',\'Qadamlar\'],[\'fakt\',\'Faktlar\'],[\'test\',\'Test\']]\n    .map(([v,t])=>`<button class="${yorliq==v?\'on\':\'\'}" onclick="mavzu(\'${fan}\',${i},\'${v}\')">${t}</button>`).join(\'\')\n   +`</div>${yorliq==\'test\'?ich:\'<div class="card">\'+ich+\'</div>\'}\n   <button class="btn alt" onclick="mavzular(\'${fan}\')">← Mavzularga qaytish</button>`;\n  window.scrollTo(0,0);\n}\nasync function javob(btn,tan,togri,izoh){\n  const karta=btn.parentElement;\n  karta.querySelectorAll(\'button\').forEach(b=>b.disabled=true);\n  btn.classList.add(tan==togri?\'ok\':\'bad\');\n  if(tan!=togri)karta.querySelectorAll(\'button\')[togri].classList.add(\'ok\');\n  karta.querySelector(\'.izoh\').textContent=(tan==togri?\'✅ To‘g‘ri! \':\'❌ Nega xato? \')+izoh;\n  testHolat.javob++; if(tan==togri)testHolat.togri++;\n  if(testHolat.javob==testHolat.jami){\n    const r=await api(\'/api/test\',{fan:testHolat.fan,mavzu:testHolat.mavzu,togri:testHolat.togri,jami:testHolat.jami});\n    const foiz=Math.round(testHolat.togri/testHolat.jami*100);\n    document.getElementById(\'yakun\').innerHTML=`<div class="card" style="text-align:center">\n      <h2>${testHolat.togri}/${testHolat.jami} · ${foiz}%</h2>\n      <p class="sub">${r.koin?(\'🪙 +\'+r.koin+\' koin oldingiz!\'):\'Bu mavzu uchun koin avval olingan, lekin mashq foydali!\'}</p>\n      <button class="btn" onclick="bosh()">Bosh sahifaga</button></div>`;\n    if(r.koin)ME.coins=(ME.coins||0)+r.koin;\n  }\n}\nasync function kitoblar(){\n  document.getElementById(\'nav\').classList.remove(\'hide\');\n  E.innerHTML=`<h2>📖 Kitoblar katalogi</h2><p class="sub">Almashinuv maktab kutubxonasi orqali o\'tadi.</p>\n  <div id="royxat"><p class="sub">Yuklanmoqda...</p></div>\n  <div class="card"><b>➕ Kitob qo\'shish</b><p class="sub">Kutubxonachi tasdiqlagach +5 koin beriladi.</p>\n  <input id="knom" placeholder="Kitob nomi"><input id="kmual" placeholder="Muallifi">\n  <button class="btn" onclick="kitobQosh()">Qo\'shish</button></div>`;\n  const r=await api(\'/api/books\',{});\n  const el=document.getElementById(\'royxat\'); if(!el)return;\n  if(!r.royxat||!r.royxat.length){el.innerHTML=\'<div class="card"><p class="sub">Katalog bo\\\'sh. Birinchi bo\\\'lib kitob qo\\\'shing!</p></div>\';return;}\n  el.innerHTML=r.royxat.map(b=>`<div class="card"><b>📖 ${b.title}</b> — ${b.author}\n    <span class="badge ${b.status==\'mavjud\'?\'\':\'band\'}">${{mavjud:\'mavjud\',tekshiruvda:\'tekshiruvda\',yolda:\'kutubxonaga yo\\\'lda\',kutubxonada:\'kutubxonada\',berildi:\'o\\\'quvchida\',band:\'band\'}[b.status]||b.status}</span>\n    ${b.status==\'mavjud\'&&!b.meniki?`<button class="btn alt" onclick="kitobSora(${b.id})">🙋 Menga kerak</button>`:\'\'}\n    ${b.meniki?\'<p class="sub">Sizning kitobingiz</p>\':\'\'}</div>`).join(\'\');\n}\nasync function kitobQosh(){\n  const nom=document.getElementById(\'knom\').value.trim(), mual=document.getElementById(\'kmual\').value.trim();\n  if(!nom||!mual){alert(\'Nom va muallifni yozing\');return;}\n  const r=await api(\'/api/book_add\',{title:nom,author:mual}); alert(r.ok?\'Kitob yuborildi! Kutubxonachi tasdiqlagach katalogda chiqadi. Kimdir olib o\\\'qisa, 10 coin olasiz.\':(r.xato||\'Xato\')); kitoblar();\n}\nasync function kitobSora(id){\n  const r=await api(\'/api/book_request\',{id:id});\n  alert(r.ok?"So\'rov yuborildi! Kitob egasi javob bersa, botdan xabar boradi.":"Bu kitob hozir band.");\n  kitoblar();\n}\nfunction profil(){\n  document.getElementById(\'nav\').classList.remove(\'hide\');\n  E.innerHTML=`<h2>👤 Profilim</h2><div class="card">\n  <p><b>${ME.name}</b></p><p class="sub">${ME.role==\'oqituvchi\'?"O\'qituvchi":ME.role==\'kutubxonachi\'?\'Kutubxonachi\':"O\'quvchi"} · ${ME.sinf}-sinf</p>\n  <p class="coin">🪙 ${ME.coins||0} koin</p></div>\n  <div class="card" id="reyting"><p class="sub">Reyting yuklanmoqda...</p></div>\n  <button class="btn alt" onclick="tanlov={role:ME.role,sinf:ME.sinf};salom()">Rol va sinfni o\'zgartirish</button>`;\n  reyting();\n}\n\nlet aiChatId=null, aiBand=false;\nfunction esc(t){return t.replace(/&/g,\'&amp;\').replace(/</g,\'&lt;\')\n  .replace(/\\*\\*(.+?)\\*\\*/g,\'<b>$1</b>\').replace(/\\*(.+?)\\*/g,\'<i>$1</i>\');}\nfunction xabarQosh(matn,kim){\n  const el=document.getElementById(\'chat\'); if(!el)return null;\n  const d=document.createElement(\'div\'); d.className=\'msg \'+kim; d.innerHTML=esc(matn);\n  el.appendChild(d); window.scrollTo(0,document.body.scrollHeight); return d;\n}\nfunction klaviaturaMosla(){\n  const row=document.getElementById(\'sendrow\'); if(!row)return;\n  const vv=window.visualViewport;\n  if(vv){const farq=window.innerHeight-vv.height-vv.offsetTop;\n    row.style.bottom=(farq>0?farq+6:86)+\'px\';}\n}\nasync function aiChat(id){\n  document.getElementById(\'nav\').classList.remove(\'hide\');\n  aiChatId=id||null;\n  E.innerHTML=`<div class="chathead">\n    <button class="iconbtn" onclick="aiMenyu()">☰</button>\n    <h2>🤖 AI yordamchi</h2>\n    <button class="iconbtn" onclick="aiMavzu=null;aiChat()">＋ Yangi</button></div>\n  <div class="chat" id="chat" style="padding-bottom:180px"><p class="sub">Yuklanmoqda...</p></div>\n  <div class="sendrow" id="sendrow">\n    <input id="aiyoz" placeholder="Savolingizni yozing..." autocomplete="off"\n      onkeydown="if(event.key==\'Enter\')aiYubor()" onfocus="setTimeout(klaviaturaMosla,300)">\n    <button class="btn" id="aibtn" onclick="aiYubor()">➤</button></div>`;\n  if(window.visualViewport){visualViewport.addEventListener(\'resize\',klaviaturaMosla);}\n  const r=await api(\'/api/ai_history\',{chat_id:aiChatId});\n  const el=document.getElementById(\'chat\'); if(!el)return;\n  el.innerHTML=\'\';\n  if(r.chat_id)aiChatId=r.chat_id;\n  if(r.xabarlar&&r.xabarlar.length){\n    r.xabarlar.forEach(x=>xabarQosh(x.text,x.role==\'user\'?\'men\':\'ai\'));\n  }else{\n    xabarQosh(aiMavzu?("\'"+aiMavzu.nom+"\' mavzusini birga tushunamiz. Qaysi joyi qiyin bo\'ldi? Yozing, qadam-baqadam tushuntiraman 😊")\n      :("Assalomu alaykum, "+ME.name+"! Qaysi mavzu qiyin bo\'layapti? Birga tushunamiz 😊"),\'ai\');\n  }\n  window.scrollTo(0,document.body.scrollHeight);\n}\nasync function aiMenyu(){\n  document.getElementById(\'nav\').classList.remove(\'hide\');\n  E.innerHTML=`<h2>🤖 AI yordamchi</h2><p class="sub">Yangi suhbat boshlang yoki eskisini davom ettiring.</p>\n  <button class="btn" onclick="aiMavzu=null;aiChat()">＋ Yangi suhbat boshlash</button>\n  <div id="chatlar"><p class="sub">Yuklanmoqda...</p></div>`;\n  const r=await api(\'/api/ai_chats\',{});\n  const el=document.getElementById(\'chatlar\'); if(!el)return;\n  el.innerHTML=(r.chatlar&&r.chatlar.length)\n    ? r.chatlar.map(ch=>`<button class="chatrow" onclick="aiChat(${ch.id})">💬 ${esc(ch.title)}<br><span class="sub">${ch.sana}</span></button>`).join(\'\')\n    : \'<p class="sub">Hali suhbat yo\\\'q.</p>\';\n}\nasync function aiYubor(){\n  if(aiBand)return;\n  const inp=document.getElementById(\'aiyoz\'); const matn=inp.value.trim(); if(!matn)return;\n  inp.value=\'\'; aiBand=true;\n  document.getElementById(\'aibtn\').disabled=true;\n  xabarQosh(matn,\'men\');\n  const kut=xabarQosh(\'\',\'ai\');\n  if(kut)kut.innerHTML=\'<span class="dots"><span></span><span></span><span></span></span>\';\n  window.scrollTo(0,document.body.scrollHeight);\n  const r=await api(\'/api/ai\',{text:matn,chat_id:aiChatId,mavzu_id:aiMavzu?aiMavzu.id:null});\n  if(r.chat_id)aiChatId=r.chat_id;\n  if(kut)kut.innerHTML=esc(r.javob||"Kechirasiz, hozir javob bera olmadim. Birozdan keyin urinib ko\'ring.");\n  aiBand=false;\n  const btn=document.getElementById(\'aibtn\'); if(btn)btn.disabled=false;\n  window.scrollTo(0,document.body.scrollHeight);\n}\n\nlet aiMavzu=null;\nasync function darslikQidir(q){\n  const el=document.getElementById(\'qidiruv\'); if(!el)return;\n  const r=await api(\'/api/mavzu_qidir\',{q:q});\n  el.innerHTML=(r.royxat&&r.royxat.length)\n    ? r.royxat.map(t=>`<button class="btn alt" style="text-align:left" onclick="mavzuOch(${t.id})">📕 ${t.nom} <span class="sub">(${t.bet}-bet)</span></button>`).join(\'\')\n    : \'<p class="sub">Mavzu topilmadi. Boshqa so\\\'z bilan yozib ko\\\'ring.</p>\';\n}\nasync function mavzuOch(id){\n  E.innerHTML=\'<h2>📕 Mavzu tayyorlanmoqda...</h2><p class="sub">Birinchi marta ochilsa biroz kutiladi, keyin tayyor chiqadi.</p>\';\n  const r=await api(\'/api/mavzu\',{id:id});\n  if(r.xato||!r.izoh){E.innerHTML=`<h2>${r.nom||\'Mavzu\'}</h2><div class="card"><p>${r.xato||\'Xato chiqdi\'}</p></div>\n    <button class="btn alt" onclick="fanlar()">← Orqaga</button>`;return;}\n  const z=r.izoh;\n  testHolat={javob:0,togri:0,fan:r.fan,mavzu:r.nom,jami:(z.test||[]).length};\n  E.innerHTML=`<h2>${r.nom}</h2><p class="sub">Darslik, ${r.bet}-bet</p>\n  <div class="card"><b>📌 Qisqa tushuntirish</b><p>${esc(z.qisqa||\'\')}</p></div>\n  <div class="card"><b>⚡ Muhim faktlar</b><ul>${(z.faktlar||[]).map(f=>`<li>${esc(f)}</li>`).join(\'\')}</ul></div>\n  <div class="card"><b>✏️ Misol</b><p>${esc(z.misol||\'\')}</p></div>\n  <h2>Mustahkamlash: 5 savol</h2>`\n  +(z.test||[]).map((t,ti)=>`<div class="card"><b>${ti+1}. ${esc(t.savol)}</b>`+\n      t.variantlar.map((v,vi)=>`<button class="btn alt opt" onclick="javob(this,${vi},${t.togri},\'${(t.izoh||\'\').replace(/\'/g,\'\')}\')">${esc(v)}</button>`).join(\'\')+\n      `<p class="sub izoh"></p></div>`).join(\'\')\n  +`<div id="yakun"></div>\n  <div class="card"><b>Tushundingizmi?</b>\n  <button class="btn" onclick="bosh()">✅ Ha, tushundim</button>\n  <button class="btn alt" onclick="aiMavzu={id:${id},nom:\'${r.nom.replace(/\'/g,\'\')}\'};aiChat()">🤖 Yo\'q, AI tushuntirsin</button></div>\n  <button class="btn alt" onclick="fanlar()">← Mavzularga qaytish</button>`;\n  window.scrollTo(0,0);\n}\nasync function savollar(){\n  document.getElementById(\'nav\').classList.remove(\'hide\');\n  E.innerHTML=`<h2>🤝 Savol-javob</h2>\n  <div class="card"><b>Savol berish</b>\n  <input id="sfan" placeholder="Fan (masalan: Fizika)">\n  <input id="smatn" placeholder="Savolingizni yozing">\n  <button class="btn" onclick="savolBer()">Yuborish</button>\n  <p class="sub">Javob bergan odam koinni siz "Foydali" deb belgilasangiz oladi.</p></div>\n  <div id="savolroyxat"><p class="sub">Yuklanmoqda...</p></div>`;\n  const r=await api(\'/api/savollar\',{});\n  const el=document.getElementById(\'savolroyxat\'); if(!el)return;\n  el.innerHTML=(r.royxat&&r.royxat.length)?r.royxat.map(q=>`<div class="card">\n    <b>[${esc(q.fan)}]</b> ${esc(q.text)} ${q.status==\'yechildi\'?\'<span class="badge">✅ yechim topildi</span>\':\'\'}\n    <p class="sub">${esc(q.muallif||\'\')}</p>\n    ${(q.javoblar||[]).map(a=>`<div style="background:#FAF7F0;border-radius:12px;padding:10px;margin:6px 0">\n      ${a.foydali?\'⭐ \':\'\'}${esc(a.text)}<p class="sub">${esc(a.muallif||\'\')}</p>\n      ${q.meniki&&!a.foydali&&q.status!=\'yechildi\'?`<button class="btn alt" onclick="foydali(${a.id})">✅ Foydali deb belgilash</button>`:\'\'}\n    </div>`).join(\'\')}\n    ${!q.meniki&&q.status!=\'yechildi\'?`<input id="javob${q.id}" placeholder="Javobingiz (kamida 15 harf)">\n    <button class="btn alt" onclick="javobYoz(${q.id})">Javob yozish</button>`:\'\'}\n  </div>`).join(\'\'):\'<p class="sub">Hali savol yo\\\'q. Birinchi bo\\\'lib bering!</p>\';\n}\nasync function savolBer(){\n  const fan=document.getElementById(\'sfan\').value.trim(), text=document.getElementById(\'smatn\').value.trim();\n  if(!fan||text.length<10){alert(\'Fan va savolni to\\\'liq yozing\');return;}\n  await api(\'/api/savol_qosh\',{fan:fan,text:text}); savollar();\n}\nasync function javobYoz(qid){\n  const text=document.getElementById(\'javob\'+qid).value.trim();\n  const r=await api(\'/api/javob_yoz\',{qid:qid,text:text});\n  alert(r.ok?"Javob yuborildi! Savol egasi foydali deb belgilaydi.":(r.xato||\'Xato\'));\n  savollar();\n}\nasync function foydali(aid){await api(\'/api/foydali\',{aid:aid}); savollar();}\nasync function reyting(){\n  const r=await api(\'/api/reyting\',{});\n  const el=document.getElementById(\'reyting\'); if(!el)return;\n  el.innerHTML=\'<b>🏆 \'+ME.sinf+\'-sinf reytingi</b>\'\n    +((r.royxat||[]).map((x,i)=>`<p>${i+1}. ${esc(x.name)} — <span class="coin">🪙 ${x.coins}</span></p>`).join(\'\')||\'<p class="sub">Hali yo\\\'q</p>\')\n    +`<p class="sub">Sizning o\'rningiz: <b>${r.orin||\'-\'}</b></p>`;\n}\nasync function kutubxonachi(){\n  document.getElementById(\'nav\').classList.remove(\'hide\');\n  E.innerHTML=`<h2>📚 Kutubxonachi paneli</h2><div id="kpanel"><p class="sub">Yuklanmoqda...</p></div>`;\n  const r=await api(\'/api/kutubxona\',{});\n  const el=document.getElementById(\'kpanel\'); if(!el)return;\n  const tugma={tekshiruvda:[[\'tasdiq\',\'✅ Tasdiqlash (+5 koin egasiga)\'],[\'rad\',\'❌ Rad etish\']],\n    yolda:[[\'qabul\',\'📥 Kitob qabul qilindi\']],\n    kutubxonada:[[\'topshir\',\'🤲 O\\\'quvchiga topshirildi\']],\n    berildi:[[\'qaytar\',\'↩️ Qaytarildi\']]};\n  const holat={tekshiruvda:\'tekshiruvda\',yolda:\'kutubxonaga yo\\\'lda\',kutubxonada:\'kutubxonada\',berildi:\'o\\\'quvchida\',mavjud:\'mavjud\'};\n  el.innerHTML=(r.royxat&&r.royxat.length)?r.royxat.map(b=>`<div class="card">\n    <b>📖 ${esc(b.title)}</b> — ${esc(b.author)}<p class="sub">Holati: ${holat[b.status]||b.status} · Egasi: ${esc(b.egasi||\'\')}</p>\n    ${(tugma[b.status]||[]).map(([a,t])=>`<button class="btn alt" onclick="kitobHarakat(${b.id},\'${a}\')">${t}</button>`).join(\'\')}\n  </div>`).join(\'\'):\'<p class="sub">Hozircha ish yo\\\'q.</p>\';\n}\nasync function kitobHarakat(id,amal){await api(\'/api/kutubxona_harakat\',{id:id,amal:amal}); kutubxonachi();}\nfunction quiz(){\n  const hammasi=[];\n  Object.keys(KONTENT).forEach(f=>KONTENT[f].forEach(m=>m.test.forEach(t=>hammasi.push({...t,fan:f}))));\n  const tanlangan=hammasi.sort(()=>Math.random()-0.5).slice(0,5);\n  const sana=new Date().toISOString().slice(0,10);\n  testHolat={javob:0,togri:0,fan:\'Quiz\',mavzu:sana,jami:tanlangan.length};\n  E.innerHTML=`<h2>🎲 Aralash quiz</h2><p class="sub">5 ta tasodifiy savol. Koin kuniga bir marta beriladi.</p>`\n   +tanlangan.map((t,ti)=>`<div class="card"><b>${ti+1}. [${t.fan}] ${esc(t.savol)}</b>`+\n      t.variantlar.map((v,vi)=>`<button class="btn alt opt" onclick="javob(this,${vi},${t.togri},\'${(t.izoh||\'\').replace(/\'/g,\'\')}\')">${esc(v)}</button>`).join(\'\')+\n      `<p class="sub izoh"></p></div>`).join(\'\')\n   +`<div id="yakun"></div><button class="btn alt" onclick="bosh()">← Bosh sahifa</button>`;\n  window.scrollTo(0,0);\n}\nboshlanish();\n</script></body></html>\n'

async def miniapp_sahifa(request):
    return web.Response(text=MINIAPP_HTML, content_type="text/html")

async def api_me(request):
    data = await request.json()
    u = tg_user(data.get("initData", ""))
    if not u: return web.json_response({})
    qator = c.execute("SELECT name,sinf,coins,role,viloyat,tuman,maktab,harf,fan,tasdiq FROM users WHERE id=%s", (u["id"],)).fetchone()
    return web.json_response(qator or {})

async def api_profile(request):
    data = await request.json()
    u = tg_user(data.get("initData", ""))
    if not u: return web.json_response({"ok": False})
    ism=(data.get("ism") or u.get("first_name","")).strip()[:80]
    eski=profil_qator(u["id"])
    c.execute("INSERT INTO users(id,name,sinf,role,viloyat,tuman,maktab,harf) VALUES(%s,%s,%s,%s,%s,%s,%s,%s) "
              "ON CONFLICT (id) DO UPDATE SET name=EXCLUDED.name, sinf=EXCLUDED.sinf, role=EXCLUDED.role, "
              "viloyat=EXCLUDED.viloyat, tuman=EXCLUDED.tuman, maktab=EXCLUDED.maktab, harf=EXCLUDED.harf",
              (u["id"], ism, int(data["sinf"]), data["role"], (data.get("viloyat") or "")[:60],
               (data.get("tuman") or "").strip()[:60], int(data["maktab"]) if str(data.get("maktab","")).isdigit() else None,
               (data.get("harf") or "")[:3]))
    if data.get("fan"):
        c.execute("UPDATE users SET fan=%s WHERE id=%s",(str(data["fan"])[:40],u["id"]))
    if data["role"]=="oqituvchi" and not (eski and eski.get("role")=="oqituvchi" and eski.get("tasdiq")):
        c.execute("UPDATE users SET tasdiq=FALSE WHERE id=%s",(u["id"],))
        kb=InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text="✅ Tasdiqlash",callback_data=f"oq_tasdiq:{u['id']}"),
            InlineKeyboardButton(text="❌ Rad etish",callback_data=f"oq_rad:{u['id']}")]])
        await admin_xabar(f"👩‍🏫 O'qituvchi tasdiq so'rayapti\n{ism} · {data.get('fan','')} fani\n"
            f"{data.get('viloyat')} · {data.get('tuman')} · {data.get('maktab')}-maktab",kb)
    return web.json_response({"ok": True})


async def api_test(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u: return web.json_response({"koin":0})
    oldin=c.execute("SELECT id FROM results WHERE user_id=%s AND fan=%s AND mavzu=%s",
                    (u["id"],data["fan"],data["mavzu"])).fetchone()
    c.execute("INSERT INTO results(user_id,fan,mavzu,togri,jami) VALUES(%s,%s,%s,%s,%s)",
              (u["id"],data["fan"],data["mavzu"],int(data["togri"]),int(data["jami"])))
    koin=0
    if koin: coin(u["id"],koin)
    return web.json_response({"koin":koin})

async def api_results(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u: return web.json_response({"royxat":[],"ortacha":0})
    rows=c.execute("SELECT fan,mavzu,togri,jami FROM results WHERE user_id=%s ORDER BY sana DESC LIMIT 10",(u["id"],)).fetchall()
    jami=sum(r["jami"] for r in rows); togri=sum(r["togri"] for r in rows)
    return web.json_response({"royxat":rows,"ortacha":round(togri/jami*100) if jami else 0})

async def api_teacher(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u: return web.json_response({})
    mavzular=c.execute("""SELECT r.fan,r.mavzu,COUNT(*) soni,
        ROUND(100.0*SUM(r.togri)/NULLIF(SUM(r.jami),0)) foiz
        FROM results r JOIN users us ON us.id=r.user_id WHERE us.sinf=%s
        GROUP BY r.fan,r.mavzu ORDER BY foiz ASC LIMIT 10""",(int(data["sinf"]),)).fetchall()
    oquvchilar=c.execute("""SELECT us.name,ROUND(100.0*SUM(r.togri)/NULLIF(SUM(r.jami),0)) foiz
        FROM results r JOIN users us ON us.id=r.user_id WHERE us.sinf=%s
        GROUP BY us.name ORDER BY foiz ASC LIMIT 10""",(int(data["sinf"]),)).fetchall()
    for r in mavzular+oquvchilar: r["foiz"]=int(r["foiz"] or 0)
    return web.json_response({"mavzular":mavzular,"oquvchilar":oquvchilar})

async def api_books(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    c.execute("UPDATE books SET status='mavjud',requested_by=NULL WHERE status='yolda' AND holat_sana < NOW() - INTERVAL '3 days'")
    me=profil_qator(u["id"]) if u else None
    if maktab_toliqmi(me):
        rows=c.execute(f"""SELECT b.id,b.title,b.author,b.status,b.user_id FROM books b
            JOIN users us ON us.id=b.user_id JOIN users me ON me.id=%s
            WHERE {MAKTAB_SHART} ORDER BY b.id DESC LIMIT 30""",(u["id"],)).fetchall()
    else:
        rows=c.execute("SELECT id,title,author,status,user_id FROM books WHERE user_id=%s ORDER BY id DESC LIMIT 30",(u["id"] if u else 0,)).fetchall()
    rows=[r for r in rows if r["status"]!="tekshiruvda" or (u and r["user_id"]==u["id"])]
    for r in rows: r["meniki"]=bool(u and r.pop("user_id")==u["id"])
    return web.json_response({"royxat":rows})

async def api_book_add(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u: return web.json_response({"ok":False})
    bor=c.execute("SELECT id FROM books WHERE user_id=%s AND lower(title)=lower(%s)",(u["id"],data["title"])).fetchone()
    if bor: return web.json_response({"ok":False,"xato":"Bu kitobni allaqachon qo'shgansiz."})
    c.execute("INSERT INTO books(user_id,title,author,status) VALUES(%s,%s,%s,'tekshiruvda')",(u["id"],data["title"][:100],data["author"][:100]))
    return web.json_response({"ok":True})

async def api_book_request(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u: return web.json_response({"ok":False})
    b=c.execute("SELECT * FROM books WHERE id=%s",(int(data["id"]),)).fetchone()
    if not b or b["status"]!="mavjud" or b["user_id"]==u["id"]:
        return web.json_response({"ok":False})
    c.execute("UPDATE books SET requested_by=%s WHERE id=%s",(u["id"],b["id"]))
    kb=InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="✅ Beraman",callback_data=f"kitob_ha:{b['id']}"),
        InlineKeyboardButton(text="❌ Bera olmayman",callback_data=f"kitob_yoq:{b['id']}")]])
    try: await bot.send_message(b["user_id"], f"📖 '{b['title']}' kitobingiz {u.get('first_name','')}ga kerak. Kutubxonaga olib kela olasizmi?", reply_markup=kb)
    except Exception: pass
    return web.json_response({"ok":True})


async def api_ai_chats(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u: return web.json_response({"chatlar":[]})
    rows=c.execute("SELECT id,title,TO_CHAR(sana,'DD.MM.YYYY') sana FROM ai_chats WHERE user_id=%s ORDER BY id DESC LIMIT 30",(u["id"],)).fetchall()
    return web.json_response({"chatlar":rows})

async def api_ai_history(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u: return web.json_response({"xabarlar":[]})
    chat_id=data.get("chat_id")
    # chat_id yo'q = yangi suhbat. Eski suhbatni o'zi yuklamaydi.
    if not chat_id: return web.json_response({"xabarlar":[],"chat_id":None})
    rows=c.execute("SELECT role,text FROM ai_messages WHERE user_id=%s AND chat_id=%s ORDER BY id DESC LIMIT 50",(u["id"],chat_id)).fetchall()
    return web.json_response({"xabarlar":list(reversed(rows)),"chat_id":chat_id})

def ai_kontekst(uid):
    """AI ga aniq platforma ma'lumoti: taxmin qilmasligi uchun."""
    me=profil_qator(uid)
    if not me:
        return "Foydalanuvchi hali ro'yxatdan o'tmagan."
    qatorlar=[]
    rol="o'qituvchi" if me.get("role")=="oqituvchi" else "o'quvchi"
    qatorlar.append(f"Foydalanuvchi: {me.get('name')}, {rol}"
        + (f", {me.get('fan')} fani" if me.get("fan") else "")
        + f", {me.get('viloyat')}, {me.get('tuman')}, {me.get('maktab')}-maktab, "
          f"{me.get('sinf')}-{me.get('harf')} sinf, koini: {me.get('coins') or 0}")
    if not maktab_toliqmi(me):
        qatorlar.append("Maktab ma'lumoti to'liq emas, sinf haqida aniq ma'lumot yo'q.")
        return "\n".join(qatorlar)
    # o'z sinfi
    sinfdoshlar=c.execute(f"""SELECT us.name,us.coins FROM users us JOIN users me ON me.id=%s
        WHERE {MAKTAB_SHART} AND us.role='oquvchi' AND us.sinf=%s AND us.harf=%s
        ORDER BY us.coins DESC""",(uid,me["sinf"],me["harf"])).fetchall()
    qatorlar.append(f"UNING O'Z SINFI {me['sinf']}-{me['harf']}: jami {len(sinfdoshlar)} o'quvchi "
        f"ro'yxatdan o'tgan. Ismlari: " + ", ".join(s["name"] or "?" for s in sinfdoshlar))
    # maktabdagi sinflar
    sinflar=c.execute(f"""SELECT us.sinf,us.harf,COUNT(*) soni FROM users us JOIN users me ON me.id=%s
        WHERE {MAKTAB_SHART} AND us.role='oquvchi' GROUP BY us.sinf,us.harf ORDER BY us.sinf,us.harf""",
        (uid,)).fetchall()
    qatorlar.append(f"{me['maktab']}-maktabda ro'yxatdan o'tgan sinflar: "
        + ", ".join(f"{s['sinf']}-{s['harf']}: {s['soni']} o'quvchi" for s in sinflar)
        + f". Maktab bo'yicha jami {sum(s['soni'] for s in sinflar)} o'quvchi.")
    # o'qituvchilar
    oqituvchilar=c.execute(f"""SELECT us.name,us.fan FROM users us JOIN users me ON me.id=%s
        WHERE {MAKTAB_SHART} AND us.role='oqituvchi' AND us.tasdiq""",(uid,)).fetchall()
    qatorlar.append("Maktabdagi tasdiqlangan o'qituvchilar: "
        + (", ".join(f"{o['name']} ({o['fan'] or 'fan belgilanmagan'})" for o in oqituvchilar) or "hali yo'q"))
    # reyting o'rinlari
    for nom,shart,params in [
        ("sinfda","us.sinf=%s AND us.harf=%s",(me["sinf"],me["harf"])),
        ("maktabda","TRUE",())]:
        orin=c.execute(f"""SELECT COUNT(*)+1 soni FROM users us JOIN users me ON me.id=%s
            WHERE {MAKTAB_SHART} AND us.role='oquvchi' AND {shart} AND us.coins>%s""",
            (uid,)+params+(me.get("coins") or 0,)).fetchone()["soni"]
        qatorlar.append(f"Reytingda {nom} {orin}-o'rinda")
    # natijalar
    natija=c.execute("""SELECT COUNT(*) testlar,ROUND(100.0*SUM(togri)/NULLIF(SUM(jami),0)) foiz
        FROM results WHERE user_id=%s""",(uid,)).fetchone()
    if natija and natija["testlar"]:
        qatorlar.append(f"Testlari: {natija['testlar']} ta, o'rtacha {int(natija['foiz'] or 0)}%")
    kuchsiz=c.execute("""SELECT fan,mavzu,ROUND(100.0*SUM(togri)/NULLIF(SUM(jami),0)) foiz
        FROM results WHERE user_id=%s GROUP BY fan,mavzu ORDER BY foiz ASC LIMIT 3""",(uid,)).fetchall()
    if kuchsiz:
        qatorlar.append("Kuchsiz mavzulari: "
            + ", ".join(f"{k['fan']} {k['mavzu']} ({int(k['foiz'] or 0)}%)" for k in kuchsiz))
    # ochiq savollar
    savollar=c.execute(f"""SELECT q.fan,q.text FROM questions q JOIN users us ON us.id=q.user_id
        JOIN users me ON me.id=%s WHERE {MAKTAB_SHART} AND q.status='ochiq'
        ORDER BY q.id DESC LIMIT 5""",(uid,)).fetchall()
    qatorlar.append("Maktabdagi ochiq savollar: "
        + ("; ".join(f"[{s['fan']}] {s['text']}" for s in savollar) or "yo'q"))
    # kitoblar
    kitoblar=c.execute(f"""SELECT b.title,b.author,b.status FROM books b
        JOIN users us ON us.id=b.user_id JOIN users me ON me.id=%s
        WHERE {MAKTAB_SHART} ORDER BY b.id DESC LIMIT 15""",(uid,)).fetchall()
    qatorlar.append("Maktabdagi kitoblar: "
        + ("; ".join(f"{k['title']} ({k['author']}) - {k['status']}" for k in kitoblar) or "yo'q"))
    # e'lonlar
    elonlar=c.execute("""SELECT matn FROM announcements WHERE viloyat=%s AND lower(tuman)=lower(%s)
        AND maktab=%s AND sinf=%s AND harf=%s ORDER BY id DESC LIMIT 3""",
        (me["viloyat"],me["tuman"],me["maktab"],me["sinf"],me["harf"])).fetchall()
    if elonlar:
        qatorlar.append("Sinfga e'lonlar: " + " | ".join(e["matn"] for e in elonlar))
    # jonli o'yin
    oyin=c.execute("""SELECT fan,mavzu,holat FROM games WHERE viloyat=%s AND lower(tuman)=lower(%s)
        AND maktab=%s AND sinf=%s AND harf=%s AND holat!='tugadi' ORDER BY id DESC LIMIT 1""",
        (me["viloyat"],me["tuman"],me["maktab"],me["sinf"],me["harf"])).fetchone()
    qatorlar.append("Jonli o'yin: " + (f"{oyin['fan']} {oyin['mavzu']}, holati {oyin['holat']}"
                                        if oyin else "hozir yo'q"))
    qatorlar.append(
        "Platforma bo'limlari: Bosh sahifa, Fanlar (ichida Kutubxona: kitob almashish), "
        "Savollar (savol-javob, foydali javobga koin), Chat (sinf chati, jonli o'yin, e'lonlar), "
        "Reyting (sinf, maktab, tuman, viloyat), Profil. O'qituvchida Panel, O'yin, E'lon bo'limlari bor. "
        "Sinf chatida 10 soniyada bitta xabar yoziladi, o'qituvchi chatga kira olmaydi, koin berilmaydi. "
        "Jonli o'yinda to'g'ri javob 100 ball, keyingi savolga o'qituvchi o'tkazadi.")
    qatorlar.append(
        "MUHIM QOIDA: platforma, sinf, maktab, reyting, koin, kitob, o'qituvchi haqida so'rasa "
        "faqat yuqoridagi aniq ma'lumotdan javob ber. Sinflarni adashtirma: uning sinfi alohida yozilgan. "
        "Ma'lumotda yo'q narsani o'zingdan to'qima, 'bu haqda ma'lumotim yo'q' deb ayt.")
    return "\n".join(qatorlar)


async def api_ai(request):
    import aiohttp as _aio
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u: return web.json_response({"javob":"Avval bot orqali kiring."})
    matn=str(data.get("text","")).strip()[:1000]
    if not matn: return web.json_response({"javob":"Savolingizni yozing."})
    kalit=os.getenv("GEMINI_API_KEY","")
    if not kalit:
        return web.json_response({"javob":"AI hali ulanmagan. Tez orada ishga tushadi."})
    bugun=c.execute("SELECT COUNT(*) soni FROM ai_messages WHERE user_id=%s AND role='user' AND sana::date=CURRENT_DATE",(u["id"],)).fetchone()["soni"]
    if bugun>=30:
        return web.json_response({"javob":"Bugungi AI limiti tugadi (30 savol). Ertaga yana yozing, suhbatimiz saqlanib qoladi."})
    profil=c.execute("SELECT name,sinf,coins FROM users WHERE id=%s",(u["id"],)).fetchone() or {}
    kuchsiz=c.execute("""SELECT fan,mavzu,ROUND(100.0*SUM(togri)/NULLIF(SUM(jami),0)) foiz
        FROM results WHERE user_id=%s GROUP BY fan,mavzu ORDER BY foiz ASC LIMIT 3""",(u["id"],)).fetchall()
    chat_id=data.get("chat_id")
    if chat_id:
        bor=c.execute("SELECT id FROM ai_chats WHERE id=%s AND user_id=%s",(chat_id,u["id"])).fetchone()
        if not bor: chat_id=None
    if not chat_id:
        chat_id=c.execute("INSERT INTO ai_chats(user_id,title) VALUES(%s,%s) RETURNING id",(u["id"],matn[:60])).fetchone()["id"]
    tarix=c.execute("SELECT role,text FROM ai_messages WHERE user_id=%s AND chat_id=%s ORDER BY id DESC LIMIT 20",(u["id"],chat_id)).fetchall()
    kitoblar=c.execute("SELECT title,author,status,user_id FROM books ORDER BY id DESC LIMIT 20").fetchall()
    kitob_matn="; ".join(f"{k['title']} ({k['author']}) - {'band' if k['status']=='band' else 'mavjud'}"
                          + (" [o'zining kitobi]" if k['user_id']==u["id"] else "") for k in kitoblar) or "katalog bo'sh"
    reyting=c.execute("SELECT name,coins FROM users ORDER BY coins DESC LIMIT 5").fetchall()
    reyting_matn=", ".join(f"{r['name']}: {r['coins']}" for r in reyting) or "hali yo'q"
    orin=c.execute("SELECT COUNT(*)+1 soni FROM users WHERE coins>%s",(profil.get('coins') or 0,)).fetchone()["soni"]
    savollar=c.execute(f"SELECT q.fan,q.text FROM questions q JOIN users us ON us.id=q.user_id JOIN users me ON me.id=%s WHERE {MAKTAB_SHART} AND q.status='ochiq' ORDER BY q.id DESC LIMIT 5",(u["id"],)).fetchall()
    savol_matn="; ".join(f"[{s['fan']}] {s['text']}" for s in savollar) or "ochiq savol yo'q"
    tizim=(f"Sen Darsdosh ilovasining AI yordamchisisan va loyihaning hamma ma'lumotini bilasan.\n"
           f"O'quvchi: {profil.get('name','')}, {profil.get('sinf','?')}-sinf, koini: {profil.get('coins',0)}, reytingdagi o'rni: {orin}.\n"
           f"Kuchsiz mavzulari: " + (", ".join(f"{k['fan']} {k['mavzu']} ({int(k['foiz'] or 0)}%)" for k in kuchsiz) or "hali aniqlanmagan") + "\n"
           f"Kitoblar katalogi: {kitob_matn}\n"
           f"Reyting (top-5): {reyting_matn}\n"
           f"Tengdoshlarning ochiq savollari: {savol_matn}\n"
           f"Ilovadagi bo'limlar: Fanlar (Matematika va Ingliz tili, 11-sinf demo, har birida 5 mavzu: "
           f"Matematika - Hosila, Integral, Logarifm, Trigonometriya, Ehtimollik; "
           f"Ingliz tili - Present Perfect, Conditionals, Passive Voice, Reported Speech, Modal fe'llar), "
           f"Kitoblar katalogi, Profil, testlar (kitob qo'shish +5 koin).\n"
           "Qoidalar: O'zbek tilida, sodda va do'stona javob ber. Koin, kitob, reyting haqida so'rasa yuqoridagi "
           "aniq ma'lumotdan javob ber, o'zingdan to'qima. Kitoblarni so'rasa mavjud/band ekanini aytib ro'yxat qil. "
           "Oldingi suhbatni eslab, unga bog'lab gapir. Uy vazifasini tayyor yechib berma: qadam-baqadam tushuntir. "
           "Javob qisqa va aniq bo'lsin.\n\nANIQLIK MA'LUMOTI:\n" + ai_kontekst(u["id"]))
    if data.get("mavzu_id"):
        mt=c.execute("SELECT nom,matn FROM topics WHERE id=%s",(int(data["mavzu_id"]),)).fetchone()
        if mt: tizim+=f"\nO'quvchi hozir '{mt['nom']}' mavzusini tushunmayapti. Darslik matni:\n{mt['matn'][:6000]}\nShu matn asosida, juda sodda qilib, misol bilan tushuntir."
    contents=[{"role":"user","parts":[{"text":tizim}]},
              {"role":"model","parts":[{"text":"Tushundim, shunaqa yordam beraman."}]}]
    for x in reversed(tarix):
        contents.append({"role":"user" if x["role"]=="user" else "model","parts":[{"text":x["text"]}]})
    contents.append({"role":"user","parts":[{"text":matn}]})
    model=os.getenv("GEMINI_MODEL","gemini-3.5-flash-lite")
    url=f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    try:
        async with _aio.ClientSession() as sess:
            async with sess.post(url,json={"contents":contents,"generationConfig":{"maxOutputTokens":2048,"temperature":0.7}},
                                 headers={"x-goog-api-key":kalit},
                                 timeout=_aio.ClientTimeout(total=60)) as r:
                javob_json=await r.json()
        javob="".join(p.get("text","") for p in javob_json["candidates"][0]["content"]["parts"]).strip()
    except Exception:
        return web.json_response({"javob":"Kechirasiz, AI hozir javob bera olmadi. Birozdan keyin urinib ko'ring."})
    c.execute("INSERT INTO ai_messages(user_id,role,text,chat_id) VALUES(%s,'user',%s,%s)",(u["id"],matn,chat_id))
    c.execute("INSERT INTO ai_messages(user_id,role,text,chat_id) VALUES(%s,'ai',%s,%s)",(u["id"],javob,chat_id))
    return web.json_response({"javob":javob,"chat_id":chat_id})


# --- Darslik PDF tizimi ---
import io, re as _re
c.execute("CREATE TABLE IF NOT EXISTS textbooks(id SERIAL PRIMARY KEY, title TEXT, fan TEXT, sinf INTEGER, drive_id TEXT)")
c.execute("CREATE TABLE IF NOT EXISTS topics(id SERIAL PRIMARY KEY, book_id INTEGER, nom TEXT, bet INTEGER, matn TEXT, izoh TEXT)")

class DarslikState(StatesGroup):
    havola = State(); sinf = State(); fan = State()

@dp.message(lambda m: m.text and m.text.startswith("/darslik"))
async def darslik_boshla(msg: Message, state: FSMContext):
    await state.set_state(DarslikState.havola)
    await msg.answer("📕 Darslik qo'shamiz.\nGoogle Drive havolasini yuboring (kirish 'havolaga ega har kim' bo'lishi kerak):")

@dp.message(DarslikState.havola, F.text, ~F.text.startswith("/"), F.text != "❌ Amalni bekor qilish")
async def darslik_havola(msg: Message, state: FSMContext):
    m=_re.search(r"/d/([\w-]+)", msg.text or "")
    if not m:
        await msg.answer("Havola topilmadi. Drive havolasini to'liq yuboring."); return
    await state.update_data(drive_id=m.group(1))
    await state.set_state(DarslikState.sinf)
    await msg.answer("Nechanchi sinf darsligi? Raqam yozing (6-11):")

@dp.message(DarslikState.sinf, F.text, ~F.text.startswith("/"), F.text != "❌ Amalni bekor qilish")
async def darslik_sinf(msg: Message, state: FSMContext):
    if not (msg.text or "").strip().isdigit():
        await msg.answer("Raqam yozing, masalan 11"); return
    await state.update_data(sinf=int(msg.text.strip()))
    await state.set_state(DarslikState.fan)
    await msg.answer("Fan nomi? Masalan: Matematika")

@dp.message(DarslikState.fan, F.text, ~F.text.startswith("/"), F.text != "❌ Amalni bekor qilish")
async def darslik_fan(msg: Message, state: FSMContext):
    data=await state.get_data(); await state.clear()
    fan=(msg.text or "").strip()[:50]
    await msg.answer("⏳ PDF yuklanmoqda va mavzular ajratilmoqda. 67 MB bo'lsa 1-2 daqiqa ketishi mumkin...")
    try:
        import aiohttp as _aio, tempfile
        url=f"https://drive.usercontent.google.com/download?id={data['drive_id']}&export=download&confirm=t"
        fayl=tempfile.NamedTemporaryFile(delete=False,suffix=".pdf"); yol=fayl.name
        async with _aio.ClientSession() as s:
            async with s.get(url, timeout=_aio.ClientTimeout(total=300)) as r:
                async for bolak in r.content.iter_chunked(1024*256):
                    fayl.write(bolak)
        fayl.close()
        if os.path.getsize(yol)<100000:
            await msg.answer("😔 PDF yuklanmadi. Drive da kirish 'havolaga ega har kim' ekanini tekshiring.")
            return
        await msg.answer("📥 PDF yuklandi, endi mundarija o'qilayapti...")
        def _mundarija():
            from pypdf import PdfReader
            reader=PdfReader(yol)
            jami=len(reader.pages)
            betlar={}
            for i in list(range(min(15,jami)))+list(range(max(0,jami-10),jami)):
                betlar[i]=reader.pages[i].extract_text() or ""
            sarlavhalar=[]
            for i in range(jami):
                t=reader.pages[i].extract_text() or ""
                for qator in t.splitlines()[:12]:
                    mm=_re.match(r"^\s*(?:\d{1,2}\s*[-–]?\s*§|§\s*\d{1,2})\.?\s*(.{4,80})$", qator.strip())
                    if mm:
                        nom=mm.group(1).strip(" .")
                        if len(nom)>3 and not any(s[0].lower()==nom.lower() for s in sarlavhalar):
                            sarlavhalar.append((nom,i+1))
            namuna=""
            for i in sorted(betlar):
                if len(betlar[i])>200:
                    namuna=f"{i+1}-bet ({len(betlar[i])} belgi):\n"+betlar[i][:600]; break
            return jami,betlar,sarlavhalar,namuna
        jami_bet,betlar,sarlavhalar,namuna=await asyncio.to_thread(_mundarija)
        topilgan=[]
        for i,t in betlar.items():
            for qator in t.splitlines():
                mm=_re.match(r"^\s*(?:§\s*\d+[.\s]*)?(.{4,90}?)[\s.·…]{2,}(\d{1,3})\s*$", qator) or \
                   _re.match(r"^\s*(.{6,90}?\D)\s+(\d{1,3})\s*$", qator)
                if mm:
                    nom=mm.group(1).strip(" .")
                    bet=int(mm.group(2))
                    if len(nom)>3 and bet<=jami_bet and not any(t2[0].lower()==nom.lower() for t2 in topilgan):
                        topilgan.append((nom,bet))
        if len(topilgan)<3 and len(sarlavhalar)>=3:
            topilgan=sarlavhalar
        topilgan.sort(key=lambda t:t[1])
        if len(topilgan)<3:
            await msg.answer("👁 Kitob rasm ko'rinishida ekan. Mundarijani AI ko'zi bilan o'qiyapman...")
            try:
                rasmlar=await asyncio.to_thread(bet_rasmlari, yol,
                    list(range(max(0,jami_bet-6),jami_bet))+list(range(min(4,jami_bet))))
                javob=await gemini_rasm(
                    "Bu darslik betlarining rasmlari, orasida mundarija bor. Mundarijadagi barcha mavzularni ajrat. "
                    "FAQAT JSON ro'yxat qaytar: [{\"nom\":\"mavzu nomi\",\"bet\":34}] "
                    "bet - mavzu boshlanadigan bet raqami. Boshqa matn yozma.", rasmlar)
                javob=javob.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
                topilgan=[(x["nom"],int(x["bet"])) for x in _json.loads(javob) if x.get("nom") and x.get("bet")]
                topilgan.sort(key=lambda t:t[1])
            except Exception as e:
                await msg.answer(f"😔 AI ham o'qiy olmadi: {type(e).__name__}")
                return
        if len(topilgan)<3:
            await msg.answer(f"😔 Mavzular ajralmadi (topildi: {len(topilgan)}). Kitob {jami_bet} bet.\n\nNamuna:\n{namuna or 'Matn umuman topilmadi, PDF skaner qilingan rasm bo‘lishi mumkin.'}\n\nShu xabarni skrinshot qilib yuboring.")
            return
        def _matnlar():
            from pypdf import PdfReader
            reader=PdfReader(yol)
            siljish=0
            birinchi=topilgan[0][0][:25].lower()
            for i in range(6,min(jami_bet,80)):
                if birinchi in (reader.pages[i].extract_text() or "").lower():
                    siljish=i-(topilgan[0][1]-1); break
            natija=[]
            for idx,(nom,bet) in enumerate(topilgan):
                boshlanish=max(0,bet-1+siljish)
                tugash=(topilgan[idx+1][1]-1+siljish) if idx+1<len(topilgan) else min(jami_bet,boshlanish+6)
                qismlar=[]
                for i in range(boshlanish,max(boshlanish+1,min(tugash,jami_bet))):
                    qismlar.append(reader.pages[i].extract_text() or "")
                if len("".join(qismlar))<100: qismlar=[]
                natija.append((nom,bet,"\n".join(qismlar)[:9000]))
            return natija
        tayyor=await asyncio.to_thread(_matnlar)
        book_id=c.execute("INSERT INTO textbooks(title,fan,sinf,drive_id) VALUES(%s,%s,%s,%s) RETURNING id",
                          (f"{data['sinf']}-sinf {fan}",fan,data["sinf"],data["drive_id"])).fetchone()["id"]
        for nom,bet,matn in tayyor:
            c.execute("INSERT INTO topics(book_id,nom,bet,matn) VALUES(%s,%s,%s,%s)",(book_id,nom,bet,matn))
        try: os.unlink(yol)
        except Exception: pass
        royxat="\n".join(f"• {n} ({b}-bet)" for n,b in topilgan[:15])
        await msg.answer(f"✅ Tayyor! {len(topilgan)} ta mavzu ajratildi.\n\n{royxat}\n\nEndi {data['sinf']}-sinf o'quvchilari ilovada qidirib topa oladi.")
    except Exception as e:
        await msg.answer(f"😔 Xato chiqdi: {type(e).__name__}. Havola ochiqligini tekshirib, qayta urinib ko'ring.")

def _norm(t):
    return (t or "").lower().replace("’","'").replace("‘","'").replace("ʻ","'").replace("ʼ","'")

async def gemini_rasm(sorov, rasmlar):
    """rasmlar: jpeg bytes ro'yxati. Gemini javob matnini qaytaradi."""
    import base64, aiohttp as _aio
    kalit=os.environ.get("GEMINI_API_KEY","")
    parts=[{"text":sorov}]+[{"inline_data":{"mime_type":"image/jpeg",
        "data":base64.b64encode(r).decode()}} for r in rasmlar]
    async with _aio.ClientSession() as s:
        async with s.post(
            f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={kalit}",
            json={"contents":[{"role":"user","parts":parts}],
                  "generationConfig":{"maxOutputTokens":4096,"temperature":0.2}},
            timeout=_aio.ClientTimeout(total=120)) as r:
            j=await r.json()
    return "".join(p.get("text","") for p in j["candidates"][0]["content"]["parts"]).strip()

def bet_rasmlari(yol, betlar, dpi=130):
    import fitz
    doc=fitz.open(yol); natija=[]
    for i in betlar:
        if 0<=i<len(doc):
            natija.append(doc[i].get_pixmap(dpi=dpi).tobytes("jpeg"))
    doc.close(); return natija

async def kitob_yukla(drive_id):
    import aiohttp as _aio
    yol=f"/tmp/kitob_{drive_id}.pdf"
    if os.path.exists(yol) and os.path.getsize(yol)>100000:
        return yol
    url=f"https://drive.usercontent.google.com/download?id={drive_id}&export=download&confirm=t"
    async with _aio.ClientSession() as s:
        async with s.get(url, timeout=_aio.ClientTimeout(total=300)) as r:
            with open(yol,"wb") as f:
                async for bolak in r.content.iter_chunked(1024*256):
                    f.write(bolak)
    return yol

async def api_mavzu_qidir(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u: return web.json_response({"royxat":[]})
    profil=c.execute("SELECT sinf FROM users WHERE id=%s",(u["id"],)).fetchone() or {}
    q=_norm(data.get("q","")).strip()
    rows=c.execute("""SELECT t.id,t.nom,t.bet,b.fan,b.sinf FROM topics t
        JOIN textbooks b ON b.id=t.book_id WHERE b.sinf=%s ORDER BY t.bet LIMIT 200""",
        (profil.get("sinf") or 11,)).fetchall()
    if q:
        sozlar=q.split()
        rows=[r for r in rows if all(s in _norm(r["nom"]) for s in sozlar)]
    return web.json_response({"royxat":rows[:30]})

async def api_mavzu(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u: return web.json_response({})
    t=c.execute("""SELECT t.id,t.nom,t.bet,t.matn,t.izoh,b.fan FROM topics t
        JOIN textbooks b ON b.id=t.book_id WHERE t.id=%s""",(int(data["id"]),)).fetchone()
    if not t: return web.json_response({})
    if t["izoh"]:
        return web.json_response({"nom":t["nom"],"bet":t["bet"],"fan":t["fan"],"izoh":_json.loads(t["izoh"])})
    kalit=os.environ.get("GEMINI_API_KEY","")
    if not kalit: return web.json_response({"nom":t["nom"],"xato":"AI hali ulanmagan"})
    if len(t["matn"] or "")<100:
        bk=c.execute("SELECT drive_id FROM textbooks WHERE id=(SELECT book_id FROM topics WHERE id=%s)",(t["id"],)).fetchone()
        try:
            yol=await kitob_yukla(bk["drive_id"])
            rasmlar=await asyncio.to_thread(bet_rasmlari, yol, list(range(t["bet"]-1,t["bet"]+3)))
            matn=await gemini_rasm(
                f"Bu darslik betlari, orasida '{t['nom']}' mavzusi bor ({t['bet']}-bet atrofi). Shu asosda o'quvchi uchun tayyorla. "
                "FAQAT JSON qaytar, boshqa matn yozma:\n"
                '{"qisqa":"3-5 gap sodda tushuntirish","faktlar":["fakt1","fakt2","fakt3"],'
                '"misol":"bitta yechilgan misol qadamlar bilan",'
                '"test":[{"savol":"...","variantlar":["a","b","c"],"togri":0,"izoh":"nega"}]}\n'
                "Testda aniq 5 ta savol bo'lsin, togri - to'g'ri variant tartibi (0 dan). O'zbek tilida.", rasmlar)
            matn=matn.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
            izoh=_json.loads(matn)
            c.execute("UPDATE topics SET izoh=%s WHERE id=%s",(_json.dumps(izoh,ensure_ascii=False),t["id"]))
            return web.json_response({"nom":t["nom"],"bet":t["bet"],"fan":t["fan"],"izoh":izoh})
        except Exception:
            return web.json_response({"nom":t["nom"],"xato":"Tayyorlashda xato, qayta urinib ko'ring"})
    sorov=(f"Quyida darslikdagi '{t['nom']}' mavzusi matni. Shu asosda o'quvchi uchun tayyorla. "
           f"FAQAT JSON qaytar, boshqa matn yozma:\n"
           '{"qisqa":"3-5 gap sodda tushuntirish","faktlar":["fakt1","fakt2","fakt3"],'
           '"misol":"bitta yechilgan misol qadamlar bilan",'
           '"test":[{"savol":"...","variantlar":["a","b","c"],"togri":0,"izoh":"nega"}]}\n'
           f"Testda aniq 5 ta savol bo'lsin, togri - to'g'ri variant tartibi (0 dan). O'zbek tilida.\n\nMATN:\n{t['matn'][:7000]}")
    try:
        import aiohttp as _aio
        async with _aio.ClientSession() as s:
            async with s.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={kalit}",
                json={"contents":[{"role":"user","parts":[{"text":sorov}]}],
                      "generationConfig":{"maxOutputTokens":4096,"temperature":0.4}},
                timeout=_aio.ClientTimeout(total=90)) as r:
                j=await r.json()
        matn="".join(p.get("text","") for p in j["candidates"][0]["content"]["parts"]).strip()
        matn=matn.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        izoh=_json.loads(matn)
        c.execute("UPDATE topics SET izoh=%s WHERE id=%s",(_json.dumps(izoh,ensure_ascii=False),t["id"]))
        return web.json_response({"nom":t["nom"],"bet":t["bet"],"fan":t["fan"],"izoh":izoh})
    except Exception:
        return web.json_response({"nom":t["nom"],"xato":"Tayyorlashda xato, qayta urinib ko'ring"})


# --- Hakamlar tuzatishlari: tasdiqlangan koin tizimi ---
c.execute("CREATE TABLE IF NOT EXISTS answers(id SERIAL PRIMARY KEY, qid INTEGER, user_id BIGINT, text TEXT, foydali BOOLEAN DEFAULT FALSE, sana TIMESTAMP DEFAULT NOW())")
c.execute("ALTER TABLE books ADD COLUMN IF NOT EXISTS holat_sana TIMESTAMP DEFAULT NOW()")
c.execute("ALTER TABLE books ADD COLUMN IF NOT EXISTS coin_berildi BOOLEAN DEFAULT FALSE")
YOMON_JAVOB={"bilmasam","bilmayman","bilmiyman","yoq","ha","ok",".","?","idk"}

def javob_tekshir(user_id,qid,text):
    t=(text or "").strip()
    if len(t)<15: return "Javob juda qisqa. Kamida 15 harf yozib, tushuntirib bering."
    if t.lower().strip(" .!?") in YOMON_JAVOB: return "Bu javob hisoblanmaydi."
    if len(set(t.lower().replace(" ","")))<4: return "Ma'nosiz matn qabul qilinmaydi."
    bor=c.execute("SELECT id FROM answers WHERE qid=%s AND user_id=%s",(qid,user_id)).fetchone()
    if bor: return "Bu savolga allaqachon javob bergansiz."
    bir_xil=c.execute("SELECT id FROM answers WHERE user_id=%s AND lower(text)=lower(%s)",(user_id,t)).fetchone()
    if bir_xil: return "Bir xil javobni qayta yozib bo'lmaydi."
    return None

async def foydali_ber(aid, egasi_id):
    a=c.execute("SELECT * FROM answers WHERE id=%s",(aid,)).fetchone()
    if not a or a["foydali"]: return False
    q=c.execute("SELECT * FROM questions WHERE id=%s",(a["qid"],)).fetchone()
    if not q or q["user_id"]!=egasi_id: return False
    c.execute("UPDATE answers SET foydali=TRUE WHERE id=%s",(aid,))
    c.execute("UPDATE questions SET status='yechildi' WHERE id=%s",(a["qid"],))
    pass  # v19: savol-javobga koin berilmaydi
    try: await bot.send_message(a["user_id"],"⭐ Javobingiz foydali deb belgilandi! ")
    except Exception: pass
    return True

@dp.callback_query(F.data.startswith("foydali:"))
async def foydali_cb(cb: CallbackQuery):
    ok=await foydali_ber(int(cb.data.split(":")[1]), cb.from_user.id)
    await cb.message.answer("⭐ Foydali deb belgilandi, javob foydali deb belgilandi." if ok else "Bu javob allaqachon belgilangan.")
    await cb.answer()

async def api_savollar(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    me=profil_qator(u["id"]) if u else None
    if maktab_toliqmi(me):
        rows=c.execute(f"""SELECT q.id,q.fan,q.text,q.status,q.user_id,us.name muallif FROM questions q
            JOIN users us ON us.id=q.user_id JOIN users me ON me.id=%s
            WHERE {MAKTAB_SHART} ORDER BY q.id DESC LIMIT 20""",(u["id"],)).fetchall()
    else:
        rows=c.execute("""SELECT q.id,q.fan,q.text,q.status,q.user_id,us.name muallif FROM questions q
            LEFT JOIN users us ON us.id=q.user_id WHERE q.user_id=%s ORDER BY q.id DESC LIMIT 20""",(u["id"] if u else 0,)).fetchall()
    for q in rows:
        q["meniki"]=bool(u and q.pop("user_id")==u["id"])
        q["javoblar"]=c.execute("""SELECT a.id,a.text,a.foydali,us.name muallif FROM answers a
            LEFT JOIN users us ON us.id=a.user_id WHERE a.qid=%s
            ORDER BY a.foydali DESC, a.id DESC""",(q["id"],)).fetchall()
    return web.json_response({"royxat":rows})

async def api_savol_qosh(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u: return web.json_response({"ok":False})
    if not savol_yaroqlimi(data.get("text","")):
        return web.json_response({"ok":False,"xato":"Savolni to'liq yozing (kamida 8 harf)"})
    c.execute("INSERT INTO questions(user_id,fan,text) VALUES(%s,%s,%s)",(u["id"],data["fan"][:50],data["text"][:500]))
    return web.json_response({"ok":True})

async def api_javob_yoz(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u: return web.json_response({"ok":False})
    q=c.execute("SELECT * FROM questions WHERE id=%s",(int(data["qid"]),)).fetchone()
    if not q or q["user_id"]==u["id"]: return web.json_response({"ok":False,"xato":"O'z savolingizga javob yozib bo'lmaydi."})
    xato=javob_tekshir(u["id"],q["id"],data["text"])
    if xato: return web.json_response({"ok":False,"xato":xato})
    aid=c.execute("INSERT INTO answers(qid,user_id,text) VALUES(%s,%s,%s) RETURNING id",
                  (q["id"],u["id"],data["text"][:1000])).fetchone()["id"]
    kb=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text="✅ Foydali deb belgilash",callback_data=f"foydali:{aid}")]])
    try: await bot.send_message(q["user_id"],f"💬 Savolingizga javob keldi:\nSavol: {q['text']}\nJavob: {data['text']}",reply_markup=kb)
    except Exception: pass
    return web.json_response({"ok":True})

async def api_foydali(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u: return web.json_response({"ok":False})
    return web.json_response({"ok":await foydali_ber(int(data["aid"]),u["id"])})

async def api_reyting(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u: return web.json_response({"royxat":[],"orin":0})
    me=profil_qator(u["id"]); daraja=data.get("daraja","maktab")
    if daraja!="umumiy" and not maktab_toliqmi(me): return web.json_response({"royxat":[],"orin":0,"toliq_emas":True})
    shart={"umumiy":"TRUE",
           "sinf":"us.sinf=me.sinf AND us.harf=me.harf AND "+MAKTAB_SHART,
           "maktab":MAKTAB_SHART,
           "hudud":f"us.viloyat=me.viloyat AND {_tuman_norm('us.tuman')}={_tuman_norm('me.tuman')}",
           "viloyat":"us.viloyat=me.viloyat"}.get(daraja,MAKTAB_SHART)
    rows=c.execute(f"""SELECT us.name,us.coins,us.sinf,us.harf,us.maktab,us.id FROM users us
        JOIN users me ON me.id=%s WHERE {shart} AND us.role='oquvchi'
        ORDER BY us.coins DESC LIMIT 20""",(u["id"],)).fetchall()
    for r in rows: r["meniki"]=r.pop("id")==u["id"]
    orin=c.execute(f"""SELECT COUNT(*)+1 soni FROM users us JOIN users me ON me.id=%s
        WHERE {shart} AND us.role='oquvchi' AND us.coins>me.coins""",(u["id"],)).fetchone()["soni"]
    return web.json_response({"royxat":rows,"orin":orin})

async def api_kutubxona(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    me=profil_qator(u["id"]) if u else None
    if maktab_toliqmi(me):
        rows=c.execute(f"""SELECT b.id,b.title,b.author,b.status,us.name egasi FROM books b
            JOIN users us ON us.id=b.user_id JOIN users me ON me.id=%s
            WHERE {MAKTAB_SHART} AND b.status IN ('tekshiruvda','yolda','kutubxonada','berildi')
            ORDER BY b.id DESC""",(u["id"],)).fetchall()
    else: rows=[]
    return web.json_response({"royxat":rows})

async def api_kutubxona_harakat(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u: return web.json_response({"ok":False})
    b=c.execute("SELECT * FROM books WHERE id=%s",(int(data["id"]),)).fetchone()
    if not b: return web.json_response({"ok":False})
    amal=data["amal"]
    if amal=="tasdiq" and b["status"]=="tekshiruvda":
        c.execute("UPDATE books SET status='mavjud',holat_sana=NOW() WHERE id=%s",(b["id"],))
        if not b["coin_berildi"]:
            coin(b["user_id"],5)
            c.execute("UPDATE books SET coin_berildi=TRUE WHERE id=%s",(b["id"],))
        xabar=f"✅ '{b['title']}' kitobingiz kutubxonachi tomonidan tasdiqlandi! +5 koin 🪙"
        qabul=b["user_id"]
    elif amal=="rad" and b["status"]=="tekshiruvda":
        c.execute("DELETE FROM books WHERE id=%s",(b["id"],))
        xabar=f"❌ '{b['title']}' kitobi tasdiqlanmadi. Nomini tekshirib qayta qo'shing."
        qabul=b["user_id"]
    elif amal=="qabul" and b["status"]=="yolda":
        c.execute("UPDATE books SET status='kutubxonada',holat_sana=NOW() WHERE id=%s",(b["id"],))
        xabar=f"📚 '{b['title']}' kitobi kutubxonaga keldi! Borib olishingiz mumkin."
        qabul=b["requested_by"]
    elif amal=="topshir" and b["status"]=="kutubxonada":
        c.execute("UPDATE books SET status='berildi',holat_sana=NOW() WHERE id=%s",(b["id"],))
        xabar=f"🤲 '{b['title']}' kitobi sizga topshirildi. O'qib bo'lgach kutubxonaga qaytaring."
        qabul=b["requested_by"]
    elif amal=="qaytar" and b["status"]=="berildi":
        c.execute("UPDATE books SET status='mavjud',requested_by=NULL,holat_sana=NOW() WHERE id=%s",(b["id"],))
        xabar=f"↩️ '{b['title']}' kitobingiz qaytarildi va yana katalogda mavjud."
        qabul=b["user_id"]
    else:
        return web.json_response({"ok":False})
    if qabul:
        try: await bot.send_message(qabul,xabar)
        except Exception: pass
    return web.json_response({"ok":True})


# ============================================================
# QO'SHIMCHA: bot buyruqlari + botda AI/test/qidiruv/panellar
#             + Mini App'da "O'yinlar" (AI test) bo'limi
# ============================================================
from aiogram.filters import Command
from aiogram.types import BotCommand
import random as _random

c.execute("CREATE TABLE IF NOT EXISTS ai_test_log(id SERIAL PRIMARY KEY, user_id BIGINT, sana TIMESTAMP DEFAULT NOW())")

BUYRUQLAR = [
    BotCommand(command="start", description="Boshlash, ilovani ochish"),
    BotCommand(command="menu", description="Asosiy menyu"),
    BotCommand(command="yordam", description="Barcha buyruqlar"),
    BotCommand(command="mavzular", description="Tayanch mavzular"),
    BotCommand(command="qidir", description="Darslikdan mavzu qidirish"),
    BotCommand(command="ai", description="AI yordamchi bilan suhbat"),
    BotCommand(command="yangi", description="AI da yangi suhbat"),
    BotCommand(command="suhbatlar", description="Eski AI suhbatlarim"),
    BotCommand(command="savol", description="Tengdoshlarga savol berish"),
    BotCommand(command="savollar", description="Ochiq savollarga javob berish"),
    BotCommand(command="kitoblar", description="Kitoblar katalogi"),
    BotCommand(command="kitob_qosh", description="Kitob qo'shish"),
    BotCommand(command="test", description="Fan bo'yicha test"),
    BotCommand(command="quiz", description="Aralash quiz (5 savol)"),
    BotCommand(command="natijalar", description="Test natijalarim"),
    BotCommand(command="reyting", description="Koinlar va reyting"),
    BotCommand(command="profil", description="Profilim"),
    BotCommand(command="sovga", description="Sovg'alar va eng faollar"),
    BotCommand(command="chat", description="Sinf chati (ilovada)"),
    BotCommand(command="bekor", description="Amalni bekor qilish, menyuga qaytish"),
]

class AiHolat(StatesGroup):
    suhbat = State()
class QidirHolat(StatesGroup):
    matn = State()

MENU_MATNLAR = {"📚 Tayanch mavzular","📚 Fanlar","🤝 Darsdosh (savol-javob)","🤝 Savol-javob","📖 Kitoblar katalogi","📖 Kitoblar",
                "🪙 Mening koinlarim va reyting","🪙 Reyting","👤 Profilim","🤖 AI yordamchi","🎯 Test / Quiz","❌ Amalni bekor qilish",
                "🏠 Bosh sahifa","🎁 Sovg'a","💬 Chat"}


# --- V21: AI yozuvini o'quvchi tushunadigan ko'rinishga o'tkazish ---
def matn_tozala(t):
    if not isinstance(t,str): return t
    import re as _r
    for _ in range(6):
        yangi=_r.sub(r"\\d?frac\{([^{}]+)\}\{([^{}]+)\}", r"(\1)/(\2)", t)
        if yangi==t: break
        t=yangi
    t=_r.sub(r"\\sqrt\{([^{}]+)\}", r"√(\1)", t)
    t=_r.sub(r"\\sqrt\s*(\d+)", r"√\1", t)
    for a,b in [(r"\neq","≠"),(r"\ne","≠"),(r"\leq","≤"),(r"\le","≤"),(r"\geq","≥"),(r"\ge","≥"),
                (r"\cdot","·"),(r"\times","×"),(r"\div","÷"),(r"\pm","±"),(r"\infty","∞"),
                (r"\pi","π"),(r"\alpha","α"),(r"\beta","β"),(r"\approx","≈"),(r"\in","∈")]:
        t=t.replace(a,b)
    sup=str.maketrans("0123456789+-=()nx","⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁿˣ")
    t=_r.sub(r"\^\{([0-9+\-=()nx]+)\}", lambda m: m.group(1).translate(sup), t)
    t=_r.sub(r"\^([0-9nx])", lambda m: m.group(1).translate(sup), t)
    t=t.replace("$$","").replace("$","").replace("\\(","").replace("\\)","").replace("\\[","").replace("\\]","")
    t=_r.sub(r"\*\*(.+?)\*\*", r"\1", t)
    t=_r.sub(r"\\[a-zA-Z]+", "", t)
    return t.strip()

async def gemini_sora(prompt, max_token=2048):
    kalit = os.getenv("GEMINI_API_KEY", "")
    if not kalit: return None
    import aiohttp as _aio
    prompt += ("\nYOZUV QOIDASI: LaTeX va markdown ishlatma: \\frac, \\sqrt, $...$, ** belgilar bo'lmasin. "
               "Kasrni (surat)/(maxraj) deb, ildizni √(81) deb, darajani x² deb, ko'paytirishni · deb yoz. "
               "Savol boshidagi sonni hech qachon tushirib qoldirma, savol to'liq gap bo'lsin.")
    model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    try:
        async with _aio.ClientSession() as sess:
            async with sess.post(url, json={"contents":[{"role":"user","parts":[{"text":prompt}]}],
                                 "generationConfig":{"maxOutputTokens":max_token,"temperature":0.7}},
                                 headers={"x-goog-api-key":kalit},
                                 timeout=_aio.ClientTimeout(total=60)) as r:
                j = await r.json()
        return matn_tozala("".join(p.get("text","") for p in j["candidates"][0]["content"]["parts"]).strip())
    except Exception:
        return None

# --- oddiy buyruqlar: mavjud bo'limlarga ulash ---
@dp.message(Command("menu"))
async def cmd_menu(m: Message, state: FSMContext):
    await state.clear()
    await m.answer("Asosiy menyu 👇", reply_markup=menu())

@dp.message(F.text == "🏠 Bosh sahifa")
async def tugma_bosh(m: Message, state: FSMContext):
    await state.clear()
    await m.answer("🏠 Bosh sahifa ilovada: fanlar, mavzular, testlar va jonli o'yin shu yerda 👇", reply_markup=ilova_tugma())
    await m.answer("Yoki bot menyusidan tanlang:", reply_markup=menu())

@dp.message(F.text == "🎁 Sovg'a")
@dp.message(Command("sovga"))
async def tugma_sovga(m: Message):
    top=c.execute("SELECT name,sinf,harf,coins FROM users WHERE role='oquvchi' ORDER BY coins DESC, name LIMIT 3").fetchall()
    medallar=["🥇","🥈","🥉"]; sovgalar=["🎧 Quloqchin","📚 Kitob","✏️ Kanselyariya to'plami"]
    txt="🎁 <b>Sovg'alar</b>\nEng ko'p koin yig'gan 3 ta o'quvchi rag'batlantiriladi.\n\n"
    txt+="\n".join(f"{medallar[i]} {i+1}-o'rin: {sovgalar[i]}" + (f" — hozir {top[i]['name']} ({top[i]['coins']} koin)" if i<len(top) else "") for i in range(3))
    await m.answer(txt, parse_mode="HTML", reply_markup=ilova_tugma("🎁 Ilovada ko'rish"))

@dp.message(F.text == "💬 Chat")
@dp.message(Command("chat"))
async def tugma_chat(m: Message):
    await m.answer("💬 Sinf chati, jonli o'yin va e'lonlar ilovada 👇", reply_markup=ilova_tugma("💬 Chatni ochish"))

@dp.message(Command("yordam"))
async def cmd_yordam(m: Message):
    txt = "🤖 <b>Darsdosh buyruqlari</b>\n\n" + "\n".join(
        f"/{b.command} — {b.description}" for b in BUYRUQLAR)
    txt += "\n\n🎮 O'yinlar va AI test Mini App ichida: /start → Ilovani ochish"
    await m.answer(txt, parse_mode="HTML")

@dp.message(Command("mavzular"))
async def cmd_mavzular(m: Message): await tayanch(m)

@dp.message(Command("savol"))
async def cmd_savol(m: Message):
    await m.answer("Qaysi fandan savol berasiz?", reply_markup=fanlar_kb("savolfan"))

@dp.message(Command("savollar"))
async def cmd_savollar(m: Message): await darsdosh(m)

@dp.message(Command("kitoblar"))
async def cmd_kitoblar(m: Message): await kitoblar(m)

@dp.message(Command("kitob_qosh"))
async def cmd_kitob_qosh(m: Message, state: FSMContext):
    await state.set_state(Holat.kitob_nomi)
    await m.answer("Kitob nomini yozing:")

@dp.message(Command("reyting"))
async def cmd_reyting(m: Message): await koinlar(m)

@dp.message(Command("profil"))
async def cmd_profil(m: Message): await profil(m)

AMAL_NOMLARI = {
    "Holat:savol_fan": "savol berish", "Holat:savol": "savol yozish",
    "Holat:javob": "javob yozish", "Holat:kitob_nomi": "kitob qo'shish",
    "Holat:kitob_muallif": "kitob qo'shish", "Holat:sinf": "sinf tanlash",
    "AiHolat:suhbat": "AI suhbat", "QidirHolat:matn": "mavzu qidirish",
    "BotTestHolat:yechish": "test yechish",
    "DarslikState:havola": "darslik yuklash", "DarslikState:sinf": "darslik yuklash",
    "DarslikState:fan": "darslik yuklash", "AdminHolat:matn": "umumiy xabar",
}

@dp.message(Command("bekor"))
@dp.message(F.text == "❌ Amalni bekor qilish")
async def cmd_bekor(m: Message, state: FSMContext):
    holat = await state.get_state()
    await state.clear()
    if holat:
        nom = AMAL_NOMLARI.get(holat, "joriy amal")
        await m.answer(f"❌ {nom.capitalize()} bekor qilindi.\n"
                       "Saqlangan ma'lumotlaringiz joyida qoldi, faqat shu amal to'xtadi.",
                       reply_markup=menu())
    else:
        await m.answer("Hozir bajarilayotgan amal yo'q. Asosiy menyudasiz 👇",
                       reply_markup=menu())

@dp.message(Command("natijalar"))
async def cmd_natijalar(m: Message):
    rows = c.execute("SELECT fan,mavzu,togri,jami FROM results WHERE user_id=%s ORDER BY sana DESC LIMIT 10",
                     (m.from_user.id,)).fetchall()
    if not rows:
        await m.answer("Hali test ishlamadingiz. /test yoki /quiz dan boshlang 🎯"); return
    jami = sum(r["jami"] for r in rows); togri = sum(r["togri"] for r in rows)
    txt = "📈 <b>Natijalarim</b>\n\n" + "\n".join(
        f"• {r['fan']} · {r['mavzu']} — <b>{r['togri']}/{r['jami']}</b>" for r in rows)
    txt += f"\n\nO'rtacha: <b>{round(togri/jami*100) if jami else 0}%</b>"
    await m.answer(txt, parse_mode="HTML")

# --- AI botda (Mini App bilan bitta baza) ---
async def ai_bot_javob(uid, ism, matn, chat_id):
    bugun = c.execute("SELECT COUNT(*) soni FROM ai_messages WHERE user_id=%s AND role='user' AND sana::date=CURRENT_DATE",
                      (uid,)).fetchone()["soni"]
    if bugun >= 30:
        return "Bugungi AI limiti tugadi (30 savol). Ertaga yana yozing, suhbat saqlanib qoladi.", chat_id
    profil_q = c.execute("SELECT name,sinf,coins FROM users WHERE id=%s", (uid,)).fetchone() or {}
    if chat_id:
        bor = c.execute("SELECT id FROM ai_chats WHERE id=%s AND user_id=%s", (chat_id, uid)).fetchone()
        if not bor: chat_id = None
    if not chat_id:
        chat_id = c.execute("INSERT INTO ai_chats(user_id,title) VALUES(%s,%s) RETURNING id",
                            (uid, matn[:60])).fetchone()["id"]
    tarix = c.execute("SELECT role,text FROM ai_messages WHERE user_id=%s AND chat_id=%s ORDER BY id DESC LIMIT 20",
                      (uid, chat_id)).fetchall()
    suhbat = "\n".join(f"{'Oquvchi' if x['role']=='user' else 'AI'}: {x['text']}" for x in reversed(tarix))
    prompt = (f"Sen Darsdosh ilovasining AI yordamchisisan. O'quvchi: {profil_q.get('name', ism)}, "
              f"{profil_q.get('sinf','?')}-sinf, koini: {profil_q.get('coins',0)}.\n"
              "O'zbek tilida, sodda va do'stona javob ber. Uy vazifasini tayyor yechib berma: "
              "qadam-baqadam tushuntir. Javob qisqa va aniq bo'lsin.\n"
              + "\nANIQLIK MA'LUMOTI:\n" + ai_kontekst(uid) + "\n"
              + (f"\nOldingi suhbat:\n{suhbat}\n" if suhbat else "")
              + f"\nO'quvchi yozdi: {matn}")
    javob = await gemini_sora(prompt)
    if not javob:
        return "Kechirasiz, AI hozir javob bera olmadi. Birozdan keyin urinib ko'ring.", chat_id
    c.execute("INSERT INTO ai_messages(user_id,role,text,chat_id) VALUES(%s,'user',%s,%s)", (uid, matn, chat_id))
    c.execute("INSERT INTO ai_messages(user_id,role,text,chat_id) VALUES(%s,'ai',%s,%s)", (uid, javob, chat_id))
    return javob, chat_id

@dp.message(Command("ai"))
async def cmd_ai(m: Message, state: FSMContext):
    await state.set_state(AiHolat.suhbat)
    await state.update_data(chat_id=None)
    kb = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="🆕 Yangi suhbat", callback_data="ai_yangi"),
        InlineKeyboardButton(text="💬 Eskilari", callback_data="ai_royxat")]])
    await m.answer("🤖 AI yordamchi tayyor. Savolingizni yozing, shu yerda javob beraman.\n"
                   "Chiqish uchun /menu, yangi suhbat uchun /yangi.", reply_markup=kb)

@dp.message(Command("yangi"))
async def cmd_yangi(m: Message, state: FSMContext):
    await state.set_state(AiHolat.suhbat)
    await state.update_data(chat_id=None)
    await m.answer("🆕 Yangi suhbat boshlandi. Nima qiyin bo'layapti? Yozing 😊")

@dp.callback_query(F.data == "ai_yangi")
async def cb_ai_yangi(cb: CallbackQuery, state: FSMContext):
    await state.set_state(AiHolat.suhbat)
    await state.update_data(chat_id=None)
    await cb.message.answer("🆕 Yangi suhbat boshlandi. Yozing 😊"); await cb.answer()

async def suhbatlar_royxat(uid):
    rows = c.execute("SELECT id,title,TO_CHAR(sana,'DD.MM.YYYY') sana FROM ai_chats WHERE user_id=%s ORDER BY id DESC LIMIT 15",
                     (uid,)).fetchall()
    if not rows: return None
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"💬 {r['title'][:40]} · {r['sana']}", callback_data=f"ai_chat:{r['id']}")]
        for r in rows])

@dp.message(Command("suhbatlar"))
async def cmd_suhbatlar(m: Message):
    kb = await suhbatlar_royxat(m.from_user.id)
    if not kb:
        await m.answer("Hali suhbat yo'q. /ai deb boshlang 🤖"); return
    await m.answer("Qaysi suhbatni davom ettiramiz?", reply_markup=kb)

@dp.callback_query(F.data == "ai_royxat")
async def cb_ai_royxat(cb: CallbackQuery):
    kb = await suhbatlar_royxat(cb.from_user.id)
    await cb.message.answer("Qaysi suhbatni davom ettiramiz?" if kb else "Hali suhbat yo'q.",
                            reply_markup=kb)
    await cb.answer()

@dp.callback_query(F.data.startswith("ai_chat:"))
async def cb_ai_chat(cb: CallbackQuery, state: FSMContext):
    chat_id = int(cb.data.split(":")[1])
    rows = c.execute("SELECT role,text FROM ai_messages WHERE user_id=%s AND chat_id=%s ORDER BY id DESC LIMIT 6",
                     (cb.from_user.id, chat_id)).fetchall()
    await state.set_state(AiHolat.suhbat)
    await state.update_data(chat_id=chat_id)
    txt = "\n\n".join(("🧑 " if x["role"]=="user" else "🤖 ") + x["text"][:300] for x in reversed(rows))
    await cb.message.answer((txt + "\n\n" if txt else "") + "Davom eting, yozing 👇")
    await cb.answer()

@dp.message(AiHolat.suhbat, F.text, ~F.text.startswith("/"), ~F.text.in_(MENU_MATNLAR))
async def ai_bot_xabar(m: Message, state: FSMContext):
    data = await state.get_data()
    await bot.send_chat_action(m.chat.id, "typing")
    javob, chat_id = await ai_bot_javob(m.from_user.id, m.from_user.first_name, m.text.strip()[:1000],
                                        data.get("chat_id"))
    await state.update_data(chat_id=chat_id)
    await m.answer(javob[:4000])


@dp.message(F.text == "🤖 AI yordamchi")
async def tugma_ai(m: Message, state: FSMContext):
    await cmd_ai(m, state)

@dp.message(F.text == "🎯 Test / Quiz")
async def tugma_test(m: Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎯 Fan bo'yicha test", callback_data="tugma_test")],
        [InlineKeyboardButton(text="🎲 Aralash quiz (5 savol)", callback_data="tugma_quiz")],
        [InlineKeyboardButton(text="📈 Natijalarim", callback_data="tugma_natija")]])
    await m.answer("Qaysi birini ishlaymiz? 🎯\n\n🎮 O'yinlar va AI test ilova ichida: /start → Ilovani ochish",
                   reply_markup=kb)

@dp.callback_query(F.data == "tugma_test")
async def cb_tugma_test(cb: CallbackQuery):
    await cb.answer(); await cmd_test(cb.message)

@dp.callback_query(F.data == "tugma_quiz")
async def cb_tugma_quiz(cb: CallbackQuery, state: FSMContext):
    await cb.answer(); await cmd_quiz(cb.message, state)

@dp.callback_query(F.data == "tugma_natija")
async def cb_tugma_natija(cb: CallbackQuery):
    await cb.answer()
    rows = c.execute("SELECT fan,mavzu,togri,jami FROM results WHERE user_id=%s ORDER BY sana DESC LIMIT 10",
                     (cb.from_user.id,)).fetchall()
    if not rows:
        await cb.message.answer("Hali test ishlamadingiz. 🎯 tugmasidan boshlang"); return
    jami = sum(r["jami"] for r in rows); togri = sum(r["togri"] for r in rows)
    txt = "📈 <b>Natijalarim</b>\n\n" + "\n".join(
        f"• {r['fan']} · {r['mavzu']} — <b>{r['togri']}/{r['jami']}</b>" for r in rows)
    txt += f"\n\nO'rtacha: <b>{round(togri/jami*100) if jami else 0}%</b>"
    await cb.message.answer(txt, parse_mode="HTML")


# --- Admin (buyruqlar menyuda chiqmaydi) ---
class AdminHolat(StatesGroup):
    matn = State()
def adminmi(uid):
    return str(uid) == os.getenv("ADMIN_ID","").strip() and os.getenv("ADMIN_ID","").strip() != ""
@dp.message(Command("idim"))
async def cmd_idim(m: Message):
    await m.answer(f"Sizning ID: <code>{m.from_user.id}</code>", parse_mode="HTML")
@dp.message(Command("foydalanuvchilar"))
async def cmd_foydalanuvchilar(m: Message):
    if not adminmi(m.from_user.id): return
    rows=c.execute("SELECT name,role,viloyat,tuman,maktab,sinf,harf,coins FROM users ORDER BY coins DESC LIMIT 50").fetchall()
    jami=c.execute("SELECT COUNT(*) soni FROM users").fetchone()["soni"]
    txt=f"👥 Jami foydalanuvchi: {jami}\n\n" + "\n".join(
        f"{i+1}. {r['name']} · {r['tuman'] or '?'} {r['maktab'] or '?'}-maktab · {r['sinf'] or '?'}-{r['harf'] or ''} · 🪙{r['coins']}"
        for i,r in enumerate(rows))
    await m.answer(txt[:4000])
@dp.message(Command("xabar"))
async def cmd_xabar(m: Message, state: FSMContext):
    if not adminmi(m.from_user.id): return
    matn=(m.text or "").partition(" ")[2].strip()
    if not matn:
        await state.set_state(AdminHolat.matn)
        await m.answer("Hammaga yuboriladigan xabarni yozing. Bekor qilish: ❌ tugma"); return
    await xabar_yubor(m, matn)
@dp.message(AdminHolat.matn, F.text, ~F.text.startswith("/"), F.text != "❌ Amalni bekor qilish")
async def admin_matn(m: Message, state: FSMContext):
    await state.clear(); await xabar_yubor(m, m.text)
async def xabar_yubor(m: Message, matn):
    rows=c.execute("SELECT id FROM users").fetchall()
    yetdi=0
    for r in rows:
        try:
            await bot.send_message(r["id"], "📢 <b>Darsdosh</b>\n\n"+matn, parse_mode="HTML"); yetdi+=1
        except Exception: pass
        await asyncio.sleep(0.05)
    await m.answer(f"✅ Xabar {yetdi}/{len(rows)} foydalanuvchiga yetdi")

# --- darslikdan qidirish botda ---
async def qidir_natija(m, q):
    profil_q = c.execute("SELECT sinf FROM users WHERE id=%s", (m.from_user.id,)).fetchone() or {}
    rows = c.execute("""SELECT t.id,t.nom,t.bet,b.fan FROM topics t JOIN textbooks b ON b.id=t.book_id
                        WHERE b.sinf=%s ORDER BY t.bet LIMIT 200""",
                     (profil_q.get("sinf") or 11,)).fetchall()
    if q:
        sozlar = _norm(q).split()
        rows = [r for r in rows if all(s in _norm(r["nom"]) for s in sozlar)]
    rows = rows[:15]
    if not rows:
        await m.answer("Topilmadi 😔 Boshqa so'z bilan yozib ko'ring, masalan: /qidir hosila"); return
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"📕 {r['nom'][:45]} ({r['bet']}-bet)", callback_data=f"dars_mavzu:{r['id']}")]
        for r in rows])
    await m.answer("Topilgan mavzular:", reply_markup=kb)

@dp.message(Command("qidir"))
async def cmd_qidir(m: Message, state: FSMContext):
    q = m.text.split(maxsplit=1)[1].strip() if len(m.text.split(maxsplit=1)) > 1 else ""
    if q:
        await qidir_natija(m, q)
    else:
        await state.set_state(QidirHolat.matn)
        await m.answer("Qaysi mavzuni qidiramiz? Nomini yozing, masalan: hosila")

@dp.message(QidirHolat.matn, F.text, ~F.text.startswith("/"))
async def qidir_matn(m: Message, state: FSMContext):
    await state.clear()
    await qidir_natija(m, m.text.strip())

@dp.callback_query(F.data.startswith("dars_mavzu:"))
async def cb_dars_mavzu(cb: CallbackQuery):
    tid = int(cb.data.split(":")[1])
    t = c.execute("""SELECT t.nom,t.bet,t.matn,t.izoh,b.fan FROM topics t
                     JOIN textbooks b ON b.id=t.book_id WHERE t.id=%s""", (tid,)).fetchone()
    if not t:
        await cb.answer("Topilmadi"); return
    txt = f"📕 <b>{t['nom']}</b>\n{t['fan']} · {t['bet']}-bet\n\n"
    if t["izoh"]:
        try:
            iz = _json.loads(t["izoh"])
            txt += iz.get("qisqa","") + "\n\n" + "\n".join("• " + f for f in iz.get("faktlar",[]))
            if iz.get("misol"): txt += "\n\n✍️ " + iz["misol"]
        except Exception:
            txt += (t["matn"] or "")[:1500]
    else:
        txt += (t["matn"] or "Matn hali tayyorlanmagan, ilovada ochsangiz AI tayyorlab beradi.")[:1500]
    await cb.message.answer(txt[:4000], parse_mode="HTML")
    await cb.answer()

# --- test / quiz botda ---
TESTLAR = {"Matematika": [{"nom": "Hosila", "test": [{"savol": "(x^4)' nechaga teng?", "variantlar": ["4x^3", "x^3", "4x", "x^5"], "togri": 0, "izoh": "Daraja 4 oldinga tushadi, daraja 3 bo'ladi."}, {"savol": "(3x^2)' nechaga teng?", "variantlar": ["3x", "6x", "6x^2", "x"], "togri": 1, "izoh": "3·2=6, daraja 1 ga kamayadi: 6x."}, {"savol": "(10)' nechaga teng?", "variantlar": ["10", "1", "0", "x"], "togri": 2, "izoh": "O'zgarmas son o'zgarmaydi, tezligi 0."}]}, {"nom": "Integral", "test": [{"savol": "∫x^2 dx = ?", "variantlar": ["2x + C", "x^3/3 + C", "x^3 + C", "x/3 + C"], "togri": 1, "izoh": "Daraja 3 bo'ladi va 3 ga bo'linadi."}, {"savol": "∫7 dx = ?", "variantlar": ["7x + C", "7 + C", "x + C", "0"], "togri": 0, "izoh": "O'zgarmas son x ga ko'payadi."}, {"savol": "Nega +C yoziladi?", "variantlar": ["Bezash uchun", "Hosilada o'zgarmas yo'qolgani uchun", "Majburiy emas", "Xato"], "togri": 1, "izoh": "Har xil o'zgarmaslar bir xil hosila beradi."}]}, {"nom": "Logarifm", "test": [{"savol": "log_2(16) = ?", "variantlar": ["4", "8", "2", "16"], "togri": 0, "izoh": "2^4=16."}, {"savol": "log_5(25) = ?", "variantlar": ["5", "2", "25", "1"], "togri": 1, "izoh": "5^2=25."}, {"savol": "log_10(100) = ?", "variantlar": ["10", "100", "2", "1"], "togri": 2, "izoh": "10^2=100."}]}, {"nom": "Trigonometriya", "test": [{"savol": "sin 30° = ?", "variantlar": ["1/2", "1", "0", "√3/2"], "togri": 0, "izoh": "30 gradusda sinus yarmiga teng."}, {"savol": "sin^2x+cos^2x = ?", "variantlar": ["0", "2", "1", "x"], "togri": 2, "izoh": "Asosiy trigonometrik ayniyat."}, {"savol": "tg 45° = ?", "variantlar": ["0", "1", "1/2", "2"], "togri": 1, "izoh": "sin va cos teng bo'lgani uchun nisbat 1."}]}, {"nom": "Ehtimollik", "test": [{"savol": "Tanga tashlansa gerb ehtimoli?", "variantlar": ["1", "1/2", "1/4", "0"], "togri": 1, "izoh": "2 holatdan 1 tasi qulay."}, {"savol": "Kubikda 6 chiqish ehtimoli?", "variantlar": ["1/6", "1/2", "6", "1"], "togri": 0, "izoh": "6 holatdan 1 tasi."}, {"savol": "Ehtimollik 1,5 bo‘lishi mumkinmi?", "variantlar": ["Ha", "Yo'q"], "togri": 1, "izoh": "Ehtimollik 1 dan oshmaydi."}]}], "Ingliz tili": [{"nom": "Present Perfect", "test": [{"savol": "She ___ her homework already.", "variantlar": ["have done", "has done", "did do", "does"], "togri": 1, "izoh": "She bilan has ishlatiladi."}, {"savol": "I have ___ seen this film.", "variantlar": ["ever", "never", "yesterday", "ago"], "togri": 1, "izoh": "Inkor ma'noda never keladi."}, {"savol": "Present Perfect formulasi?", "variantlar": ["have/has + V3", "will + V1", "am + V-ing", "did + V1"], "togri": 0, "izoh": "have/has va fe'lning 3-shakli."}]}, {"nom": "Conditionals", "test": [{"savol": "If it rains tomorrow, we ___ at home.", "variantlar": ["will stay", "would stay", "stay yesterday", "stayed"], "togri": 0, "izoh": "Real shart: will ishlatiladi."}, {"savol": "If I ___ you, I would study more.", "variantlar": ["am", "were", "will be", "be"], "togri": 1, "izoh": "2-turda were ishlatiladi."}, {"savol": "If qismida qaysi ishlatilmaydi?", "variantlar": ["Present Simple", "Past Simple", "will"], "togri": 2, "izoh": "If dan keyin will qo'yilmaydi."}]}, {"nom": "Passive Voice", "test": [{"savol": "The letter ___ yesterday.", "variantlar": ["sent", "was sent", "sends", "send"], "togri": 1, "izoh": "O'tgan zamon passivi: was + V3."}, {"savol": "Passive formulasi?", "variantlar": ["be + V3", "have + V1", "will + be", "do + V3"], "togri": 0, "izoh": "be fe'li va 3-shakl."}, {"savol": "This book ___ by many students.", "variantlar": ["read", "is read", "reads", "reading"], "togri": 1, "izoh": "Hozirgi zamon passivi: is + V3."}]}, {"nom": "Reported Speech", "test": [{"savol": "He said: 'I am tired' → He said he ___ tired.", "variantlar": ["is", "was", "am", "be"], "togri": 1, "izoh": "Present Past ga aylanadi."}, {"savol": "'I will help' → He said he ___ help.", "variantlar": ["will", "would", "can", "shall"], "togri": 1, "izoh": "will would ga aylanadi."}, {"savol": "tomorrow reported speechda?", "variantlar": ["that day", "the next day", "yesterday", "today"], "togri": 1, "izoh": "Ertaga keyingi kunga aylanadi."}]}, {"nom": "Modal fe'llar", "test": [{"savol": "You look tired. You ___ rest.", "variantlar": ["should", "must to", "cans", "should to"], "togri": 0, "izoh": "Maslahat uchun should."}, {"savol": "He ___ speak English well.", "variantlar": ["cans", "can", "can to", "is can"], "togri": 1, "izoh": "can dan keyin s ham, to ham yo'q."}, {"savol": "Students ___ wear uniform. (qoida)", "variantlar": ["should to", "must", "can to", "mights"], "togri": 1, "izoh": "Majburiyat: must."}]}]}

class BotTestHolat(StatesGroup):
    yechish = State()

async def bot_test_boshla(m, state, fan, mavzu, savollar):
    await state.set_state(BotTestHolat.yechish)
    await state.update_data(fan=fan, mavzu=mavzu, savollar=savollar, idx=0, togri=0)
    await m.answer(f"🎯 {fan} · {mavzu}\n{len(savollar)} ta savol. Har to'g'ri javob +2 koin (birinchi marta).")
    await bot_test_savol(m, state)

async def bot_test_savol(m, state):
    d = await state.get_data()
    s = d["savollar"][d["idx"]]
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"{'ABCD'[i]}) {v}"[:60], callback_data=f"bt_javob:{i}")]
        for i, v in enumerate(s["variantlar"])])
    await m.answer(f"❓ {d['idx']+1}/{len(d['savollar'])}. {s['savol']}", reply_markup=kb)

@dp.message(Command("test"))
async def cmd_test(m: Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f, callback_data=f"bt_fan:{i}")] for i, f in enumerate(TESTLAR)])
    await m.answer("Qaysi fandan test ishlaysiz?", reply_markup=kb)

@dp.callback_query(F.data.startswith("bt_fan:"))
async def cb_bt_fan(cb: CallbackQuery):
    fan = list(TESTLAR)[int(cb.data.split(":")[1])]
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"{i+1}. {x['nom']}", callback_data=f"bt_mavzu:{fan}:{i}")]
        for i, x in enumerate(TESTLAR[fan])])
    await cb.message.answer(f"{fan} — mavzuni tanlang:", reply_markup=kb)
    await cb.answer()

@dp.callback_query(F.data.startswith("bt_mavzu:"))
async def cb_bt_mavzu(cb: CallbackQuery, state: FSMContext):
    _, fan, i = cb.data.split(":")
    x = TESTLAR[fan][int(i)]
    await cb.answer()
    await bot_test_boshla(cb.message, state, fan, x["nom"], x["test"])

@dp.message(Command("quiz"))
async def cmd_quiz(m: Message, state: FSMContext):
    hammasi = []
    for fan, mavzular_ in TESTLAR.items():
        for x in mavzular_:
            for s in x["test"]:
                hammasi.append({**s, "savol": f"[{fan}] " + s["savol"]})
    _random.shuffle(hammasi)
    import datetime as _dt
    await bot_test_boshla(m, state, "Quiz", _dt.date.today().isoformat(), hammasi[:5])

@dp.callback_query(F.data.startswith("bt_javob:"))
async def cb_bt_javob(cb: CallbackQuery, state: FSMContext):
    d = await state.get_data()
    if not d.get("savollar"):
        await cb.answer("Test tugagan, /test deb qayta boshlang"); return
    tan = int(cb.data.split(":")[1])
    s = d["savollar"][d["idx"]]
    togri = d["togri"] + (1 if tan == s["togri"] else 0)
    belgi = "✅ To'g'ri!" if tan == s["togri"] else f"❌ Xato. To'g'risi: {s['variantlar'][s['togri']]}"
    await cb.message.answer(f"{belgi}\n{s.get('izoh','')}")
    await cb.answer()
    if d["idx"] + 1 >= len(d["savollar"]):
        await state.clear()
        oldin = c.execute("SELECT id FROM results WHERE user_id=%s AND fan=%s AND mavzu=%s",
                          (cb.from_user.id, d["fan"], d["mavzu"])).fetchone()
        c.execute("INSERT INTO results(user_id,fan,mavzu,togri,jami) VALUES(%s,%s,%s,%s,%s)",
                  (cb.from_user.id, d["fan"], d["mavzu"], togri, len(d["savollar"])))
        koin = 0 if oldin else togri * 2
        koin=0
        foiz = round(togri / len(d["savollar"]) * 100)
        await cb.message.answer(
            f"🏁 Yakun: {togri}/{len(d['savollar'])} · {foiz}%\n"
            + (f"🪙 +{koin} koin oldingiz!" if koin else "Bu mavzu uchun koin avval olingan, lekin mashq foydali!")
            + "\nYana: /test · /quiz · /natijalar", reply_markup=menu())
    else:
        await state.update_data(idx=d["idx"] + 1, togri=togri)
        await bot_test_savol(cb.message, state)

# --- o'qituvchi va kutubxonachi panellari botda ---
@dp.message(Command("oqituvchi"))
async def cmd_oqituvchi(m: Message):
    u = c.execute("SELECT sinf,role FROM users WHERE id=%s", (m.from_user.id,)).fetchone()
    if not u or u["role"] != "oqituvchi":
        await m.answer("Bu bo'lim o'qituvchilar uchun. Rol ilovada tanlanadi."); return
    mavzular_ = c.execute("""SELECT r.fan,r.mavzu,COUNT(*) soni,
        ROUND(100.0*SUM(r.togri)/NULLIF(SUM(r.jami),0)) foiz
        FROM results r JOIN users us ON us.id=r.user_id WHERE us.sinf=%s
        GROUP BY r.fan,r.mavzu ORDER BY foiz ASC LIMIT 10""", (u["sinf"],)).fetchall()
    oquvchilar = c.execute("""SELECT us.name,ROUND(100.0*SUM(r.togri)/NULLIF(SUM(r.jami),0)) foiz
        FROM results r JOIN users us ON us.id=r.user_id WHERE us.sinf=%s
        GROUP BY us.name ORDER BY foiz ASC LIMIT 10""", (u["sinf"],)).fetchall()
    txt = f"👩‍🏫 <b>O'qituvchi paneli</b> · {u['sinf']}-sinf\n\n📊 <b>Eng qiyin mavzular</b>\n"
    txt += "\n".join(f"• {x['fan']} · {x['mavzu']} — {int(x['foiz'] or 0)}% ({x['soni']} urinish)"
                     for x in mavzular_) or "Hali ma'lumot yo'q."
    txt += "\n\n🧑‍🎓 <b>E'tibor kerak o'quvchilar</b>\n"
    txt += "\n".join(f"• {x['name']} — {int(x['foiz'] or 0)}%" for x in oquvchilar) or "Hali ma'lumot yo'q."
    await m.answer(txt, parse_mode="HTML")

@dp.message(Command("kutubxona"))
async def cmd_kutubxona(m: Message):
    u = c.execute("SELECT role FROM users WHERE id=%s", (m.from_user.id,)).fetchone()
    if not u or u["role"] != "kutubxonachi":
        await m.answer("Bu bo'lim kutubxonachi uchun. Rol ilovada tanlanadi."); return
    rows = c.execute("""SELECT b.id,b.title,b.author,b.status,us.name egasi FROM books b
        LEFT JOIN users us ON us.id=b.user_id
        WHERE b.status IN ('tekshiruvda','yolda','kutubxonada','berildi') ORDER BY b.id DESC LIMIT 20""").fetchall()
    if not rows:
        await m.answer("📚 Kutubxonada hozir ish yo'q."); return
    amallar = {"tekshiruvda":[("✅ Tasdiqlash","tasdiq"),("❌ Rad etish","rad")],
               "yolda":[("📚 Qabul qildim","qabul")],
               "kutubxonada":[("🤲 Topshirdim","topshir")],
               "berildi":[("↩️ Qaytarildi","qaytar")]}
    for b in rows:
        kb = InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text=t, callback_data=f"bk_amal:{b['id']}:{a}")
            for t, a in amallar.get(b["status"], [])]])
        await m.answer(f"📖 {b['title']} — {b['author']}\nEgasi: {b['egasi']} · Holat: {b['status']}",
                       reply_markup=kb)

@dp.callback_query(F.data.startswith("bk_amal:"))
async def cb_bk_amal(cb: CallbackQuery):
    _, bid, amal = cb.data.split(":")
    b = c.execute("SELECT * FROM books WHERE id=%s", (int(bid),)).fetchone()
    if not b:
        await cb.answer("Kitob topilmadi"); return
    xabar = qabul = None
    if amal == "tasdiq" and b["status"] == "tekshiruvda":
        c.execute("UPDATE books SET status='mavjud',holat_sana=NOW() WHERE id=%s", (b["id"],))
        xabar, qabul = f"✅ '{b['title']}' kitobingiz tasdiqlandi, katalogda chiqdi 📚", b["user_id"]
    elif amal == "rad" and b["status"] == "tekshiruvda":
        c.execute("DELETE FROM books WHERE id=%s", (b["id"],))
        xabar, qabul = f"❌ '{b['title']}' kitobi tasdiqlanmadi.", b["user_id"]
    elif amal == "qabul" and b["status"] == "yolda":
        c.execute("UPDATE books SET status='kutubxonada',holat_sana=NOW() WHERE id=%s", (b["id"],))
        xabar, qabul = f"📚 '{b['title']}' kutubxonaga keldi! Borib olishingiz mumkin.", b["requested_by"]
    elif amal == "topshir" and b["status"] == "kutubxonada":
        await kitob_topshirildi(b); xabar = qabul = None
    elif amal == "qaytar" and b["status"] == "berildi":
        c.execute("UPDATE books SET status='mavjud',requested_by=NULL,holat_sana=NOW() WHERE id=%s", (b["id"],))
        xabar, qabul = f"↩️ '{b['title']}' kitobingiz qaytarildi.", b["user_id"]
    else:
        await cb.answer("Holat o'zgarib ketgan, /kutubxona deb yangilang"); return
    if qabul:
        try: await bot.send_message(qabul, xabar)
        except Exception: pass
    await cb.message.answer("Bajarildi ✅")
    await cb.answer()

# --- Mini App: AI test (O'yinlar bo'limi uchun) ---
async def api_ai_test(request):
    data = await request.json(); u = tg_user(data.get("initData", ""))
    if not u: return web.json_response({"xato": "Avval bot orqali kiring."})
    fan = str(data.get("fan", "Matematika"))[:40]
    mavzu = str(data.get("mavzu", "")).strip()[:80] or "umumiy takrorlash"
    daraja = str(data.get("daraja", "O'rta"))[:20]
    oyin = str(data.get("oyin", "Oddiy test"))[:40]
    soni = max(3, min(10, int(data.get("soni", 5) or 5)))
    bugun = c.execute("SELECT COUNT(*) soni FROM ai_test_log WHERE user_id=%s AND sana::date=CURRENT_DATE",
                      (u["id"],)).fetchone()["soni"]
    if bugun >= 30 and not adminmi(u["id"]):
        return web.json_response({"xato": "Bugungi AI test limiti tugadi (30 ta). Ertaga yana o'ynaymiz 🎮"})
    profil_q = c.execute("SELECT sinf FROM users WHERE id=%s", (u["id"],)).fetchone() or {}
    sinf = profil_q.get("sinf") or 11
    prompt = (f"Sen {sinf}-sinf o'quvchisi uchun {fan} fanidan '{mavzu}' mavzusida test tuzasan.\n"
              f"Daraja: {daraja} (Oson = eng sodda, O'rta = maktab darajasi, Qiyin = chuqurlashtirilgan, "
              f"Olimpiada = olimpiada uslubida).\n"
              f"O'yin turi: {oyin}. Savollar shu o'yin uslubiga mos bo'lsin.\n"
              f"Aniq {soni} ta savol tuz. Har savolda 4 ta variant, faqat bittasi to'g'ri. "
              "Variantlar bir-biriga yaqin, chalg'ituvchi bo'lsin. To'g'ri javob har safar har xil o'rinda bo'lsin.\n"
              "FAQAT JSON ro'yxat qaytar, boshqa matn yozma:\n"
              '[{"savol":"...","variantlar":["a","b","c","d"],"togri":0,"izoh":"nega to\'g\'ri, 1 gap"}]\n'
              "O'zbek tilida yoz.")
    javob = await gemini_sora(prompt, max_token=4096)
    if not javob:
        return web.json_response({"xato": "AI hozir test tuza olmadi. Birozdan keyin urinib ko'ring."})
    javob = javob.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
    try:
        savollar = _json.loads(javob)
        savollar = [s for s in savollar if s.get("savol") and len(s.get("variantlar", [])) == 4
                    and isinstance(s.get("togri"), int) and 0 <= s["togri"] < 4][:soni]
    except Exception:
        savollar = []
    if len(savollar) < 3:
        return web.json_response({"xato": "Test tuzilmadi, mavzuni aniqroq yozib qayta urining."})
    c.execute("INSERT INTO ai_test_log(user_id) VALUES(%s)", (u["id"],))
    return web.json_response({"savollar": savollar})

# --- Mini App'ga O'yinlar bo'limini ulash (HTML o'zgartirilmaydi, ustiga qo'shiladi) ---
OYIN_JS = r"""
let oyinTanlov={fan:'Matematika',daraja:"O'rta",soni:5,oyin:'Tezkor hisob'};
const OYINLAR={
 'Matematika':['⚡ Tezkor hisob','🧩 Mantiqiy masala','🎯 Aniqlik','🔢 Ketma-ketlik'],
 'Ingliz tili':["🔤 So'z o'yini",'📝 Grammatika','💬 Gap tuzish','🔀 Tarjima'],
 'Fizika':['🧮 Formula o\'yini','🌍 Hayotiy misol','⚖️ Birliklar'],
 'Kimyo':['🧪 Elementlar','⚗️ Reaksiyalar','🔬 Formulalar'],
 'Tarix':['🏛️ Sanalar','👑 Shaxslar','🗺️ Voqealar'],
 'Biologiya':['🌿 Atamalar','🧬 Jarayonlar','🐾 Jonivorlar']};
function oyinlar(){
  document.getElementById('nav').classList.remove('hide');
  if(!OYINLAR[oyinTanlov.fan].includes(oyinTanlov.oyin))oyinTanlov.oyin=OYINLAR[oyinTanlov.fan][0];
  const tugma=(qiymat,matn,maydon)=>`<button class="btn alt ${oyinTanlov[maydon]==qiymat?'sel':''}" onclick="oyinTanlov.${maydon}='${qiymat}';oyinlar()">${matn}</button>`;
  E.innerHTML=`<h2>O'yinlar</h2><p class="sub">Fan, mavzu va darajani tanlang — testni AI tuzib beradi.</p>
  <div class="card"><b>Fan</b><div class="row">${Object.keys(OYINLAR).map(f=>tugma(f,f,'fan')).join('')}</div></div>
  <div class="card"><b>O'yin turi</b><div class="row">${OYINLAR[oyinTanlov.fan].map(o=>tugma(o,o,'oyin')).join('')}</div></div>
  <div class="card"><b>Mavzu</b><input id="oyinmavzu" placeholder="Masalan: kasrlar, Present Simple..." value="${esc(oyinTanlov.mavzu||'')}">
  <p class="sub">Bo'sh qoldirsangiz, umumiy takrorlash bo'ladi.</p></div>
  <div class="card"><b>Daraja</b><div class="row">${['Oson',"O'rta",'Qiyin','Olimpiada'].map(d=>tugma(d,d,'daraja')).join('')}</div></div>
  <div class="card"><b>Savollar soni</b><div class="row">${[5,10].map(n=>`<button class="btn alt ${oyinTanlov.soni==n?'sel':''}" onclick="oyinTanlov.soni=${n};oyinlar()">${n} ta</button>`).join('')}</div></div>
  <button class="btn" id="oyinbtn" onclick="oyinBoshla()">🚀 AI test tuzsin</button>
  <div id="oyinjoy"></div>`;
  window.scrollTo(0,0);
}
async function oyinBoshla(){
  const inp=document.getElementById('oyinmavzu');
  if(inp)oyinTanlov.mavzu=inp.value.trim();
  const joy=document.getElementById('oyinjoy')||E;
  joy.innerHTML='<div class="card"><p class="sub">🤖 AI test tuzayapti, biroz kuting...</p></div>';
  const r=await api('/api/ai_test',{fan:oyinTanlov.fan,mavzu:oyinTanlov.mavzu||'',
    daraja:oyinTanlov.daraja,oyin:oyinTanlov.oyin,soni:oyinTanlov.soni});
  if(!r.savollar){joy.innerHTML=`<div class="card"><p>${esc(r.xato||'Xato chiqdi, qayta urining.')}</p></div>`;return;}
  const mavzuNom='AI: '+(oyinTanlov.mavzu||'umumiy')+' ('+oyinTanlov.daraja+')';
  testHolat={javob:0,togri:0,fan:oyinTanlov.fan,mavzu:mavzuNom,jami:r.savollar.length};
  E.innerHTML=`<h2>${esc(oyinTanlov.oyin)}</h2>
  <p class="sub">${esc(oyinTanlov.fan)} · ${esc(oyinTanlov.mavzu||'umumiy takrorlash')} · ${esc(oyinTanlov.daraja)} daraja</p>`
   +r.savollar.map((t,ti)=>`<div class="card"><b>${ti+1}. ${esc(t.savol)}</b>`
     +t.variantlar.map((v,vi)=>`<button class="btn alt opt" onclick="javob(this,${vi},${t.togri},'${esc(t.izoh||'').replace(/'/g,'')}')">${esc(v)}</button>`).join('')
     +`<p class="sub izoh"></p></div>`).join('')
   +`<div id="yakun"></div>
     <div class="card"><b>Keyingi test qanday bo'lsin?</b><div class="row">
     <button class="btn alt" onclick="oyinDaraja(-1)">😌 Osonroq</button>
     <button class="btn alt" onclick="oyinDaraja(0)">🔁 Shu daraja</button>
     <button class="btn alt" onclick="oyinDaraja(1)">🔥 Qiyinroq</button></div></div>
     <button class="btn alt" onclick="oyinlar()">← O'yinlarga qaytish</button>`;
  window.scrollTo(0,0);
}
function oyinDaraja(qadam){
  const darajalar=['Oson',"O'rta",'Qiyin','Olimpiada'];
  let i=darajalar.indexOf(oyinTanlov.daraja)+qadam;
  i=Math.max(0,Math.min(darajalar.length-1,i));
  oyinTanlov.daraja=darajalar[i];
  oyinlar(); oyinBoshla();
}

// --- Dizayn: chip tugmalar, loading ---
(function(){
 const s=document.createElement('style');
 s.textContent=`
 .row{flex-wrap:wrap;gap:8px}
 .row .btn{flex:0 1 auto;width:auto;min-width:0;padding:11px 18px;border-radius:999px;font-size:15px;margin:0}
 .btn{border-radius:16px}
 .btn.sel{background:#24307A;color:#fff;box-shadow:0 6px 16px rgba(36,48,122,.3)}
 .card{box-shadow:0 2px 10px rgba(36,48,122,.06);border:1px solid #ECEEF8}
 select{width:100%;padding:15px;border:2px solid #E3E6F5;border-radius:16px;font-size:16px;margin:6px 0;background:#fff;outline:none}
 .yuklanmoqda{position:relative;pointer-events:none;opacity:.75}
 .yuklanmoqda::after{content:'';display:inline-block;width:15px;height:15px;margin-left:9px;vertical-align:-2px;
   border:2.5px solid rgba(128,140,200,.35);border-top-color:currentColor;border-radius:50%;animation:aylanish .7s linear infinite}
 @keyframes aylanish{to{transform:rotate(360deg)}}
 #yukchiziq{position:fixed;top:0;left:0;height:3px;width:0;background:linear-gradient(90deg,#5B6CFF,#F2C94C);
   z-index:99;transition:width .25s ease,opacity .3s;opacity:0}
 .reytingqator{display:flex;align-items:center;gap:10px;padding:10px 4px;border-bottom:1px solid #F0F1F8}
 .reytingqator:last-child{border-bottom:0}
 .orin{width:30px;height:30px;border-radius:50%;background:#EEF0FA;color:#24307A;font-weight:800;
   display:flex;align-items:center;justify-content:center;font-size:14px;flex:none}
 .reytingqator.meniki{background:#FFF7DE;border-radius:14px;padding-left:8px;padding-right:8px}`;
 document.head.appendChild(s);
 const ch=document.createElement('div'); ch.id='yukchiziq'; document.body.appendChild(ch);
 let yukSoni=0;
 window.yukBoshla=function(){yukSoni++;ch.style.opacity=1;ch.style.width='72%';};
 window.yukTugat=function(){yukSoni=Math.max(0,yukSoni-1);
   if(!yukSoni){ch.style.width='100%';setTimeout(()=>{ch.style.opacity=0;ch.style.width='0';},260);}};
 document.addEventListener('click',e=>{
   const b=e.target.closest('button'); if(!b||b.disabled)return;
   b.classList.add('yuklanmoqda');
   setTimeout(()=>b.classList.remove('yuklanmoqda'),1100);
 },true);
 const eskiApi=api;
 api=async function(yol,body){yukBoshla();try{return await eskiApi(yol,body);}finally{yukTugat();}};
})();
// --- Ro'yxatdan o'tish ---
const VILOYATLAR=["Toshkent shahri","Toshkent viloyati","Andijon","Buxoro","Farg'ona","Jizzax","Xorazm",
 "Namangan","Navoiy","Qashqadaryo","Qoraqalpog'iston","Samarqand","Sirdaryo","Surxondaryo"];
async function boshlanish(){
  const m=await api('/api/me',{});
  if(m&&m.sinf&&m.maktab&&m.tuman){ME={...ME,...m};bosh();}
  else{if(m)ME={...ME,...m};salom();}
}
function salom(){
  document.getElementById('nav').classList.add('hide');
  tanlov={role:ME.role||'oquvchi',sinf:ME.sinf||9,harf:ME.harf||'A',viloyat:ME.viloyat||VILOYATLAR[0]};
  E.innerHTML=`<h1>DARSDOSH</h1><p class="sub">Assalomu alaykum! Bir marta ma'lumotingizni kiriting,
  shunda savollar, kitoblar va reyting faqat maktabingizdagilarga ko'rinadi.</p>
  <div class="card"><b>Ism familiya</b>
  <input id="rism" placeholder="Masalan: Isomiddinov Qudratillo" value="${esc(ME.name&&ME.maktab?ME.name:'')}">
  <b>Kimligingiz</b><div class="row" id="rol"></div></div>
  <div class="card"><b>Viloyat</b>
  <select id="rviloyat">${VILOYATLAR.map(v=>`<option ${v==tanlov.viloyat?'selected':''}>${v}</option>`).join('')}</select>
  <b>Tuman / shahar</b><input id="rtuman" placeholder="Masalan: Yunusobod" value="${esc(ME.tuman||'')}">
  <b>Maktab raqami</b><input id="rmaktab" type="number" inputmode="numeric" placeholder="Masalan: 12" value="${ME.maktab||''}"></div>
  <div class="card"><b>Sinf</b><div class="row" id="sinf"></div>
  <b style="display:block;margin-top:14px">Sinf harfi</b><div class="row" id="harf"></div></div>
  <button class="btn" onclick="boshlash()">Boshlash</button>`;
  chiz();
}
function chiz(){
  document.getElementById('rol').innerHTML=[["oquvchi","O'quvchi"],["oqituvchi","O'qituvchi"],["kutubxonachi","Kutubxonachi"]]
    .map(([v,t])=>`<button class="btn alt ${tanlov.role==v?'sel':''}" onclick="tanlov.role='${v}';chiz()">${t}</button>`).join('');
  document.getElementById('sinf').innerHTML=[5,6,7,8,9,10,11]
    .map(s=>`<button class="btn alt ${tanlov.sinf==s?'sel':''}" onclick="tanlov.sinf=${s};chiz()">${s}</button>`).join('');
  document.getElementById('harf').innerHTML=['A','B','V','G','D','E']
    .map(h=>`<button class="btn alt ${tanlov.harf==h?'sel':''}" onclick="tanlov.harf='${h}';chiz()">${h}</button>`).join('');
}
async function boshlash(){
  const ism=document.getElementById('rism').value.trim();
  const tuman=document.getElementById('rtuman').value.trim();
  const maktab=document.getElementById('rmaktab').value.trim();
  const viloyat=document.getElementById('rviloyat').value;
  if(ism.split(' ').length<2){alert('Ism va familiyangizni yozing');return;}
  if(!tuman){alert('Tuman/shaharni yozing');return;}
  if(!maktab){alert('Maktab raqamini yozing');return;}
  const yangi={...tanlov,ism:ism,viloyat:viloyat,tuman:tuman,maktab:maktab,name:ism};
  await api('/api/profile',yangi);
  ME={...ME,...yangi,maktab:parseInt(maktab)};
  bosh();
}
// --- Profil va reyting yorliqlari ---
let reytingDaraja='maktab';
function profil(){
  document.getElementById('nav').classList.remove('hide');
  const rol=ME.role=='oqituvchi'?"O'qituvchi":ME.role=='kutubxonachi'?'Kutubxonachi':"O'quvchi";
  E.innerHTML=`<h2>Profilim</h2><div class="card">
  <p style="font-size:19px;margin:4px 0"><b>${esc(ME.name||'')}</b></p>
  <p class="sub">${rol} · ${esc(ME.tuman||'')} · ${ME.maktab||'?'}-maktab${ME.role=='oquvchi'?' · '+(ME.sinf||'?')+'-'+esc(ME.harf||''):''}</p>
  <p class="coin" style="font-size:18px">${ME.coins||0} koin</p></div>
  <div class="tabs">${[['sinf','Sinfim'],['maktab','Maktabim'],['hudud','Hudud'],['viloyat','Viloyat'],['umumiy','Umumiy']]
    .map(([v,t])=>`<button class="${reytingDaraja==v?'on':''}" onclick="reytingDaraja='${v}';profil()">${t}</button>`).join('')}</div>
  <div class="card" id="reyting"><p class="sub">Reyting yuklanmoqda...</p></div>
  <button class="btn alt" onclick="salom()">Ma'lumotlarni o'zgartirish</button>`;
  reyting();
}
async function reyting(){
  const r=await api('/api/reyting',{daraja:reytingDaraja});
  const el=document.getElementById('reyting'); if(!el)return;
  const sarlavha={sinf:ME.sinf+'-'+(ME.harf||'')+' sinf reytingi',maktab:(ME.maktab||'')+'-maktab reytingi',
    hudud:(ME.tuman||'Hudud')+' reytingi',viloyat:(ME.viloyat||'Viloyat')+' reytingi',umumiy:'Umumiy reyting — barcha o\'quvchilar'}[reytingDaraja];
  el.innerHTML='<b>'+esc(sarlavha)+'</b>'
    +((r.royxat||[]).map((x,i)=>`<div class="reytingqator ${x.meniki?'meniki':''}">
      <span class="orin">${i+1}</span><span style="flex:1"><b>${esc(x.name)}</b>
      <br><span class="sub">${x.maktab||'?'} -maktab · ${x.sinf||'?'}-${esc(x.harf||'')}</span></span>
      <span class="coin">${x.coins}</span></div>`).join('')||'<p class="sub">Hali hech kim yo\'q</p>')
    +`<p class="sub" style="margin-top:10px">Sizning o'rningiz: <b>${r.orin||'-'}</b></p>`;
}

// --- Tuman ro'yxatdan tanlanadi ---
const TUMANLAR={
"Toshkent shahri":["Bektemir","Mirzo Ulug'bek","Mirobod","Olmazor","Sergeli","Shayxontohur","Uchtepa","Chilonzor","Yunusobod","Yakkasaroy","Yangihayot","Yashnobod"],
"Toshkent viloyati":["Angren shahri","Bekobod shahri","Nurafshon shahri","Olmaliq shahri","Ohangaron shahri","Chirchiq shahri","Yangiyo'l shahri","Bekobod tumani","Bo'ka","Bo'stonliq","Zangiota","Ohangaron tumani","Oqqo'rg'on","Parkent","Piskent","Quyi Chirchiq","O'rta Chirchiq","Chinoz","Yangiyo'l tumani","Yuqori Chirchiq","Qibray","Toshkent tumani"],
"Andijon":["Andijon shahri","Xonobod shahri","Andijon tumani","Asaka","Baliqchi","Bo'ston","Buloqboshi","Izboskan","Jalaquduq","Marhamat","Oltinko'l","Paxtaobod","Qo'rg'ontepa","Shahrixon","Ulug'nor","Xo'jaobod"],
"Buxoro":["Buxoro shahri","Kogon shahri","Buxoro tumani","Vobkent","G'ijduvon","Jondor","Kogon tumani","Olot","Peshku","Romitan","Shofirkon","Qorako'l","Qorovulbozor"],
"Farg'ona":["Farg'ona shahri","Marg'ilon shahri","Quvasoy shahri","Qo'qon shahri","Beshariq","Bog'dod","Buvayda","Dang'ara","Yozyovon","Oltiariq","Quva","Rishton","So'x","Toshloq","Uchko'prik","O'zbekiston","Furqat","Qo'shtepa"],
"Jizzax":["Jizzax shahri","Arnasoy","Baxmal","G'allaorol","Do'stlik","Zarbdor","Zafarobod","Mirzacho'l","Paxtakor","Yangiobod","Forish","Sharof Rashidov","Zomin"],
"Xorazm":["Urganch shahri","Xiva shahri","Bog'ot","Gurlan","Qo'shko'pir","Shovot","Xiva tumani","Xonqa","Hazorasp","Yangiariq","Yangibozor","Tuproqqal'a","Urganch tumani"],
"Namangan":["Namangan shahri","Kosonsoy","Mingbuloq","Namangan tumani","Norin","Pop","To'raqo'rg'on","Uychi","Uchqo'rg'on","Chortoq","Chust","Yangiqo'rg'on","Davlatobod","Yangi Namangan"],
"Navoiy":["Navoiy shahri","Zarafshon shahri","G'ozg'on shahri","Karmana","Konimex","Navbahor","Nurota","Tomdi","Uchquduq","Xatirchi","Qiziltepa"],
"Qashqadaryo":["Qarshi shahri","Shahrisabz shahri","G'uzor","Dehqonobod","Qamashi","Qarshi tumani","Kasbi","Kitob","Koson","Ko'kdala","Mirishkor","Muborak","Nishon","Chiroqchi","Shahrisabz tumani","Yakkabog'"],
"Qoraqalpog'iston":["Nukus shahri","Amudaryo","Beruniy","Bo'zatov","Kegeyli","Qonliko'l","Qorao'zak","Qo'ng'irot","Mo'ynoq","Nukus tumani","Taxiatosh","Taxtako'pir","To'rtko'l","Xo'jayli","Chimboy","Sho'manoy","Ellikqal'a"],
"Samarqand":["Samarqand shahri","Kattaqo'rg'on shahri","Bulung'ur","Jomboy","Ishtixon","Kattaqo'rg'on tumani","Narpay","Nurobod","Oqdaryo","Payariq","Pastdarg'om","Paxtachi","Samarqand tumani","Toyloq","Urgut","Qo'shrabot"],
"Sirdaryo":["Guliston shahri","Shirin shahri","Yangiyer shahri","Boyovut","Guliston tumani","Mirzaobod","Oqoltin","Sayxunobod","Sardoba","Sirdaryo tumani","Xovos"],
"Surxondaryo":["Termiz shahri","Angor","Bandixon","Boysun","Denov","Jarqo'rg'on","Qiziriq","Qumqo'rg'on","Muzrabot","Oltinsoy","Sariosiyo","Termiz tumani","Uzun","Sherobod","Sho'rchi"]
};
async function boshlanish(){
  const m=await api('/api/me',{});
  if(m)ME={...ME,...m};
  const tumanlar=TUMANLAR[ME.viloyat]||[];
  if(m&&m.sinf&&m.maktab&&tumanlar.includes(m.tuman))bosh();else salom();
}
function salom(){
  document.getElementById('nav').classList.add('hide');
  tanlov={role:ME.role||'oquvchi',sinf:ME.sinf||9,harf:ME.harf||'A',viloyat:ME.viloyat||VILOYATLAR[0]};
  E.innerHTML=`<h1>DARSDOSH</h1><p class="sub">Assalomu alaykum! Bir marta ma'lumotingizni kiriting,
  shunda savollar, kitoblar va reyting faqat maktabingizdagilarga ko'rinadi.</p>
  <div class="card"><b>Ism familiya</b>
  <input id="rism" placeholder="Masalan: Isomiddinov Qudratillo" value="${esc(ME.name&&ME.maktab?ME.name:'')}">
  <b>Kimligingiz</b><div class="row" id="rol"></div></div>
  <div class="card"><b>Viloyat</b>
  <select id="rviloyat" onchange="tumanYangila()">${VILOYATLAR.map(v=>`<option ${v==tanlov.viloyat?'selected':''}>${v}</option>`).join('')}</select>
  <b>Tuman / shahar</b><select id="rtuman"></select>
  <b>Maktab raqami</b><input id="rmaktab" type="number" inputmode="numeric" placeholder="Masalan: 12" value="${ME.maktab||''}"></div>
  <div class="card"><b>Sinf</b><div class="row" id="sinf"></div>
  <b style="display:block;margin-top:14px">Sinf harfi</b><div class="row" id="harf"></div></div>
  <button class="btn" onclick="boshlash()">Boshlash</button>`;
  chiz(); tumanYangila();
}
function tumanYangila(){
  const v=document.getElementById('rviloyat').value;
  const el=document.getElementById('rtuman');
  el.innerHTML=(TUMANLAR[v]||[]).map(t=>`<option ${t==ME.tuman?'selected':''}>${t}</option>`).join('');
}

// --- Savol-javob: shikoyat, tekshiruvda holati, chat va o'yin kirishi ---
async function savollar(){
  document.getElementById('nav').classList.remove('hide');
  E.innerHTML=`<h2>Savol-javob</h2>
  <div class="row" style="margin-bottom:12px">
   <button class="btn alt" onclick="sinfChat()">Sinf chati</button>
   <button class="btn alt" onclick="jonliOyin()">Jonli o'yin</button></div>
  <div class="card"><b>Savol berish</b>
  <input id="sfan" placeholder="Fan (masalan: Fizika)">
  <input id="smatn" placeholder="Savolingizni to'liq yozing">
  <button class="btn" onclick="savolBer()">Yuborish</button>
  <p class="sub">Javob bergan odam koinni siz "Foydali" deb belgilasangiz oladi.</p></div>
  <div id="savolroyxat"><p class="sub">Yuklanmoqda...</p></div>`;
  const r=await api('/api/savollar',{});
  const el=document.getElementById('savolroyxat'); if(!el)return;
  el.innerHTML=(r.royxat&&r.royxat.length)?r.royxat.map(q=>`<div class="card">
    <b>[${esc(q.fan)}]</b> ${esc(q.text)}
    ${q.status=='yechildi'?'<span class="badge">yechim topildi</span>':''}
    ${q.status=='tekshiruvda'?'<span class="badge" style="background:#F5C6C6">Tekshiruvda</span>':''}
    <p class="sub">${esc(q.muallif||'')}</p>
    ${(q.javoblar||[]).map(a=>`<div style="background:#FAF7F0;border-radius:12px;padding:10px;margin:6px 0">
      ${a.foydali?'⭐ ':''}${esc(a.text)}<p class="sub">${esc(a.muallif||'')}</p>
      ${q.meniki&&!a.foydali&&q.status!='yechildi'?`<button class="btn alt" onclick="foydali(${a.id})">Foydali deb belgilash</button>`:''}
    </div>`).join('')}
    ${q.status=='tekshiruvda'?'<p class="sub">Bu savol tekshirilmoqda, javob berish vaqtincha yopiq.</p>'
      :(!q.meniki&&q.status!='yechildi'?`<input id="javob${q.id}" placeholder="Javobingiz (kamida 15 harf)">
        <button class="btn alt" onclick="javobYoz(${q.id})">Javob yozish</button>`:'')}
    ${!q.meniki?`<button class="btn alt" style="color:#B03A3A" onclick="shikoyat(${q.id})">Shikoyat qilish</button>`:''}
  </div>`).join(''):'<div class="card"><p class="sub">Hali savollar yo\'q. Birinchi bo\'lib bering.</p></div>';
}
async function shikoyat(qid){
  const sabab=prompt("Sababini yozing: ma'nosiz, haqorat, spam yoki mavzuga aloqasi yo'q");
  if(sabab===null)return;
  await api('/api/shikoyat',{qid:qid,sabab:sabab||"ma'nosiz"});
  alert("Shikoyat yuborildi. Savol tekshiruvga olindi.");
  savollar();
}
// --- Sinf chati ---
let chatTimer=null;
async function sinfChat(){
  document.getElementById('nav').classList.remove('hide');
  E.innerHTML=`<h2>Sinf chati</h2><p class="sub" id="chatsinf">Faqat sinfdoshlaringiz ko'radi.</p>
  <div id="chatjoy" style="margin-bottom:12px"><p class="sub">Yuklanmoqda...</p></div>
  <div class="sendrow" style="bottom:86px"><input id="chatmatn" placeholder="Xabar yozing..."
    onkeydown="if(event.key=='Enter')chatYubor()">
  <button class="btn" onclick="chatYubor()">➤</button></div>`;
  await chatYangila();
  clearInterval(chatTimer);
  chatTimer=setInterval(()=>{if(document.getElementById('chatjoy'))chatYangila();else clearInterval(chatTimer);},4000);
}
async function chatYangila(){
  const r=await api('/api/chat',{});
  const el=document.getElementById('chatjoy'); if(!el)return;
  if(r.sinf)document.getElementById('chatsinf').textContent=r.sinf+' sinf · faqat sinfdoshlaringiz ko\'radi';
  el.innerHTML='<div class="chat">'+((r.royxat||[]).map(m=>`<div class="msg ${m.meniki?'men':'ai'}">
    ${m.meniki?'':'<b style="font-size:13px">'+esc(m.muallif||'')+'</b><br>'}${esc(m.text)}
    <div style="font-size:11px;opacity:.65;text-align:right">${m.vaqt||''}
    ${m.meniki?` · <span onclick="chatOchir(${m.id})" style="cursor:pointer">o'chirish</span>`:''}</div>
  </div>`).join('')||'<p class="sub">Hali xabar yo\'q. Birinchi bo\'lib yozing.</p>')+'</div>';
}
async function chatYubor(){
  const inp=document.getElementById('chatmatn'); const t=inp.value.trim(); if(!t)return;
  inp.value=''; const r=await api('/api/chat',{text:t});
  if(r.xato)alert(r.xato);
  chatYangila();
}
async function chatOchir(id){await api('/api/chat_ochir',{id:id});chatYangila();}

// --- O'qituvchi paneli va jonli o'yin yaratish ---
let oqSinf=null, oyinSavollar=[];
async function oqituvchi(){
  document.getElementById('nav').classList.add('hide');
  const r=await api('/api/oqituvchi',oqSinf?{sinf:oqSinf.sinf,harf:oqSinf.harf}:{});
  if(r.tasdiq_kutilmoqda){
    E.innerHTML=`<h2>O'qituvchi paneli</h2><div class="card">
    <p><b>Tasdiq kutilmoqda</b></p>
    <p class="sub">Admin tasdiqlagach panel ochiladi. Tasdiqlanganda botda xabar keladi.</p></div>`;
    return;
  }
  let h=`<h2>O'qituvchi paneli</h2><p class="sub">${esc(ME.name||'')} · ${esc(r.fan||'')} fani · ${ME.maktab}-maktab</p>
  <button class="btn" onclick="oyinYaratEkran()">Jonli o'yin yaratish</button>
  <div class="card"><b>Sinflar</b><div class="row" style="margin-top:10px">`
   +(r.sinflar||[]).map(s=>`<button class="btn alt ${oqSinf&&oqSinf.sinf==s.sinf&&oqSinf.harf==s.harf?'sel':''}"
      onclick="oqSinf={sinf:${s.sinf},harf:'${s.harf}'};oqituvchi()">${s.sinf}-${s.harf} · ${s.soni} o'quvchi</button>`).join('')
   +`</div></div>`;
  if(r.sinf_reyting&&r.sinf_reyting.length){
    h+='<div class="card"><b>Sinflar reytingi</b>'
      +r.sinf_reyting.map((s,i)=>`<p>${i+1}. ${s.sinf}-${s.harf} — <b>${s.foiz}%</b></p>`).join('')+'</div>';
  }
  if(oqSinf&&r.oquvchilar){
    h+=`<div class="card"><b>${oqSinf.sinf}-${oqSinf.harf} o'quvchilari</b>`
      +r.oquvchilar.map(o=>`<p>${esc(o.name)} — <b>${o.foiz===null?'ma\'lumot kam':o.foiz+'%'}</b>
        <span class="sub">(${o.testlar} test)</span></p>`).join('')+'</div>';
    h+='<div class="card"><b>Qiyin mavzular</b>'
      +((r.mavzular||[]).map(m=>`<p>${esc(m.mavzu)} — o'rtacha <b>${m.foiz}%</b> (${m.soni} urinish)</p>`).join('')
        ||'<p class="sub">Hali ma\'lumot yo\'q</p>')+'</div>';
  }
  E.innerHTML=h;
}
function oyinYaratEkran(){
  E.innerHTML=`<h2>Jonli o'yin</h2>
  <div class="card"><b>Sinf</b><div class="row" id="oysinf" style="margin-top:10px"></div>
  <b style="display:block;margin-top:14px">Mavzu</b>
  <input id="oymavzu" placeholder="Masalan: Hosila">
  <b>AI savollar darajasi</b><div class="row" id="oydaraja" style="margin-top:10px"></div>
  <b>Har savolga vaqt</b><div class="row" id="oyvaqt" style="margin-top:10px"></div></div>
  <div class="card"><b>Savollar</b>
  <button class="btn alt" onclick="oyinAi()">AI tuzsin (5 savol)</button>
  <p class="sub">Yoki qo'lda yozing. Har savol shunday bo'lsin:<br>
  Savol matni<br>A) variant<br>B) variant<br>C) variant<br>D) variant<br>To'g'ri: B<br>---</p>
  <textarea id="oyqolda" rows="8" style="width:100%;padding:14px;border:2px solid #E3E6F5;border-radius:16px;font-size:15px"></textarea>
  <button class="btn alt" onclick="oyinQolda()">Qo'lda yozilganlarni olish</button></div>
  <div id="oysavollar"></div>
  <button class="btn" onclick="oyinYubor()">O'yinni yaratish va sinfni chaqirish</button>
  <button class="btn alt" onclick="oqituvchi()">Orqaga</button>`;
  window.oyTanlov={sinf:oqSinf?oqSinf.sinf:11,harf:oqSinf?oqSinf.harf:'A',vaqt:20};
  oyinSavollar=[]; oyChiz();
}
function oyChiz(){
  const sinflar=['A','B','V','G','D','E'];
  document.getElementById('oysinf').innerHTML=[5,6,7,8,9,10,11].map(s=>
    `<button class="btn alt ${oyTanlov.sinf==s?'sel':''}" onclick="oyTanlov.sinf=${s};oyChiz()">${s}</button>`).join('')
   +'<div style="flex-basis:100%"></div>'
   +sinflar.map(h=>`<button class="btn alt ${oyTanlov.harf==h?'sel':''}" onclick="oyTanlov.harf='${h}';oyChiz()">${h}</button>`).join('');
  const darajaEl=document.getElementById('oydaraja');
  if(darajaEl)darajaEl.innerHTML=['Oson',"O'rta",'Qiyin'].map(d=>
    `<button class="btn alt ${oyTanlov.daraja==d?'sel':''}" onclick="oyTanlov.daraja='${d.replace(/'/g,"\\'")}';oyChiz()">${d}</button>`).join('');
  document.getElementById('oyvaqt').innerHTML=[10,20,30,60].map(v=>
    `<button class="btn alt ${oyTanlov.vaqt==v?'sel':''}" onclick="oyTanlov.vaqt=${v};oyChiz()">${v} soniya</button>`).join('');
  const el=document.getElementById('oysavollar');
  el.innerHTML=oyinSavollar.length?'<div class="card"><b>Savollar ('+oyinSavollar.length+') — tekshirib chiqing</b>'
    +oyinSavollar.map((s,i)=>`<p><b>${i+1}. ${esc(s.savol)}</b><br>
      ${s.variantlar.map((v,vi)=>`<span style="${vi==s.togri?'color:#2E9E5B;font-weight:700':''}">${'ABCD'[vi]}) ${esc(v)}</span>`).join('<br>')}
      <br><button class="btn alt" onclick="oyinSavollar.splice(${i},1);oyChiz()">O'chirish</button></p>`).join('')+'</div>':'';
}
async function oyinAi(){
  const mavzu=document.getElementById('oymavzu').value.trim();
  if(!mavzu){alert('Mavzuni yozing');return;}
  const r=await api('/api/ai_test',{fan:ME.fan||'Matematika',mavzu:mavzu,daraja:oyTanlov.daraja||'Oson',oyin:'Oddiy test',soni:5});
  if(!r.savollar){alert(r.xato||'AI tuzolmadi, qayta urining');return;}
  oyinSavollar=r.savollar; oyChiz();
}
function oyinQolda(){
  const matn=document.getElementById('oyqolda').value;
  const bloklar=matn.split('---').map(b=>b.trim()).filter(Boolean);
  const natija=[];
  for(const b of bloklar){
    const qatorlar=b.split('\n').map(x=>x.trim()).filter(Boolean);
    const variantlar=[]; let togri=0; const savolQator=[];
    for(const q of qatorlar){
      const m=q.match(/^([ABCD])\)\s*(.+)/);
      const t=q.match(/to'g'ri\s*:\s*([ABCD])/i);
      if(m)variantlar.push(m[2]);
      else if(t)togri='ABCD'.indexOf(t[1].toUpperCase());
      else savolQator.push(q);
    }
    if(savolQator.length&&variantlar.length>=2)
      natija.push({savol:savolQator.join(' '),variantlar:variantlar,togri:togri});
  }
  if(!natija.length){alert("Savollar topilmadi, yozuv shaklini tekshiring");return;}
  oyinSavollar=natija; oyChiz();
}
async function oyinYubor(){
  if(!oyinSavollar.length){alert('Avval savollarni tayyorlang');return;}
  const r=await api('/api/oyin_yarat',{sinf:oyTanlov.sinf,harf:oyTanlov.harf,vaqt:oyTanlov.vaqt,
    mavzu:document.getElementById('oymavzu').value.trim(),savollar:oyinSavollar});
  if(!r.ok){alert(r.xato||'Xato chiqdi');return;}
  alert("O'yin yaratildi. "+r.taklif+" o'quvchiga botda xabar ketdi.");
  jonliOyin();
}

// --- Jonli o'yin ekrani (o'quvchi va o'qituvchi) ---
let oyinTimer=null, oyinId=null;
async function jonliOyin(){
  document.getElementById('nav').classList.remove('hide');
  E.innerHTML='<h2>Jonli o\'yin</h2><div id="oyinjoy"><p class="sub">Yuklanmoqda...</p></div>';
  await oyinYangila();
  clearInterval(oyinTimer);
  oyinTimer=setInterval(()=>{if(document.getElementById('oyinjoy'))oyinYangila(true);
    else clearInterval(oyinTimer);},2500);
}
async function oyinYangila(jim){
  const r=await api('/api/oyin_holat',oyinId?{id:oyinId}:{});
  const el=document.getElementById('oyinjoy'); if(!el)return;
  if(r.yoq){el.innerHTML='<div class="card"><p class="sub">Hozir sinfingiz uchun jonli o\'yin yo\'q. O\'qituvchi boshlaganda botda xabar keladi.</p></div>';return;}
  oyinId=r.id;
  let h=`<div class="card"><b>${esc(r.fan||'')} · ${esc(r.mavzu||'')}</b>
    <p class="sub">${esc(r.sinf)} sinf · ${r.jami} savol · har savolga ${r.vaqt} soniya</p>`;
  if(r.holat=='kutilmoqda'){
    h+='<p><b>Qatnashuvchilar:</b> '+(r.players.length?r.players.map(p=>esc(p.name)).join(', '):'hali hech kim')+'</p>';
    if(r.oqituvchi)h+=`<button class="btn" onclick="oyinBoshqar('boshla')">O'yinni boshlash</button>`;
    else if(!r.meniki)h+=`<button class="btn" onclick="oyinTayyor()">Tayyorman</button>`;
    else h+='<p class="sub">Tayyorsiz. O\'qituvchi boshlashini kuting...</p>';
  }else if(r.holat=='davom'&&r.savol){
    h+=`<p class="sub">Savol ${r.joriy+1} / ${r.jami}</p><p style="font-size:19px"><b>${esc(r.savol.savol)}</b></p>`;
    if(r.oqituvchi){
      h+='<p class="sub">Javoblar: '+r.players.map(p=>esc(p.name)+' ('+p.ball+')').join(', ')+'</p>'
        +`<button class="btn" onclick="oyinBoshqar('keyingi')">${r.joriy+1>=r.jami?'O\'yinni yakunlash':'Keyingi savol'}</button>`;
    }else if(r.javob_berdim){
      h+='<p class="sub">Javobingiz qabul qilindi. Keyingi savolni kuting...</p>';
    }else{
      h+=r.savol.variantlar.map((v,i)=>`<button class="btn alt opt" onclick="oyinJavob(${r.joriy},${i})">${'ABCD'[i]}) ${esc(v)}</button>`).join('');
    }
  }else if(r.holat=='tugadi'){
    h+='<p style="font-size:20px"><b>Natijalar</b></p>'
      +r.players.map((p,i)=>`<div class="reytingqator ${p.meniki?'meniki':''}">
        <span class="orin">${i+1}</span><span style="flex:1"><b>${esc(p.name)}</b></span>
        <span class="coin">${p.ball}</span></div>`).join('');
    if(r.oqituvchi)h+='<button class="btn alt" onclick="oqituvchi()">Panelga qaytish</button>';
  }
  el.innerHTML=h+'</div>';
}
async function oyinTayyor(){await api('/api/oyin_tayyor',{id:oyinId});oyinYangila();}
async function oyinBoshqar(amal){
  await api('/api/oyin_boshqar',{id:oyinId,amal:amal}); oyinYangila();
}
async function oyinJavob(tartib,tanlov){
  const r=await api('/api/oyin_javob',{id:oyinId,tartib:tartib,tanlov:tanlov});
  alert(r.togri?"To'g'ri! +100 ball":"Xato");
  oyinYangila();
}

// --- Ro'yxatdan o'tishda o'qituvchi fani ---
const eskiSalom=salom;
salom=function(){
  eskiSalom();
  const kartalar=E.querySelectorAll('.card');
  const div=document.createElement('div');
  div.innerHTML=`<b style="display:block;margin-top:14px">Fan (o'qituvchi bo'lsangiz)</b>
   <select id="rfan">${['Matematika','Ingliz tili','Fizika','Kimyo','Biologiya','Tarix','Geografiya','Ona tili','Adabiyot','Informatika']
     .map(f=>`<option ${f==ME.fan?'selected':''}>${f}</option>`).join('')}</select>`;
  kartalar[0].appendChild(div);
};
const eskiBoshlash=boshlash;
boshlash=async function(){
  const fanEl=document.getElementById('rfan');
  const fan=fanEl?fanEl.value:'';
  const ism=document.getElementById('rism').value.trim();
  const maktab=document.getElementById('rmaktab').value.trim();
  if(ism.split(' ').length<2||!maktab){return eskiBoshlash();}
  const yangi={...tanlov,ism:ism,viloyat:document.getElementById('rviloyat').value,
    tuman:document.getElementById('rtuman').value,maktab:maktab,name:ism,fan:fan};
  await api('/api/profile',yangi);
  ME={...ME,...yangi,maktab:parseInt(maktab)};
  if(ME.role=='oqituvchi')alert("O'qituvchi sifatida admin tasdig'i kerak. Tasdiqlanganda botda xabar keladi.");
  bosh();
};

// --- Menyu qayta tuzish: Kitoblar o'rniga Chat, kitoblar Fanlar ichida ---
const navEl=document.getElementById('nav');
const oquvchiNav=navEl.innerHTML;
(function(){
  const tugmalar=navEl.querySelectorAll('button');
  tugmalar.forEach(b=>{
    if(b.textContent.includes('Kitoblar')){
      b.setAttribute('onclick','sinfChat()');
      b.innerHTML='<svg viewBox="0 0 24 24"><path d="M21 11.5a8.5 8.5 0 0 1-8.5 8.5c-1.5 0-3-.4-4.2-1.1L3 20l1.1-5.3A8.5 8.5 0 1 1 21 11.5z"/></svg>Chat';
    }
  });
})();
const oquvchiNavYangi=navEl.innerHTML;
function oqNav(){
  navEl.innerHTML=`
  <button onclick="oqituvchi()"><svg viewBox="0 0 24 24"><path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/></svg>Panel</button>
  <button onclick="jonliOyin()"><svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"/><path d="M10 8l6 4-6 4z"/></svg>O'yin</button>
  <button onclick="elonEkran()"><svg viewBox="0 0 24 24"><path d="M3 11l14-5v12L3 13z"/><path d="M7 13v5a2 2 0 0 0 4 0v-3.5"/></svg>E'lon</button>
  <button onclick="profil()"><svg viewBox="0 0 24 24"><circle cx="12" cy="8" r="4"/><path d="M4.5 21c.9-4 3.9-6 7.5-6s6.6 2 7.5 6"/></svg>Profil</button>`;
  navEl.classList.remove('hide');
}
const eskiBosh=bosh;
bosh=function(){
  if(ME.role=='oqituvchi'){oqituvchi();return;}
  navEl.innerHTML=oquvchiNavYangi;
  eskiBosh();
};
const eskiFanlar=fanlar;
fanlar=function(){
  eskiFanlar();
  const div=document.createElement('div');
  div.innerHTML=`<h2>Kutubxona</h2><div class="grid">
   <button class="tile" onclick="kitoblar()"><span class="ic">${IC.kitob}</span><b>Kitob almashish</b></button>
   <button class="tile" onclick="kutubxona()"><span class="ic">${IC.kitob}</span><b>Darsliklar</b></button></div>`;
  E.appendChild(div);
};
const eskiSavollar2=savollar;
savollar=async function(){
  await eskiSavollar2();
  const row=E.querySelector('.row'); if(row)row.remove();
};
// --- Chat bo'limi: chat, o'yin, e'lonlar ---
function chatTabs(aktiv){
  return `<div class="tabs">
   <button class="${aktiv=='chat'?'sel':''}" onclick="sinfChat()">Sinf chati</button>
   <button class="${aktiv=='oyin'?'sel':''}" onclick="jonliOyin()">Jonli o'yin</button>
   <button class="${aktiv=='elon'?'sel':''}" onclick="elonlarEkran()">E'lonlar</button></div>`;
}
const eskiChat=sinfChat;
sinfChat=async function(){
  await eskiChat();
  E.querySelector('h2').insertAdjacentHTML('afterend',chatTabs('chat'));
};
const eskiJonli=jonliOyin;
jonliOyin=async function(){
  if(ME.role=='oqituvchi')oqNav();
  await eskiJonli();
  if(ME.role!='oqituvchi')
    E.querySelector('h2').insertAdjacentHTML('afterend',chatTabs('oyin'));
  else{
    const b=document.createElement('button');
    b.className='btn'; b.textContent="Yangi o'yin yaratish";
    b.onclick=oyinYaratEkran;
    E.querySelector('h2').after(b);
  }
};
async function elonlarEkran(){
  document.getElementById('nav').classList.remove('hide');
  E.innerHTML='<h2>E\'lonlar</h2>'+chatTabs('elon')+'<div id="elonjoy"><p class="sub">Yuklanmoqda...</p></div>';
  const r=await api('/api/elonlar',{});
  const el=document.getElementById('elonjoy'); if(!el)return;
  el.innerHTML=(r.royxat||[]).length?r.royxat.map(a=>`<div class="card">
    <b>${esc(a.muallif||'')}</b> <span class="sub">${esc(a.fan||'')} · ${a.vaqt}</span>
    <p>${esc(a.matn)}</p></div>`).join('')
    :'<div class="card"><p class="sub">Hali e\'lonlar yo\'q.</p></div>';
}

// --- O'qituvchi paneli yangi ko'rinish ---
async function oqituvchi(){
  oqNav();
  const r=await api('/api/oqituvchi',oqSinf?{sinf:oqSinf.sinf,harf:oqSinf.harf}:{});
  if(r.tasdiq_kutilmoqda){
    E.innerHTML=`<h2>O'qituvchi paneli</h2><div class="card">
    <p><b>Tasdiq kutilmoqda</b></p>
    <p class="sub">Admin tasdiqlagach panel ochiladi. Tasdiqlanganda botda xabar keladi.</p></div>`;
    return;
  }
  const jamiOquvchi=(r.sinflar||[]).reduce((a,s)=>a+s.soni,0);
  let h=`<h2>Salom, ${esc((ME.name||'').split(' ')[0])}</h2>
  <p class="sub">${esc(r.fan||'')} fani · ${ME.maktab}-maktab</p>
  <div class="grid">
   <div class="tile" style="cursor:default"><b style="font-size:26px">${(r.sinflar||[]).length}</b><span class="sub">sinf</span></div>
   <div class="tile" style="cursor:default"><b style="font-size:26px">${jamiOquvchi}</b><span class="sub">o'quvchi</span></div>
  </div>
  <div class="row" style="margin:12px 0">
   <button class="btn" onclick="oyinYaratEkran()">Jonli o'yin</button>
   <button class="btn alt" onclick="elonEkran()">E'lon yuborish</button></div>
  <h2>Sinflar</h2><div class="grid">`
   +(r.sinflar||[]).map(s=>`<button class="tile ${oqSinf&&oqSinf.sinf==s.sinf&&oqSinf.harf==s.harf?'sel':''}"
      onclick="oqSinf={sinf:${s.sinf},harf:'${s.harf}'};oqituvchi()">
      <b style="font-size:22px">${s.sinf}-${s.harf}</b><span class="sub">${s.soni} o'quvchi</span></button>`).join('')
   +'</div>';
  if(!oqSinf)h+='<p class="sub">Sinfni bossangiz, o\'quvchilar va mavzular chiqadi.</p>';
  if(oqSinf&&r.oquvchilar){
    h+=`<h2>${oqSinf.sinf}-${oqSinf.harf} o'quvchilari</h2><div class="card">`
      +r.oquvchilar.map(o=>{
        const rang=o.foiz===null?'#B9BDCB':(o.foiz<50?'#E05B5B':(o.foiz<75?'#E8A33D':'#2E9E5B'));
        return `<div class="reytingqator"><span style="width:12px;height:12px;border-radius:50%;background:${rang};flex:none"></span>
        <span style="flex:1"><b>${esc(o.name)}</b><br><span class="sub">${o.testlar} test</span></span>
        <b>${o.foiz===null?'—':o.foiz+'%'}</b></div>`;}).join('')+'</div>';
    h+='<h2>Qiyin mavzular</h2><div class="card">'
      +((r.mavzular||[]).map(m=>`<div class="reytingqator"><span style="flex:1">${esc(m.mavzu)}
        <span class="sub">(${m.soni} urinish)</span></span><b>${m.foiz}%</b></div>`).join('')
        ||'<p class="sub">Hali ma\'lumot yo\'q</p>')+'</div>';
  }
  if(r.sinf_reyting&&r.sinf_reyting.length){
    h+='<h2>Sinflar reytingi</h2><div class="card">'
      +r.sinf_reyting.map((s,i)=>`<div class="reytingqator"><span class="orin">${i+1}</span>
        <span style="flex:1"><b>${s.sinf}-${s.harf}</b></span><b>${s.foiz}%</b></div>`).join('')+'</div>';
  }
  E.innerHTML=h;
}
// --- E'lon yuborish ---
let elonSinf={sinf:11,harf:'B'};
function elonEkran(){
  oqNav();
  if(oqSinf)elonSinf={...oqSinf};
  E.innerHTML=`<h2>E'lon yuborish</h2>
  <div class="card"><b>Sinf</b><div class="row" id="elsinf" style="margin-top:10px"></div>
  <b style="display:block;margin-top:14px">E'lon matni</b>
  <textarea id="elmatn" rows="5" placeholder="Masalan: Ertaga nazorat ishi bo'ladi, 3-mavzuni takrorlab keling"
   style="width:100%;padding:14px;border:2px solid #E3E6F5;border-radius:16px;font-size:15px;margin-top:10px"></textarea>
  <button class="btn" onclick="elonYubor()">Sinfga yuborish</button>
  <p class="sub">E'lon o'quvchilarga botda xabar bo'lib boradi va ilovadagi E'lonlar bo'limida turadi.</p></div>
  <div id="elroyxat"></div>`;
  elChiz(); elRoyxat();
}
function elChiz(){
  document.getElementById('elsinf').innerHTML=[5,6,7,8,9,10,11].map(s=>
    `<button class="btn alt ${elonSinf.sinf==s?'sel':''}" onclick="elonSinf.sinf=${s};elChiz()">${s}</button>`).join('')
   +'<div style="flex-basis:100%"></div>'
   +['A','B','V','G','D','E'].map(h=>`<button class="btn alt ${elonSinf.harf==h?'sel':''}"
      onclick="elonSinf.harf='${h}';elChiz()">${h}</button>`).join('');
}
async function elRoyxat(){
  const r=await api('/api/elonlar',{});
  const el=document.getElementById('elroyxat'); if(!el)return;
  el.innerHTML=(r.royxat||[]).length?'<h2>Yuborgan e\'lonlaringiz</h2>'
    +r.royxat.map(a=>`<div class="card"><span class="sub">${a.sinf}-${a.harf} · ${a.vaqt}</span><p>${esc(a.matn)}</p></div>`).join(''):'';
}
async function elonYubor(){
  const matn=document.getElementById('elmatn').value.trim();
  if(matn.length<3){alert("E'lon matnini yozing");return;}
  const r=await api('/api/elon_yubor',{sinf:elonSinf.sinf,harf:elonSinf.harf,matn:matn});
  if(!r.ok){alert(r.xato||'Xato chiqdi');return;}
  alert("E'lon "+r.soni+" o'quvchiga yuborildi");
  elonEkran();
}

// --- Savol shabloni ---
let shablonTogri=0;
function oyinYaratEkran(){
  oqNav();
  E.innerHTML=`<h2>Jonli o'yin</h2>
  <div class="card"><b>Sinf</b><div class="row" id="oysinf" style="margin-top:10px"></div>
  <b style="display:block;margin-top:14px">Mavzu</b>
  <input id="oymavzu" placeholder="Masalan: Hosila">
  <b>Har savolga vaqt</b><div class="row" id="oyvaqt" style="margin-top:10px"></div></div>
  <div class="card"><b>Savol qo'shish</b>
  <input id="shsavol" placeholder="Savol matni">
  ${['A','B','C','D'].map((h,i)=>`<div style="display:flex;gap:8px;align-items:center">
    <button class="btn alt" id="shtogri${i}" style="flex:none;width:52px" onclick="shTogri(${i})">${h}</button>
    <input id="shvar${i}" placeholder="${h} variant${i==3?' (xohlasangiz)':''}" style="margin:6px 0"></div>`).join('')}
  <p class="sub">To'g'ri variant harfini bosing, u yashil bo'ladi. D variantni bo'sh qoldirsangiz 3 variantli savol bo'ladi.</p>
  <button class="btn" onclick="shQosh()">Savolni qo'shish</button>
  <button class="btn alt" onclick="oyinAi()">AI 5 savol tuzsin</button></div>
  <div id="oysavollar"></div>
  <button class="btn" onclick="oyinYubor()">O'yinni yaratish va sinfni chaqirish</button>`;
  window.oyTanlov={sinf:oqSinf?oqSinf.sinf:11,harf:oqSinf?oqSinf.harf:'B',vaqt:20,daraja:'Oson'};
  oyinSavollar=[]; shablonTogri=0; oyChiz(); shTogri(0);
}
function shTogri(i){
  shablonTogri=i;
  for(let k=0;k<4;k++){
    const b=document.getElementById('shtogri'+k);
    if(b)b.style.background=k==i?'#2E9E5B':'';
    if(b)b.style.color=k==i?'#fff':'';
  }
}
function shQosh(){
  const savol=document.getElementById('shsavol').value.trim();
  const variantlar=[0,1,2,3].map(i=>document.getElementById('shvar'+i).value.trim());
  const toliq=variantlar.filter(Boolean);
  if(!savol||toliq.length<3){alert("Savol va kamida 3 variant yozing");return;}
  if(!variantlar[shablonTogri]){alert("To'g'ri deb belgilagan variant bo'sh");return;}
  const togri=toliq.indexOf(variantlar[shablonTogri]);
  oyinSavollar.push({savol:savol,variantlar:toliq,togri:togri});
  document.getElementById('shsavol').value='';
  [0,1,2,3].forEach(i=>document.getElementById('shvar'+i).value='');
  shTogri(0); oyChiz();
  document.getElementById('shsavol').focus();
}

// Chat: kichik xabarlar, uch nuqta menyu
(function(){
  const st=document.createElement('style');
  st.textContent='.msg{max-width:78%;width:fit-content;padding:7px 11px;border-radius:15px;font-size:14.5px;line-height:1.35}'
    +'.chat{gap:5px}.chat .msg{margin:0}';
  document.head.appendChild(st);
})();
let ochiqMenyu=null;
chatYangila=async function(){
  const r=await api('/api/chat',{});
  const el=document.getElementById('chatjoy'); if(!el)return;
  if(r.sinf)document.getElementById('chatsinf').textContent=r.sinf+' sinf';
  el.innerHTML='<div class="chat">'+((r.royxat||[]).map(m=>{
    const belgi=(m.yaxshi?'&#128077; '+m.yaxshi+' ':'')+(m.yomon?'&#128078; '+m.yomon+' ':'')
      +(m.tushunmadim?'? '+m.tushunmadim:'');
    let menyu='';
    if(ochiqMenyu===m.id){
      menyu='<div style="display:flex;gap:6px;margin-top:6px;flex-wrap:wrap">'
        +'<button class="btn alt" style="width:auto;padding:6px 12px" onclick="chatReaksiya('+m.id+',\'yaxshi\')">&#128077;</button>'
        +'<button class="btn alt" style="width:auto;padding:6px 12px" onclick="chatReaksiya('+m.id+',\'yomon\')">&#128078;</button>'
        +'<button class="btn alt" style="width:auto;padding:6px 12px" onclick="chatReaksiya('+m.id+',\'tushunmadim\')">Tushunmadim</button>'
        +(m.meniki?'<button class="btn alt" style="width:auto;padding:6px 12px;color:#B03A3A" onclick="chatOchir('+m.id+')">O\'chirish</button>'
                  :'<button class="btn alt" style="width:auto;padding:6px 12px;color:#B03A3A" onclick="chatShikoyat('+m.id+')">Shikoyat</button>')
        +'</div>';
    }
    return '<div class="msg '+(m.meniki?'men':'ai')+'" style="align-self:'+(m.meniki?'flex-end':'flex-start')+'">'
      +(m.meniki?'':'<b style="font-size:12px;opacity:.75">'+esc(m.muallif||'')+'</b><br>')
      +esc(m.text)
      +' <span onclick="chatMenyu('+m.id+')" style="cursor:pointer;opacity:.55;font-weight:700;padding:0 2px">&#8942;</span>'
      +'<div style="font-size:11px;opacity:.65;text-align:right">'+(belgi?belgi+' &middot; ':'')+(m.vaqt||'')+'</div>'
      +menyu+'</div>';
  }).join('')||'<p class="sub">Hali xabar yo\'q. Birinchi bo\'lib yozing.</p>')+'</div>';
};
function chatMenyu(id){ochiqMenyu=(ochiqMenyu===id?null:id);chatYangila();}
async function chatReaksiya(id,turi){
  ochiqMenyu=null;
  await api('/api/chat_reaksiya',{id:id,turi:turi});
  chatYangila();
}
async function chatShikoyat(id){
  ochiqMenyu=null;
  await api('/api/chat_shikoyat',{id:id});
  alert('Shikoyat yuborildi. Bu xabar endi sizga ko\'rinmaydi.');
  chatYangila();
}

// Jonli o'yin: reyting chiroyli, kim to'g'ri kim xato
function oyinReyting(r){
  if(!r.players.length)return '<p class="sub">Hali hech kim qatnashmayapti</p>';
  return r.players.map((p,i)=>{
    const belgi=r.holat=='davom'
      ?(p.holat=='togri'?'<span style="color:#2E9E5B;font-weight:700">To\'g\'ri</span>'
        :(p.holat=='xato'?'<span style="color:#E05B5B;font-weight:700">Xato</span>'
          :'<span class="sub">Kutilmoqda</span>')):'';
    const medal=i==0?'&#129351;':(i==1?'&#129352;':(i==2?'&#129353;':''));
    return '<div class="reytingqator '+(p.meniki?'meniki':'')+'">'
      +'<span class="orin">'+(i+1)+'</span>'
      +'<span style="flex:1"><b>'+esc(p.name||'')+'</b> '+medal
      +'<br><span class="sub">'+(p.togri_soni||0)+' ta to\'g\'ri</span></span>'
      +(belgi?'<span style="margin-right:10px">'+belgi+'</span>':'')
      +'<span class="coin">'+p.ball+'</span></div>';
  }).join('');
}
const eskiOyinYangila=oyinYangila;
oyinYangila=async function(jim){
  const r=await api('/api/oyin_holat',oyinId?{id:oyinId}:{});
  const el=document.getElementById('oyinjoy'); if(!el)return;
  if(r.yoq){el.innerHTML='<div class="card"><p class="sub">Hozir sinfingiz uchun jonli o\'yin yo\'q. O\'qituvchi boshlaganda botda xabar keladi.</p></div>';return;}
  oyinId=r.id;
  let h='<div class="card"><b>'+esc(r.fan||'')+' &middot; '+esc(r.mavzu||'')+'</b>'
    +'<p class="sub">'+esc(r.sinf)+' sinf &middot; '+r.jami+' savol &middot; har savolga '+r.vaqt+' soniya</p>';
  if(r.holat=='kutilmoqda'){
    h+='<p><b>Qatnashuvchilar ('+r.players.length+')</b></p>'+oyinReyting(r);
    if(r.oqituvchi)h+='<button class="btn" onclick="oyinBoshqar(\'boshla\')">O\'yinni boshlash</button>';
    else if(!r.meniki)h+='<button class="btn" onclick="oyinTayyor()">Tayyorman</button>';
    else h+='<p class="sub">Tayyorsiz. O\'qituvchi boshlashini kuting...</p>';
  }else if(r.holat=='davom'&&r.savol){
    h+='<p class="sub">Savol '+(r.joriy+1)+' / '+r.jami+'</p>'
      +'<p style="font-size:19px"><b>'+esc(r.savol.savol)+'</b></p>';
    if(r.oqituvchi){
      const togri=r.players.filter(p=>p.holat=='togri').length;
      const xato=r.players.filter(p=>p.holat=='xato').length;
      const kut=r.players.filter(p=>p.holat=='kutilmoqda').length;
      h+='<div class="row" style="margin:10px 0">'
        +'<span class="badge" style="background:#CDEBD8">To\'g\'ri: '+togri+'</span>'
        +'<span class="badge" style="background:#F5C6C6">Xato: '+xato+'</span>'
        +'<span class="badge">Kutilmoqda: '+kut+'</span></div>'
        +oyinReyting(r)
        +'<button class="btn" onclick="oyinBoshqar(\'keyingi\')">'
        +(r.joriy+1>=r.jami?'O\'yinni yakunlash':'Keyingi savol')+'</button>';
    }else if(r.javob_berdim){
      h+='<p class="sub">Javobingiz qabul qilindi. Keyingi savolni kuting...</p>'+oyinReyting(r);
    }else{
      h+=r.savol.variantlar.map((v,i)=>'<button class="btn alt opt" onclick="oyinJavob('+r.joriy+','+i+')">'
        +'ABCD'[i]+') '+esc(v)+'</button>').join('');
    }
  }else if(r.holat=='tugadi'){
    h+='<p style="font-size:20px"><b>Natijalar</b></p>'+oyinReyting(r);
    if(r.oqituvchi)h+='<button class="btn alt" onclick="oqituvchi()">Panelga qaytish</button>';
  }
  el.innerHTML=h+'</div>';
};
"""
MINIAPP_HTML = MINIAPP_HTML.replace(
    '<button class="btn" onclick="quiz()">🎲 Aralash quiz (5 savol)</button>',
    '<button class="btn" onclick="quiz()">🎲 Aralash quiz (5 savol)</button>'
    '<button class="btn" onclick="oyinlar()">🎮 O\'yinlar — AI test tuzadi</button>')
MINIAPP_HTML = MINIAPP_HTML.replace("boshlanish();\n</script>",
                                    OYIN_JS + "\nboshlanish();\n</script>")


# --- Render uchun webhook rejimi ---
from aiohttp import web
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application

async def on_startup(app):
    try: await bot.set_my_commands(BUYRUQLAR)
    except Exception: pass
    base = os.getenv("RENDER_EXTERNAL_URL", "")
    if base:
        await bot.set_webhook(base + "/webhook")
        print("Webhook:", base + "/webhook")

async def health(request):
    return web.Response(text="Darsdosh bot ishlayapti")

# --- Shikoyat, sinf chati, o'qituvchi paneli, jonli o'yin ---
c.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS fan TEXT")
c.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS tasdiq BOOLEAN DEFAULT TRUE")
c.execute("""CREATE TABLE IF NOT EXISTS reports(id SERIAL PRIMARY KEY, qid INTEGER, user_id BIGINT,
    sabab TEXT, holat TEXT DEFAULT 'yangi', sana TIMESTAMP DEFAULT NOW())""")
c.execute("""CREATE TABLE IF NOT EXISTS chat_messages(id SERIAL PRIMARY KEY, user_id BIGINT,
    viloyat TEXT, tuman TEXT, maktab INTEGER, sinf INTEGER, harf TEXT, text TEXT,
    sana TIMESTAMP DEFAULT NOW())""")
c.execute("""CREATE TABLE IF NOT EXISTS games(id SERIAL PRIMARY KEY, teacher_id BIGINT,
    viloyat TEXT, tuman TEXT, maktab INTEGER, sinf INTEGER, harf TEXT, fan TEXT, mavzu TEXT,
    holat TEXT DEFAULT 'kutilmoqda', joriy INTEGER DEFAULT 0, vaqt INTEGER DEFAULT 20,
    sana TIMESTAMP DEFAULT NOW())""")
c.execute("""CREATE TABLE IF NOT EXISTS game_questions(id SERIAL PRIMARY KEY, game_id INTEGER,
    tartib INTEGER, savol TEXT, variantlar TEXT, togri INTEGER)""")
c.execute("""CREATE TABLE IF NOT EXISTS game_players(game_id INTEGER, user_id BIGINT,
    kanal TEXT DEFAULT 'miniapp', ball INTEGER DEFAULT 0, PRIMARY KEY(game_id,user_id))""")
c.execute("""CREATE TABLE IF NOT EXISTS game_answers(game_id INTEGER, user_id BIGINT,
    tartib INTEGER, tanlov INTEGER, togri BOOLEAN, PRIMARY KEY(game_id,user_id,tartib))""")

async def admin_xabar(matn, kb=None):
    for aid in admin_ids():
        try: await bot.send_message(int(aid), matn, reply_markup=kb)
        except Exception: pass

def savol_yaroqlimi(matn):
    t=(matn or "").strip()
    harflar=sum(ch.isalnum() for ch in t)
    return len(t)>=8 and harflar>=6

async def shikoyat_qil(uid, qid, sabab):
    q=c.execute("SELECT * FROM questions WHERE id=%s",(qid,)).fetchone()
    if not q or q["user_id"]==uid: return False
    bor=c.execute("SELECT id FROM reports WHERE qid=%s AND user_id=%s AND holat='yangi'",(qid,uid)).fetchone()
    if bor: return True
    c.execute("INSERT INTO reports(qid,user_id,sabab) VALUES(%s,%s,%s)",(qid,uid,sabab[:60]))
    c.execute("UPDATE questions SET status='tekshiruvda' WHERE id=%s AND status='ochiq'",(qid,))
    muallif=profil_qator(q["user_id"]) or {}
    await admin_xabar(f"⚠️ Shikoyat tushdi\n\nSavol: [{q['fan']}] {q['text']}\n"
        f"Muallif: {muallif.get('name')} · {muallif.get('tuman')} {muallif.get('maktab')}-maktab {muallif.get('sinf')}-{muallif.get('harf')}\n"
        f"Sabab: {sabab}\n\nTekshirish: /shikoyatlar")
    return True

async def api_shikoyat(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u: return web.json_response({"ok":False})
    ok=await shikoyat_qil(u["id"], int(data["qid"]), str(data.get("sabab","ma'nosiz")))
    return web.json_response({"ok":ok})

@dp.callback_query(F.data.startswith("shikoyat:"))
async def cb_shikoyat(cb: CallbackQuery):
    qid=int(cb.data.split(":")[1])
    await shikoyat_qil(cb.from_user.id, qid, "ma'nosiz")
    await cb.answer("Shikoyat yuborildi, savol tekshiruvga olindi", show_alert=True)

@dp.message(Command("shikoyatlar"))
async def cmd_shikoyatlar(m: Message):
    if not adminmi(m.from_user.id): return
    rows=c.execute("""SELECT q.id,q.fan,q.text,q.status,us.name muallif,us.tuman,us.maktab,us.sinf,us.harf,
        COUNT(r.id) soni,string_agg(DISTINCT r.sabab,', ') sabablar
        FROM questions q JOIN reports r ON r.qid=q.id AND r.holat='yangi'
        LEFT JOIN users us ON us.id=q.user_id GROUP BY q.id,us.name,us.tuman,us.maktab,us.sinf,us.harf
        ORDER BY q.id DESC LIMIT 10""").fetchall()
    if not rows:
        await m.answer("Yangi shikoyatlar yo'q ✅"); return
    for q in rows:
        kb=InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text="✅ Qoldirish", callback_data=f"shik_qoldir:{q['id']}"),
            InlineKeyboardButton(text="🗑 O'chirish", callback_data=f"shik_ochir:{q['id']}")]])
        await m.answer(f"⚠️ [{q['fan']}] {q['text']}\nMuallif: {q['muallif']} · {q['tuman']} {q['maktab']}-maktab {q['sinf']}-{q['harf']}\n"
                       f"Shikoyat: {q['soni']} ta ({q['sabablar']})", reply_markup=kb)

@dp.callback_query(F.data.startswith("shik_qoldir:"))
async def cb_shik_qoldir(cb: CallbackQuery):
    if not adminmi(cb.from_user.id): return
    qid=int(cb.data.split(":")[1])
    c.execute("UPDATE questions SET status='ochiq' WHERE id=%s",(qid,))
    c.execute("UPDATE reports SET holat='qoldirildi' WHERE qid=%s",(qid,))
    await cb.message.answer("✅ Savol qoldirildi, javob berish ochildi"); await cb.answer()

@dp.callback_query(F.data.startswith("shik_ochir:"))
async def cb_shik_ochir(cb: CallbackQuery):
    if not adminmi(cb.from_user.id): return
    qid=int(cb.data.split(":")[1])
    c.execute("DELETE FROM answers WHERE qid=%s",(qid,))
    c.execute("DELETE FROM questions WHERE id=%s",(qid,))
    c.execute("UPDATE reports SET holat='ochirildi' WHERE qid=%s",(qid,))
    await cb.message.answer("🗑 Savol o'chirildi"); await cb.answer()

@dp.callback_query(F.data.startswith("oq_tasdiq:"))
async def cb_oq_tasdiq(cb: CallbackQuery):
    if not adminmi(cb.from_user.id): return
    uid=int(cb.data.split(":")[1])
    c.execute("UPDATE users SET tasdiq=TRUE WHERE id=%s",(uid,))
    try: await bot.send_message(uid,"✅ O'qituvchi sifatida tasdiqlandingiz. Ilovada panel ochildi.")
    except Exception: pass
    await cb.message.answer("✅ Tasdiqlandi"); await cb.answer()

@dp.callback_query(F.data.startswith("oq_rad:"))
async def cb_oq_rad(cb: CallbackQuery):
    if not adminmi(cb.from_user.id): return
    uid=int(cb.data.split(":")[1])
    c.execute("UPDATE users SET role='oquvchi',tasdiq=TRUE WHERE id=%s",(uid,))
    await cb.message.answer("Rad etildi, o'quvchi qilib qo'yildi"); await cb.answer()

# --- Sinf chati ---
async def api_chat(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u: return web.json_response({"royxat":[]})
    me=profil_qator(u["id"])
    if not maktab_toliqmi(me) or me.get("role")=="oqituvchi":
        return web.json_response({"royxat":[],"xato":"Chat faqat o'quvchilar uchun"})
    if data.get("text"):
        matn=str(data["text"]).strip()[:500]
        if len(matn)<1 or "http" in matn.lower():
            return web.json_response({"ok":False,"xato":"Havola yuborib bo'lmaydi"})
        oxirgi=c.execute("""SELECT 1 FROM chat_messages WHERE user_id=%s
            AND sana>NOW()-INTERVAL '10 seconds' LIMIT 1""",(u["id"],)).fetchone()
        if oxirgi:
            return web.json_response({"ok":False,"xato":"10 soniyada bitta xabar yozish mumkin"})
        c.execute("""INSERT INTO chat_messages(user_id,viloyat,tuman,maktab,sinf,harf,text)
            VALUES(%s,%s,%s,%s,%s,%s,%s)""",
            (u["id"],me["viloyat"],me["tuman"],me["maktab"],me["sinf"],me["harf"],matn))
    rows=c.execute("""SELECT cm.id,cm.text,cm.user_id,us.name muallif,
        to_char(cm.sana,'HH24:MI') vaqt,
        (SELECT COUNT(*) FROM chat_reactions cr WHERE cr.msg_id=cm.id AND cr.turi='yaxshi') yaxshi,
        (SELECT COUNT(*) FROM chat_reactions cr WHERE cr.msg_id=cm.id AND cr.turi='yomon') yomon,
        (SELECT COUNT(*) FROM chat_reactions cr WHERE cr.msg_id=cm.id AND cr.turi='tushunmadim') tushunmadim,
        (SELECT turi FROM chat_reactions cr WHERE cr.msg_id=cm.id AND cr.user_id=%s) reaksiyam
        FROM chat_messages cm LEFT JOIN users us ON us.id=cm.user_id
        WHERE cm.viloyat=%s AND lower(cm.tuman)=lower(%s) AND cm.maktab=%s AND cm.sinf=%s AND cm.harf=%s
        AND (cm.spam_until IS NULL OR cm.spam_until<NOW())
        AND NOT EXISTS (SELECT 1 FROM chat_hidden ch WHERE ch.msg_id=cm.id AND ch.user_id=%s)
        ORDER BY cm.id DESC LIMIT 50""",
        (u["id"],me["viloyat"],me["tuman"],me["maktab"],me["sinf"],me["harf"],u["id"])).fetchall()
    rows=rows[::-1]
    for r in rows: r["meniki"]=r.pop("user_id")==u["id"]
    return web.json_response({"royxat":rows,"sinf":f"{me['sinf']}-{me['harf']}"})

async def api_chat_ochir(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if u: c.execute("DELETE FROM chat_messages WHERE id=%s AND user_id=%s",(int(data["id"]),u["id"]))
    return web.json_response({"ok":True})

# --- O'qituvchi paneli ---
async def api_oqituvchi(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u: return web.json_response({})
    me=profil_qator(u["id"])
    if not me or me.get("role")!="oqituvchi": return web.json_response({"xato":"O'qituvchi emas"})
    if not me.get("tasdiq"): return web.json_response({"tasdiq_kutilmoqda":True})
    sinflar=c.execute(f"""SELECT us.sinf,us.harf,COUNT(*) soni FROM users us JOIN users me ON me.id=%s
        WHERE {MAKTAB_SHART} AND us.role='oquvchi' GROUP BY us.sinf,us.harf ORDER BY us.sinf,us.harf""",
        (u["id"],)).fetchall()
    sinf_reyting=c.execute(f"""SELECT us.sinf,us.harf,ROUND(100.0*SUM(r.togri)/NULLIF(SUM(r.jami),0)) foiz
        FROM results r JOIN users us ON us.id=r.user_id JOIN users me ON me.id=%s
        WHERE {MAKTAB_SHART} AND r.fan=%s GROUP BY us.sinf,us.harf ORDER BY foiz DESC""",
        (u["id"],me.get("fan") or "")).fetchall()
    javob={"sinflar":sinflar,"sinf_reyting":sinf_reyting,"fan":me.get("fan")}
    if data.get("sinf"):
        s=int(data["sinf"]); h=str(data.get("harf",""))
        javob["oquvchilar"]=c.execute(f"""SELECT us.name,
            ROUND(100.0*SUM(r.togri)/NULLIF(SUM(r.jami),0)) foiz,COUNT(r.id) testlar
            FROM users us JOIN users me ON me.id=%s
            LEFT JOIN results r ON r.user_id=us.id AND r.fan=%s
            WHERE {MAKTAB_SHART} AND us.role='oquvchi' AND us.sinf=%s AND us.harf=%s
            GROUP BY us.name ORDER BY foiz ASC NULLS FIRST""",
            (u["id"],me.get("fan") or "",s,h)).fetchall()
        javob["mavzular"]=c.execute(f"""SELECT r.mavzu,COUNT(*) soni,
            ROUND(100.0*SUM(r.togri)/NULLIF(SUM(r.jami),0)) foiz
            FROM results r JOIN users us ON us.id=r.user_id JOIN users me ON me.id=%s
            WHERE {MAKTAB_SHART} AND r.fan=%s AND us.sinf=%s AND us.harf=%s
            GROUP BY r.mavzu ORDER BY foiz ASC LIMIT 10""",
            (u["id"],me.get("fan") or "",s,h)).fetchall()
        for r in javob["oquvchilar"]+javob["mavzular"]:
            r["foiz"]=int(r["foiz"]) if r["foiz"] is not None else None
    for r in sinf_reyting: r["foiz"]=int(r["foiz"] or 0)
    return web.json_response(javob)

# --- Jonli o'yin ---
import json as _json2
async def oyin_bot_savol(gid):
    g=c.execute("SELECT * FROM games WHERE id=%s",(gid,)).fetchone()
    if not g or g["holat"]!="davom": return
    q=c.execute("SELECT * FROM game_questions WHERE game_id=%s AND tartib=%s",(gid,g["joriy"])).fetchone()
    if not q: return
    variantlar=_json2.loads(q["variantlar"])
    kb=InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"{'ABCD'[i]}) {v}"[:60], callback_data=f"oyin_javob:{gid}:{g['joriy']}:{i}")]
        for i,v in enumerate(variantlar)])
    players=c.execute("SELECT user_id FROM game_players WHERE game_id=%s AND kanal='bot'",(gid,)).fetchall()
    for p in players:
        try: await bot.send_message(p["user_id"],f"🎮 Savol {g['joriy']+1} · ⏱ {g['vaqt']} soniya\n\n{q['savol']}",reply_markup=kb)
        except Exception: pass

async def api_oyin_yarat(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u: return web.json_response({"ok":False})
    me=profil_qator(u["id"])
    if not me or me.get("role")!="oqituvchi" or not me.get("tasdiq"):
        return web.json_response({"ok":False,"xato":"Faqat tasdiqlangan o'qituvchi"})
    savollar=data.get("savollar") or []
    if not (1<=len(savollar)<=20): return web.json_response({"ok":False,"xato":"Savollar yo'q"})
    g=c.execute("""INSERT INTO games(teacher_id,viloyat,tuman,maktab,sinf,harf,fan,mavzu,vaqt)
        VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING id""",
        (u["id"],me["viloyat"],me["tuman"],me["maktab"],int(data["sinf"]),str(data["harf"]),
         me.get("fan") or "",str(data.get("mavzu",""))[:80],int(data.get("vaqt",20)))).fetchone()
    for i,s in enumerate(savollar):
        c.execute("INSERT INTO game_questions(game_id,tartib,savol,variantlar,togri) VALUES(%s,%s,%s,%s,%s)",
            (g["id"],i,str(s["savol"])[:500],_json2.dumps(s["variantlar"][:4],ensure_ascii=False),int(s["togri"])))
    # sinfdagilarga botda xabar: qayerda tayyor bo'lsa, o'sha yerda davom etadi
    base=os.getenv("RENDER_EXTERNAL_URL","")
    from aiogram.types import WebAppInfo
    kb=InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Tayyorman (botda)",callback_data=f"oyin_tayyor:{g['id']}")],
        [InlineKeyboardButton(text="📱 Ilovada qatnashaman",web_app=WebAppInfo(url=base+"/app"))]])
    oquvchilar=c.execute(f"""SELECT us.id FROM users us JOIN users me ON me.id=%s
        WHERE {MAKTAB_SHART} AND us.role='oquvchi' AND us.sinf=%s AND us.harf=%s""",
        (u["id"],int(data["sinf"]),str(data["harf"]))).fetchall()
    for o in oquvchilar:
        try: await bot.send_message(o["id"],
            f"🎮 Jonli o'yin boshlanmoqda!\n{me.get('fan')} · {data.get('mavzu','')}\n"
            "Qayerda qatnashsangiz, o'sha yerda davom etasiz 👇",reply_markup=kb)
        except Exception: pass
    return web.json_response({"ok":True,"id":g["id"],"taklif":len(oquvchilar)})

def oyin_holat_javob(g, uid):
    jami=c.execute("SELECT COUNT(*) soni FROM game_questions WHERE game_id=%s",(g["id"],)).fetchone()["soni"]
    players=c.execute("""SELECT gp.user_id,gp.ball,us.name,
        (SELECT COUNT(*) FROM game_answers ga WHERE ga.game_id=gp.game_id
         AND ga.user_id=gp.user_id AND ga.togri) togri_soni,
        (SELECT ga.togri FROM game_answers ga WHERE ga.game_id=gp.game_id
         AND ga.user_id=gp.user_id AND ga.tartib=%s) joriy_javob
        FROM game_players gp LEFT JOIN users us ON us.id=gp.user_id
        WHERE gp.game_id=%s ORDER BY gp.ball DESC, togri_soni DESC""",
        (g["joriy"],g["id"])).fetchall()
    for p in players:
        p["holat"]=("togri" if p["joriy_javob"] else "xato") if p["joriy_javob"] is not None else "kutilmoqda"
        del p["joriy_javob"]
    meniki=any(p["user_id"]==uid for p in players)
    for p in players: p["meniki"]=p.pop("user_id")==uid
    javob={"id":g["id"],"holat":g["holat"],"joriy":g["joriy"],"jami":jami,"vaqt":g["vaqt"],
           "fan":g["fan"],"mavzu":g["mavzu"],"sinf":f"{g['sinf']}-{g['harf']}",
           "players":players,"meniki":meniki,"oqituvchi":g["teacher_id"]==uid}
    if g["holat"]=="davom":
        q=c.execute("SELECT savol,variantlar FROM game_questions WHERE game_id=%s AND tartib=%s",
                    (g["id"],g["joriy"])).fetchone()
        if q: javob["savol"]={"savol":q["savol"],"variantlar":_json2.loads(q["variantlar"])}
        javob["javob_berdim"]=bool(c.execute(
            "SELECT 1 FROM game_answers WHERE game_id=%s AND user_id=%s AND tartib=%s",
            (g["id"],uid,g["joriy"])).fetchone())
    return javob

async def api_oyin_holat(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u: return web.json_response({})
    me=profil_qator(u["id"])
    if data.get("id"):
        g=c.execute("SELECT * FROM games WHERE id=%s",(int(data["id"]),)).fetchone()
    elif me and me.get("role")=="oqituvchi":
        g=c.execute("SELECT * FROM games WHERE teacher_id=%s AND holat!='tugadi' ORDER BY id DESC LIMIT 1",(u["id"],)).fetchone()
    elif me:
        g=c.execute("""SELECT * FROM games WHERE viloyat=%s AND lower(tuman)=lower(%s) AND maktab=%s
            AND sinf=%s AND harf=%s AND holat!='tugadi' ORDER BY id DESC LIMIT 1""",
            (me["viloyat"],me["tuman"],me["maktab"],me["sinf"],me["harf"])).fetchone()
    else: g=None
    if not g: return web.json_response({"yoq":True})
    return web.json_response(oyin_holat_javob(g,u["id"]))

async def api_oyin_tayyor(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u: return web.json_response({"ok":False})
    c.execute("""INSERT INTO game_players(game_id,user_id,kanal) VALUES(%s,%s,'miniapp')
        ON CONFLICT (game_id,user_id) DO UPDATE SET kanal='miniapp'""",(int(data["id"]),u["id"]))
    return web.json_response({"ok":True})

async def api_oyin_boshqar(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u: return web.json_response({"ok":False})
    g=c.execute("SELECT * FROM games WHERE id=%s AND teacher_id=%s",(int(data["id"]),u["id"])).fetchone()
    if not g: return web.json_response({"ok":False})
    amal=data.get("amal")
    jami=c.execute("SELECT COUNT(*) soni FROM game_questions WHERE game_id=%s",(g["id"],)).fetchone()["soni"]
    if amal=="boshla":
        c.execute("UPDATE games SET holat='davom',joriy=0 WHERE id=%s",(g["id"],))
    elif amal=="keyingi":
        if g["joriy"]+1>=jami:
            c.execute("UPDATE games SET holat='tugadi' WHERE id=%s",(g["id"],))
            players=c.execute("SELECT user_id,ball FROM game_players WHERE game_id=%s AND kanal='bot' ORDER BY ball DESC",(g["id"],)).fetchall()
            for p in players:
                try: await bot.send_message(p["user_id"],f"🏁 O'yin tugadi! Ballingiz: {p['ball']}")
                except Exception: pass
            g=c.execute("SELECT * FROM games WHERE id=%s",(g["id"],)).fetchone()
            return web.json_response(oyin_holat_javob(g,u["id"]))
        c.execute("UPDATE games SET joriy=joriy+1 WHERE id=%s",(g["id"],))
    g=c.execute("SELECT * FROM games WHERE id=%s",(g["id"],)).fetchone()
    await oyin_bot_savol(g["id"])
    return web.json_response(oyin_holat_javob(g,u["id"]))

def oyin_javob_yoz(gid,uid,tartib,tanlov):
    g=c.execute("SELECT * FROM games WHERE id=%s",(gid,)).fetchone()
    if not g or g["holat"]!="davom" or g["joriy"]!=tartib: return None
    q=c.execute("SELECT togri FROM game_questions WHERE game_id=%s AND tartib=%s",(gid,tartib)).fetchone()
    togri=bool(q and q["togri"]==tanlov)
    bor=c.execute("SELECT 1 FROM game_answers WHERE game_id=%s AND user_id=%s AND tartib=%s",(gid,uid,tartib)).fetchone()
    if bor: return None
    c.execute("INSERT INTO game_answers VALUES(%s,%s,%s,%s,%s)",(gid,uid,tartib,tanlov,togri))
    if togri: c.execute("UPDATE game_players SET ball=ball+100 WHERE game_id=%s AND user_id=%s",(gid,uid))
    return togri

async def api_oyin_javob(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u: return web.json_response({"ok":False})
    t=oyin_javob_yoz(int(data["id"]),u["id"],int(data["tartib"]),int(data["tanlov"]))
    return web.json_response({"ok":t is not None,"togri":bool(t)})

@dp.callback_query(F.data.startswith("oyin_tayyor:"))
async def cb_oyin_tayyor(cb: CallbackQuery):
    gid=int(cb.data.split(":")[1])
    c.execute("""INSERT INTO game_players(game_id,user_id,kanal) VALUES(%s,%s,'bot')
        ON CONFLICT (game_id,user_id) DO UPDATE SET kanal='bot'""",(gid,cb.from_user.id))
    g=c.execute("SELECT holat FROM games WHERE id=%s",(gid,)).fetchone()
    if g and g["holat"]=="davom":
        await cb.message.answer("✅ Davom etamiz, joriy savol 👇")
        await oyin_bot_savol_bitta(cb.from_user.id,gid)
    else:
        await cb.message.answer("✅ Tayyorsiz! O'qituvchi boshlagach savollar shu yerga keladi 🎮")
    await cb.answer()

@dp.callback_query(F.data.startswith("oyin_javob:"))
async def cb_oyin_javob(cb: CallbackQuery):
    _,gid,tartib,tanlov=cb.data.split(":")
    gid,tartib,tanlov=int(gid),int(tartib),int(tanlov)
    t=oyin_javob_yoz(gid,cb.from_user.id,tartib,tanlov)
    if t["holat"]=="otgan":
        await cb.answer("Bu savol o'tib ketgan, joriy savolni yubordim",show_alert=True)
        await oyin_bot_savol_bitta(cb.from_user.id,gid); return
    if t["holat"]=="allaqachon":
        await cb.answer("Javobingiz allaqachon qabul qilingan, o'zgartirib bo'lmaydi 🔒",show_alert=True); return
    # variantlarni belgilaymiz: to'g'risi 🟩, tanlangan xato 🟥, tugmalar qulflanadi
    q=c.execute("SELECT savol,variantlar FROM game_questions WHERE game_id=%s AND tartib=%s",(gid,tartib)).fetchone()
    if q:
        variantlar=_json2.loads(q["variantlar"])
        qatorlar=[]
        for i,v in enumerate(variantlar):
            belgi="🟩" if i==t["togri_index"] else ("🟥" if i==tanlov else "⬜")
            qatorlar.append([InlineKeyboardButton(text=f"{belgi} {'ABCD'[i]}) {v}"[:60],
                                                  callback_data="oyin_qulf")])
        sarlavha=("✅ To'g'ri! +100 ball" if t["togri"] else
                  "⏰ Vaqt tugadi, javob qabul qilinmadi" if t["holat"]=="vaqt" else "❌ Xato")
        try:
            await cb.message.edit_text(f"🎮 Savol {tartib+1}\n\n{q['savol']}\n\n{sarlavha}",
                                       reply_markup=InlineKeyboardMarkup(inline_keyboard=qatorlar))
        except Exception: pass
    await cb.answer("✅ To'g'ri! +100 ball" if t["togri"] else
                    "⏰ Vaqt tugadi" if t["holat"]=="vaqt" else "❌ Xato")

@dp.callback_query(F.data=="oyin_qulf")
async def cb_oyin_qulf(cb: CallbackQuery):
    await cb.answer("Javob qulflangan, o'zgartirib bo'lmaydi 🔒")

@dp.message(Command("oyin"))
async def cmd_oyin(m: Message):
    me=profil_qator(m.from_user.id)
    if not me: await m.answer("Avval /start"); return
    g=c.execute("""SELECT * FROM games WHERE viloyat=%s AND lower(tuman)=lower(%s) AND maktab=%s
        AND sinf=%s AND harf=%s AND holat!='tugadi' ORDER BY id DESC LIMIT 1""",
        (me["viloyat"],me["tuman"],me["maktab"],me["sinf"],me["harf"])).fetchone()
    if not g: await m.answer("Hozir sinfingiz uchun jonli o'yin yo'q 🎮"); return
    if g["holat"]=="davom" and c.execute(
            "SELECT 1 FROM game_players WHERE game_id=%s AND user_id=%s",(g["id"],m.from_user.id)).fetchone():
        await m.answer("🎮 O'yin davom etyapti, joriy savol 👇")
        await oyin_bot_savol_bitta(m.from_user.id,g["id"]); return
    kb=InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="✅ Tayyorman (botda)",callback_data=f"oyin_tayyor:{g['id']}")]])
    await m.answer(f"🎮 Jonli o'yin: {g['fan']} · {g['mavzu']}",reply_markup=kb)


# --- E'lonlar ---
c.execute("""CREATE TABLE IF NOT EXISTS announcements(id SERIAL PRIMARY KEY, teacher_id BIGINT,
    viloyat TEXT, tuman TEXT, maktab INTEGER, sinf INTEGER, harf TEXT, matn TEXT,
    sana TIMESTAMP DEFAULT NOW())""")

async def api_elon_yubor(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u: return web.json_response({"ok":False})
    me=profil_qator(u["id"])
    if not me or me.get("role")!="oqituvchi" or not me.get("tasdiq"):
        return web.json_response({"ok":False,"xato":"Faqat tasdiqlangan o'qituvchi"})
    matn=str(data.get("matn","")).strip()[:1000]
    if len(matn)<3: return web.json_response({"ok":False,"xato":"E'lon matnini yozing"})
    sinf=int(data["sinf"]); harf=str(data["harf"])
    c.execute("""INSERT INTO announcements(teacher_id,viloyat,tuman,maktab,sinf,harf,matn)
        VALUES(%s,%s,%s,%s,%s,%s,%s)""",
        (u["id"],me["viloyat"],me["tuman"],me["maktab"],sinf,harf,matn))
    oquvchilar=c.execute(f"""SELECT us.id FROM users us JOIN users me ON me.id=%s
        WHERE {MAKTAB_SHART} AND us.role='oquvchi' AND us.sinf=%s AND us.harf=%s""",
        (u["id"],sinf,harf)).fetchall()
    for o in oquvchilar:
        try: await bot.send_message(o["id"],
            f"📢 E'lon · {me.get('fan') or ''} o'qituvchisi {me.get('name')}\n\n{matn}")
        except Exception: pass
    return web.json_response({"ok":True,"soni":len(oquvchilar)})

async def api_elonlar(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u: return web.json_response({"royxat":[]})
    me=profil_qator(u["id"])
    if not me: return web.json_response({"royxat":[]})
    if me.get("role")=="oqituvchi":
        rows=c.execute("""SELECT a.matn,a.sinf,a.harf,to_char(a.sana,'DD.MM HH24:MI') vaqt
            FROM announcements a WHERE a.teacher_id=%s ORDER BY a.id DESC LIMIT 20""",(u["id"],)).fetchall()
    else:
        rows=c.execute("""SELECT a.matn,a.sinf,a.harf,us.name muallif,us.fan,
            to_char(a.sana,'DD.MM HH24:MI') vaqt FROM announcements a
            LEFT JOIN users us ON us.id=a.teacher_id
            WHERE a.viloyat=%s AND lower(a.tuman)=lower(%s) AND a.maktab=%s
            AND a.sinf=%s AND a.harf=%s ORDER BY a.id DESC LIMIT 20""",
            (me["viloyat"],me["tuman"],me["maktab"],me["sinf"],me["harf"])).fetchall()
    return web.json_response({"royxat":rows})

async def oyin_bot_savol_bitta(uid, gid):
    g=c.execute("SELECT * FROM games WHERE id=%s",(gid,)).fetchone()
    if not g or g["holat"]!="davom": return
    if c.execute("SELECT 1 FROM game_answers WHERE game_id=%s AND user_id=%s AND tartib=%s",
                 (gid,uid,g["joriy"])).fetchone():
        try: await bot.send_message(uid,"Keyingi savolni kuting, o'qituvchi o'tkazadi 🎮")
        except Exception: pass
        return
    q=c.execute("SELECT * FROM game_questions WHERE game_id=%s AND tartib=%s",(gid,g["joriy"])).fetchone()
    if not q: return
    variantlar=_json2.loads(q["variantlar"])
    kb=InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=f"{'ABCD'[i]}) {v}"[:60], callback_data=f"oyin_javob:{gid}:{g['joriy']}:{i}")]
        for i,v in enumerate(variantlar)])
    try: await bot.send_message(uid,f"🎮 Savol {g['joriy']+1} · ⏱ {g['vaqt']} soniya\n\n{q['savol']}",reply_markup=kb)
    except Exception: pass


# --- Chat reaksiya, shikoyat, spam ---
c.execute("ALTER TABLE chat_messages ADD COLUMN IF NOT EXISTS spam_until TIMESTAMP")
c.execute("""CREATE TABLE IF NOT EXISTS chat_reactions(msg_id INTEGER, user_id BIGINT,
    turi TEXT, PRIMARY KEY(msg_id,user_id))""")
c.execute("""CREATE TABLE IF NOT EXISTS chat_hidden(msg_id INTEGER, user_id BIGINT,
    PRIMARY KEY(msg_id,user_id))""")
c.execute("""CREATE TABLE IF NOT EXISTS settings(kalit TEXT PRIMARY KEY, qiymat TEXT)""")

def sozlama(kalit, standart):
    r=c.execute("SELECT qiymat FROM settings WHERE kalit=%s",(kalit,)).fetchone()
    return r["qiymat"] if r else standart

@dp.message(Command("spam_chegara"))
async def cmd_spam_chegara(m: Message):
    if not adminmi(m.from_user.id): return
    qismlar=m.text.split()
    if len(qismlar)<2:
        await m.answer(f"Hozirgi chegara: {sozlama('spam_chegara','5')} ta 👎\n"
                       f"Spam vaqti: {sozlama('spam_vaqt','1')} soat\n\n"
                       "O'zgartirish: /spam_chegara 3\nVaqt: /spam_vaqt 2")
        return
    c.execute("""INSERT INTO settings VALUES('spam_chegara',%s)
        ON CONFLICT (kalit) DO UPDATE SET qiymat=EXCLUDED.qiymat""",(qismlar[1],))
    await m.answer(f"✅ Endi {qismlar[1]} ta 👎 olgan xabar spam bo'ladi")

@dp.message(Command("spam_vaqt"))
async def cmd_spam_vaqt(m: Message):
    if not adminmi(m.from_user.id): return
    qismlar=m.text.split()
    if len(qismlar)<2:
        await m.answer(f"Hozirgi spam vaqti: {sozlama('spam_vaqt','1')} soat"); return
    c.execute("""INSERT INTO settings VALUES('spam_vaqt',%s)
        ON CONFLICT (kalit) DO UPDATE SET qiymat=EXCLUDED.qiymat""",(qismlar[1],))
    await m.answer(f"✅ Spam xabar {qismlar[1]} soat yashirin turadi")

async def api_chat_reaksiya(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u: return web.json_response({"ok":False})
    msg_id=int(data["id"]); turi=str(data.get("turi",""))
    if turi not in ("yaxshi","yomon","tushunmadim"): return web.json_response({"ok":False})
    bor=c.execute("SELECT turi FROM chat_reactions WHERE msg_id=%s AND user_id=%s",
                  (msg_id,u["id"])).fetchone()
    if bor and bor["turi"]==turi:
        c.execute("DELETE FROM chat_reactions WHERE msg_id=%s AND user_id=%s",(msg_id,u["id"]))
    else:
        c.execute("""INSERT INTO chat_reactions VALUES(%s,%s,%s)
            ON CONFLICT (msg_id,user_id) DO UPDATE SET turi=EXCLUDED.turi""",(msg_id,u["id"],turi))
    if turi=="yomon":
        soni=c.execute("SELECT COUNT(*) soni FROM chat_reactions WHERE msg_id=%s AND turi='yomon'",
                       (msg_id,)).fetchone()["soni"]
        chegara=int(sozlama("spam_chegara","5"))
        if soni>=chegara:
            vaqt=int(sozlama("spam_vaqt","1"))
            c.execute(f"UPDATE chat_messages SET spam_until=NOW()+INTERVAL '{vaqt} hours' WHERE id=%s",(msg_id,))
            msg=c.execute("SELECT text FROM chat_messages WHERE id=%s",(msg_id,)).fetchone()
            await admin_xabar(f"🚫 Chat xabari spam bo'ldi ({soni} ta 👎)\n\n{msg['text'] if msg else ''}")
    return web.json_response({"ok":True})

async def api_chat_shikoyat(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u: return web.json_response({"ok":False})
    msg_id=int(data["id"])
    c.execute("INSERT INTO chat_hidden VALUES(%s,%s) ON CONFLICT DO NOTHING",(msg_id,u["id"]))
    msg=c.execute("""SELECT cm.text,us.name muallif,cm.sinf,cm.harf,cm.maktab
        FROM chat_messages cm LEFT JOIN users us ON us.id=cm.user_id WHERE cm.id=%s""",(msg_id,)).fetchone()
    if msg:
        await admin_xabar(f"⚠️ Chat xabariga shikoyat\n\n{msg['text']}\n"
            f"Muallif: {msg['muallif']} · {msg['maktab']}-maktab {msg['sinf']}-{msg['harf']}")
    return web.json_response({"ok":True})

# ================= V16: AI buyruq, taymer, rangli javob, admin o'chirish =================
c.execute("ALTER TABLE games ADD COLUMN IF NOT EXISTS savol_boshlangan TIMESTAMP")

# --- api/me: admin belgisi ---
_eski_api_me = api_me
async def api_me(request):
    data = await request.json()
    u = tg_user(data.get("initData", ""))
    if not u: return web.json_response({})
    qator = c.execute("SELECT name,sinf,coins,role,viloyat,tuman,maktab,harf,fan,tasdiq FROM users WHERE id=%s", (u["id"],)).fetchone() or {}
    qator["admin"] = adminmi(u["id"])
    return web.json_response(qator)

# --- reyting: adminga foydalanuvchi id si ham boradi (3 nuqta uchun) ---
async def api_reyting(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u: return web.json_response({"royxat":[],"orin":0})
    me=profil_qator(u["id"]); daraja=data.get("daraja","maktab")
    if not maktab_toliqmi(me): return web.json_response({"royxat":[],"orin":0,"toliq_emas":True})
    shart={"sinf":"us.sinf=me.sinf AND us.harf=me.harf AND "+MAKTAB_SHART,
           "maktab":MAKTAB_SHART,
           "hudud":f"us.viloyat=me.viloyat AND {_tuman_norm('us.tuman')}={_tuman_norm('me.tuman')}",
           "viloyat":"us.viloyat=me.viloyat"}.get(daraja,MAKTAB_SHART)
    rows=c.execute(f"""SELECT us.name,us.coins,us.sinf,us.harf,us.maktab,us.id FROM users us
        JOIN users me ON me.id=%s WHERE {shart} AND us.role='oquvchi'
        ORDER BY us.coins DESC, us.name LIMIT 500""",(u["id"],)).fetchall()
    admin=adminmi(u["id"])
    for r in rows:
        r["meniki"]=r["id"]==u["id"]
        if admin: r["uid"]=r["id"]
        del r["id"]
    orin=c.execute(f"""SELECT COUNT(*)+1 soni FROM users us JOIN users me ON me.id=%s
        WHERE {shart} AND us.role='oquvchi' AND us.coins>me.coins""",(u["id"],)).fetchone()["soni"]
    return web.json_response({"royxat":rows,"orin":orin})

# --- admin: foydalanuvchini o'chirish (savol/chat qoladi, nomi ketadi) ---
async def api_admin_ochir(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u or not adminmi(u["id"]): return web.json_response({"ok":False,"xato":"Faqat admin"})
    uid=int(data.get("uid",0))
    if uid==u["id"]: return web.json_response({"ok":False,"xato":"O'zingizni o'chira olmaysiz"})
    bor=c.execute("SELECT name FROM users WHERE id=%s",(uid,)).fetchone()
    if not bor: return web.json_response({"ok":False,"xato":"Topilmadi"})
    for jadval in ("results","game_players","game_answers"):
        try: c.execute(f"DELETE FROM {jadval} WHERE user_id=%s",(uid,))
        except Exception: pass
    c.execute("DELETE FROM users WHERE id=%s",(uid,))
    return web.json_response({"ok":True,"name":bor["name"]})

# --- AI test: ustoz buyrug'i bilan, ortiqcha narsasiz ---
async def api_ai_test(request):
    data = await request.json(); u = tg_user(data.get("initData", ""))
    if not u: return web.json_response({"xato": "Avval bot orqali kiring."})
    fan = str(data.get("fan", "Matematika"))[:40]
    mavzu = str(data.get("mavzu", "")).strip()[:80]
    buyruq = str(data.get("buyruq", "")).strip()[:300]
    daraja = str(data.get("daraja", "O'rta"))[:20]
    oyin = str(data.get("oyin", "Oddiy test"))[:40]
    soni = max(1, min(20, int(data.get("soni", 5) or 5)))
    bugun = c.execute("SELECT COUNT(*) soni FROM ai_test_log WHERE user_id=%s AND sana::date=CURRENT_DATE",
                      (u["id"],)).fetchone()["soni"]
    if bugun >= 30 and not adminmi(u["id"]):
        return web.json_response({"xato": "Bugungi AI test limiti tugadi (30 ta). Ertaga yana o'ynaymiz 🎮"})
    sinf = int(data.get("sinf") or 0) or (c.execute("SELECT sinf FROM users WHERE id=%s", (u["id"],)).fetchone() or {}).get("sinf") or 11
    if buyruq:
        prompt = (f"Sen {sinf}-sinf uchun {fan} fanidan test tuzasan.\n"
                  f"O'qituvchining buyrug'i: \"{buyruq}\"\n"
                  "Buyruqqa aniq amal qil: mavzu, qiyinlik va uslub o'sha bo'yicha bo'lsin.\n")
    else:
        prompt = (f"Sen {sinf}-sinf o'quvchisi uchun {fan} fanidan '{mavzu or 'umumiy takrorlash'}' mavzusida test tuzasan.\n"
                  f"Daraja: {daraja}. O'yin turi: {oyin}.\n"
                  "Daraja qat'iy bo'lsin: Oson = hamma biladigan, bitta qadamda yechiladigan, sinfdan past daraja. "
                  "O'rta = shu sinf darsligi darajasida. Qiyin = o'ylantiradigan, lekin shu sinf bilimi bilan yechiladigan. "
                  "Darajadan chiqib ketma.\n")
    prompt += (f"Aniq {soni} ta savol tuz. Har savolda 4 ta variant, faqat bittasi to'g'ri. "
               "Variantlar bir-biriga yaqin, chalg'ituvchi bo'lsin. To'g'ri javob har safar har xil o'rinda bo'lsin.\n"
               "Savol oldiga tartib raqami (1. 2.) qo'yma, lekin savol ichidagi sonlar to'liq yozilsin, masalan: \"81 sonining kvadrat ildizi nechaga teng?\" Sarlavha va izoh yozma. Variantlarda A) B) yozma.\n"
               "FAQAT JSON ro'yxat qaytar, boshqa hech qanday matn yozma:\n"
               '[{"savol":"...","variantlar":["a","b","c","d"],"togri":0,"izoh":"qisqa izoh"}]\n'
               "Savol qaysi tilda kerak bo'lsa o'sha tilda, qolganini o'zbekcha yoz.")
    javob = await gemini_sora(prompt, max_token=6000)
    if not javob:
        return web.json_response({"xato": "AI hozir test tuza olmadi. Birozdan keyin urinib ko'ring."})
    javob = javob.strip()
    i, j = javob.find("["), javob.rfind("]")
    if i >= 0 and j > i: javob = javob[i:j+1]
    try:
        xom = _json.loads(javob)
        savollar = []
        for s_ in xom:
            var = [str(v).strip() for v in s_.get("variantlar", []) if str(v).strip()]
            sav = _re.sub(r"^\d+[.)]\s+", "", str(s_.get("savol", "")).strip()).strip()
            sav = matn_tozala(sav); var = [matn_tozala(v) for v in var]
            if sav.lower().startswith(("dan ","ni ","sonining","ning ")): continue
            if sav and len(var) == 4 and isinstance(s_.get("togri"), int) and 0 <= s_["togri"] < 4:
                savollar.append({"savol": sav, "variantlar": var, "togri": s_["togri"]})
        savollar = savollar[:soni]
    except Exception:
        savollar = []
    if len(savollar) < min(3, soni):
        return web.json_response({"xato": "Test tuzilmadi, buyruqni aniqroq yozib qayta urining."})
    c.execute("INSERT INTO ai_test_log(user_id) VALUES(%s)", (u["id"],))
    return web.json_response({"savollar": savollar})

# --- jonli o'yin: vaqt nazorati ---
def _oyin_qolgan(g):
    if not g.get("savol_boshlangan"): return g["vaqt"]
    r=c.execute("SELECT EXTRACT(EPOCH FROM NOW()-savol_boshlangan) otgan FROM games WHERE id=%s",(g["id"],)).fetchone()
    return max(0.0, g["vaqt"] - float(r["otgan"] or 0))

def oyin_holat_javob(g, uid):
    jami=c.execute("SELECT COUNT(*) soni FROM game_questions WHERE game_id=%s",(g["id"],)).fetchone()["soni"]
    players=c.execute("""SELECT gp.user_id,gp.ball,us.name,
        (SELECT COUNT(*) FROM game_answers ga WHERE ga.game_id=gp.game_id
         AND ga.user_id=gp.user_id AND ga.togri) togri_soni,
        (SELECT ga.togri FROM game_answers ga WHERE ga.game_id=gp.game_id
         AND ga.user_id=gp.user_id AND ga.tartib=%s) joriy_javob
        FROM game_players gp LEFT JOIN users us ON us.id=gp.user_id
        WHERE gp.game_id=%s ORDER BY gp.ball DESC, togri_soni DESC""",
        (g["joriy"],g["id"])).fetchall()
    for p in players:
        p["holat"]=("togri" if p["joriy_javob"] else "xato") if p["joriy_javob"] is not None else "kutilmoqda"
        del p["joriy_javob"]
    meniki=any(p["user_id"]==uid for p in players)
    for p in players: p["meniki"]=p.pop("user_id")==uid
    javob={"id":g["id"],"holat":g["holat"],"joriy":g["joriy"],"jami":jami,"vaqt":g["vaqt"],
           "fan":g["fan"],"mavzu":g["mavzu"],"sinf":f"{g['sinf']}-{g['harf']}",
           "players":players,"meniki":meniki,"oqituvchi":g["teacher_id"]==uid}
    if g["holat"]=="davom":
        qolgan=_oyin_qolgan(g)
        javob["qolgan"]=round(qolgan,1)
        q=c.execute("SELECT savol,variantlar,togri FROM game_questions WHERE game_id=%s AND tartib=%s",
                    (g["id"],g["joriy"])).fetchone()
        mening=c.execute("SELECT tanlov,togri FROM game_answers WHERE game_id=%s AND user_id=%s AND tartib=%s",
                         (g["id"],uid,g["joriy"])).fetchone()
        if q:
            javob["savol"]={"savol":q["savol"],"variantlar":_json2.loads(q["variantlar"])}
            # to'g'ri javob faqat javob bergandan yoki vaqt tugagandan keyin ochiladi
            if mening or qolgan<=0: javob["togri_index"]=q["togri"]
        javob["javob_berdim"]=bool(mening)
        if mening:
            javob["mening_tanlov"]=mening["tanlov"]; javob["mening_togri"]=bool(mening["togri"])
    return javob

async def api_oyin_boshqar(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u: return web.json_response({"ok":False})
    g=c.execute("SELECT * FROM games WHERE id=%s AND teacher_id=%s",(int(data["id"]),u["id"])).fetchone()
    if not g: return web.json_response({"ok":False})
    amal=data.get("amal")
    jami=c.execute("SELECT COUNT(*) soni FROM game_questions WHERE game_id=%s",(g["id"],)).fetchone()["soni"]
    if amal=="boshla":
        c.execute("UPDATE games SET holat='davom',joriy=0,savol_boshlangan=NOW() WHERE id=%s",(g["id"],))
    elif amal=="keyingi":
        if g["joriy"]+1>=jami:
            c.execute("UPDATE games SET holat='tugadi' WHERE id=%s",(g["id"],))
            players=c.execute("SELECT user_id,ball FROM game_players WHERE game_id=%s AND kanal='bot' ORDER BY ball DESC",(g["id"],)).fetchall()
            for p in players:
                try: await bot.send_message(p["user_id"],f"🏁 O'yin tugadi! Ballingiz: {p['ball']}")
                except Exception: pass
            g=c.execute("SELECT * FROM games WHERE id=%s",(g["id"],)).fetchone()
            return web.json_response(oyin_holat_javob(g,u["id"]))
        c.execute("UPDATE games SET joriy=joriy+1,savol_boshlangan=NOW() WHERE id=%s",(g["id"],))
    g=c.execute("SELECT * FROM games WHERE id=%s",(g["id"],)).fetchone()
    await oyin_bot_savol(g["id"])
    return web.json_response(oyin_holat_javob(g,u["id"]))

def oyin_javob_yoz(gid,uid,tartib,tanlov):
    g=c.execute("SELECT * FROM games WHERE id=%s",(gid,)).fetchone()
    if not g or g["holat"]!="davom" or g["joriy"]!=tartib:
        return {"holat":"otgan","togri":False,"togri_index":None}
    q=c.execute("SELECT togri FROM game_questions WHERE game_id=%s AND tartib=%s",(gid,tartib)).fetchone()
    togri_index=q["togri"] if q else None
    bor=c.execute("SELECT 1 FROM game_answers WHERE game_id=%s AND user_id=%s AND tartib=%s",(gid,uid,tartib)).fetchone()
    if bor: return {"holat":"allaqachon","togri":False,"togri_index":togri_index}
    if _oyin_qolgan(g)<=0:
        return {"holat":"vaqt","togri":False,"togri_index":togri_index}
    togri=bool(q and q["togri"]==tanlov)
    c.execute("INSERT INTO game_answers VALUES(%s,%s,%s,%s,%s)",(gid,uid,tartib,tanlov,togri))
    if togri: c.execute("UPDATE game_players SET ball=ball+100 WHERE game_id=%s AND user_id=%s",(gid,uid))
    return {"holat":"ok","togri":togri,"togri_index":togri_index}

async def api_oyin_javob(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u: return web.json_response({"ok":False})
    t=oyin_javob_yoz(int(data["id"]),u["id"],int(data["tartib"]),int(data["tanlov"]))
    return web.json_response({"ok":t["holat"]=="ok","holat":t["holat"],
                              "togri":t["togri"],"togri_index":t["togri_index"]})

V16_JS = r"""
// ===== V16 =====
// --- Reytingda admin uchun 3 nuqta: foydalanuvchini o'chirish ---
let ochiqAdminMenyu=null;
reyting=async function(){
  const r=await api('/api/reyting',{daraja:reytingDaraja});
  const el=document.getElementById('reyting'); if(!el)return;
  const sarlavha={sinf:ME.sinf+'-'+(ME.harf||'')+' sinf reytingi',maktab:(ME.maktab||'')+'-maktab reytingi',
    hudud:(ME.tuman||'Hudud')+' reytingi',viloyat:(ME.viloyat||'Viloyat')+' reytingi',umumiy:'Umumiy reyting — barcha o\'quvchilar'}[reytingDaraja];
  el.innerHTML='<b>'+esc(sarlavha)+'</b>'
    +((r.royxat||[]).map((x,i)=>{
      let menyu='';
      if(ME.admin&&x.uid&&!x.meniki){
        menyu=' <span onclick="adminMenyu('+x.uid+')" style="cursor:pointer;opacity:.55;font-weight:700;padding:0 4px">&#8942;</span>';
        if(ochiqAdminMenyu===x.uid)
          menyu+='<button class="btn alt" style="width:auto;padding:6px 12px;margin-left:6px;color:#B03A3A" onclick="adminOchir('+x.uid+',\''+esc(x.name).replace(/'/g,"\\'")+'\')">O\'chirish</button>';
      }
      return '<div class="reytingqator '+(x.meniki?'meniki':'')+'">'
      +'<span class="orin">'+(i+1)+'</span><span style="flex:1"><b>'+esc(x.name)+'</b>'+menyu
      +'<br><span class="sub">'+(x.maktab||'?')+'-maktab &middot; '+(x.sinf||'?')+'-'+esc(x.harf||'')+'</span></span>'
      +'<span class="coin">'+x.coins+'</span></div>';}).join('')||'<p class="sub">Hali hech kim yo\'q</p>')
    +'<p class="sub" style="margin-top:10px">Sizning o\'rningiz: <b>'+(r.orin||'-')+'</b></p>';
};
function adminMenyu(uid){ochiqAdminMenyu=(ochiqAdminMenyu===uid?null:uid);reyting();}
async function adminOchir(uid,ism){
  if(!confirm(ism+' o\'chirilsinmi? Reytingdan, sinfdan hamma joydan ketadi. Qayta kirsa boshidan ro\'yxatdan o\'tadi.'))return;
  const r=await api('/api/admin_ochir',{uid:uid});
  ochiqAdminMenyu=null;
  if(!r.ok){alert(r.xato||'Xato chiqdi');return;}
  alert(r.name+' o\'chirildi');
  reyting();
}

// --- O'yin yaratish: AI buyrug'i, savol soni, soniya, sinf ---
function oyinYaratEkran(){
  oqNav();
  E.innerHTML=`<h2>Jonli o'yin</h2>
  <div class="card"><b>Sinf</b><div class="row" id="oysinf" style="margin-top:10px"></div>
  <b style="display:block;margin-top:14px">Mavzu</b>
  <input id="oymavzu" placeholder="Masalan: Present Simple">
  <b>Har savolga vaqt</b><div class="row" id="oyvaqt" style="margin-top:10px"></div></div>
  <div class="card"><b>AI ga buyruq</b>
  <textarea id="oybuyruq" rows="3" style="width:100%;box-sizing:border-box" placeholder="Masalan: Ingliz tili, Present Simple mavzusida, oson qilib tuz"></textarea>
  <b style="display:block;margin-top:10px">Savol soni</b><div class="row" id="oysoni" style="margin-top:10px"></div>
  <button class="btn" id="oyaibtn" onclick="oyinAi()">AI savollarni tuzsin</button></div>
  <div class="card"><b>Qo'lda savol qo'shish</b>
  <input id="shsavol" placeholder="Savol matni">
  ${['A','B','C','D'].map((h,i)=>`<div style="display:flex;gap:8px;align-items:center">
    <button class="btn alt" id="shtogri${i}" style="flex:none;width:52px" onclick="shTogri(${i})">${h}</button>
    <input id="shvar${i}" placeholder="${h} variant${i==3?' (xohlasangiz)':''}" style="margin:6px 0"></div>`).join('')}
  <p class="sub">To'g'ri variant harfini bosing, u yashil bo'ladi. D variantni bo'sh qoldirsangiz 3 variantli savol bo'ladi.</p>
  <button class="btn" onclick="shQosh()">Savolni qo'shish</button></div>
  <div id="oysavollar"></div>
  <button class="btn" onclick="oyinYubor()">O'yinni yaratish va sinfga chaqiruv yuborish</button>`;
  window.oyTanlov={sinf:oqSinf?oqSinf.sinf:11,harf:oqSinf?oqSinf.harf:'B',vaqt:20,soni:5,daraja:'Oson'};
  oyinSavollar=[]; shablonTogri=0; oyChiz(); shTogri(0);
}
const _eskiOyChiz=oyChiz;
oyChiz=function(){
  _eskiOyChiz();
  const el=document.getElementById('oysoni');
  if(el)el.innerHTML=[3,5,10,15,20].map(n=>'<button class="btn alt '+(oyTanlov.soni==n?'sel':'')
    +'" onclick="oyTanlov.soni='+n+';oyChiz()">'+n+' ta</button>').join('');
};
async function oyinAi(){
  const buyruq=document.getElementById('oybuyruq').value.trim();
  const mavzu=document.getElementById('oymavzu').value.trim();
  if(!buyruq&&!mavzu){alert('AI ga buyruq yozing, masalan: Present Simple mavzusida oson qilib tuz');return;}
  const btn=document.getElementById('oyaibtn');
  btn.disabled=true; btn.textContent='AI tuzmoqda...';
  const r=await api('/api/ai_test',{fan:ME.fan||'Matematika',mavzu:mavzu,buyruq:buyruq,
    sinf:oyTanlov.sinf,soni:oyTanlov.soni||5,daraja:'Oson',oyin:'Oddiy test'});
  btn.disabled=false; btn.textContent='AI savollarni tuzsin';
  if(!r.savollar){alert(r.xato||'AI tuzolmadi, qayta urining');return;}
  oyinSavollar=r.savollar; oyChiz();
  alert(r.savollar.length+' ta savol tayyor. Tekshirib, pastdan o\'yinni yarating.');
}

// --- Jonli o'yin: taymer animatsiya, yashil/qizil, qulflash ---
let oyinDeadline=null, oyinKalit=null, oyinSanoq=null, oyinNatija=null;
function oyinTaymerChiz(){
  const halqa=document.getElementById('oyinhalqa'), son=document.getElementById('oyinson');
  if(!halqa||!oyinDeadline)return;
  const qolgan=Math.max(0,(oyinDeadline-Date.now())/1000);
  const jami=oyinDeadlineJami||20;
  const foiz=qolgan/jami*100;
  const rang=qolgan<=5?'#E05B5B':(qolgan<=10?'#E8A13A':'#2E9E5B');
  halqa.style.background='conic-gradient('+rang+' '+foiz+'%, #E4E4E4 '+foiz+'%)';
  if(son){son.textContent=Math.ceil(qolgan); son.style.color=rang;}
  if(qolgan<=0){
    clearInterval(oyinSanoq); oyinSanoq=null;
    document.querySelectorAll('.opt').forEach(b=>b.disabled=true);
    const y=document.getElementById('oyinvaqtjoy');
    if(y)y.innerHTML='<p class="sub" style="color:#E05B5B;font-weight:700">Vaqt tugadi</p>';
    setTimeout(()=>oyinYangila(true),600);
  }
}
let oyinDeadlineJami=20;
oyinYangila=async function(jim){
  const r=await api('/api/oyin_holat',oyinId?{id:oyinId}:{});
  const el=document.getElementById('oyinjoy'); if(!el)return;
  if(r.yoq){el.innerHTML='<div class="card"><p class="sub">Hozir sinfingiz uchun jonli o\'yin yo\'q. O\'qituvchi boshlaganda botda xabar keladi.</p></div>';return;}
  oyinId=r.id;
  const kalit=r.id+':'+r.joriy;
  if(r.holat=='davom'&&kalit!==oyinKalit){
    oyinKalit=kalit; oyinNatija=null;
    oyinDeadlineJami=r.vaqt||20;
    oyinDeadline=Date.now()+(r.qolgan!=null?r.qolgan:r.vaqt)*1000;
  }
  let h='<div class="card"><b>'+esc(r.fan||'')+' &middot; '+esc(r.mavzu||'')+'</b>'
    +'<p class="sub">'+esc(r.sinf)+' sinf &middot; '+r.jami+' savol &middot; har savolga '+r.vaqt+' soniya</p>';
  if(r.holat=='kutilmoqda'){
    h+='<p><b>Qatnashuvchilar ('+r.players.length+')</b></p>'+oyinReyting(r);
    if(r.oqituvchi)h+='<button class="btn" onclick="oyinBoshqar(\'boshla\')">O\'yinni boshlash</button>';
    else if(!r.meniki)h+='<button class="btn" onclick="oyinTayyor()">Tayyorman</button>';
    else h+='<p class="sub">Tayyorsiz. O\'qituvchi boshlashini kuting...</p>';
  }else if(r.holat=='davom'&&r.savol){
    const qolgan=r.qolgan!=null?r.qolgan:r.vaqt;
    h+='<div style="display:flex;justify-content:space-between;align-items:center">'
      +'<p class="sub">Savol '+(r.joriy+1)+' / '+r.jami+'</p>'
      +'<div id="oyinhalqa" style="width:54px;height:54px;border-radius:50%;display:flex;align-items:center;justify-content:center">'
      +'<div style="width:42px;height:42px;border-radius:50%;background:var(--card,#fff);display:flex;align-items:center;justify-content:center">'
      +'<b id="oyinson" style="font-size:19px">'+Math.ceil(qolgan)+'</b></div></div></div>'
      +'<p style="font-size:19px"><b>'+esc(r.savol.savol)+'</b></p><div id="oyinvaqtjoy"></div>';
    if(r.oqituvchi){
      const togri=r.players.filter(p=>p.holat=='togri').length;
      const xato=r.players.filter(p=>p.holat=='xato').length;
      const kut=r.players.filter(p=>p.holat=='kutilmoqda').length;
      h+='<div class="row" style="margin:10px 0">'
        +'<span class="badge" style="background:#CDEBD8">To\'g\'ri: '+togri+'</span>'
        +'<span class="badge" style="background:#F5C6C6">Xato: '+xato+'</span>'
        +'<span class="badge">Kutilmoqda: '+kut+'</span></div>'
        +oyinReyting(r)
        +'<button class="btn" onclick="oyinBoshqar(\'keyingi\')">'
        +(r.joriy+1>=r.jami?'O\'yinni yakunlash':'Keyingi savol')+'</button>';
    }else{
      const tanlov=(oyinNatija&&oyinNatija.kalit==kalit)?oyinNatija.tanlov:r.mening_tanlov;
      const togriIdx=(oyinNatija&&oyinNatija.kalit==kalit)?oyinNatija.togri_index:r.togri_index;
      const qulf=r.javob_berdim||tanlov!=null||qolgan<=0;
      h+=r.savol.variantlar.map((v,i)=>{
        let uslub='';
        if(togriIdx!=null&&i==togriIdx)uslub='background:#2E9E5B;color:#fff;border-color:#2E9E5B';
        else if(tanlov!=null&&i==tanlov)uslub='background:#E05B5B;color:#fff;border-color:#E05B5B';
        return '<button class="btn alt opt" style="'+uslub+'" '+(qulf?'disabled':'')
          +' onclick="oyinJavob('+r.joriy+','+i+')">'+'ABCD'[i]+') '+esc(v)+'</button>';
      }).join('');
      if(r.javob_berdim||tanlov!=null)
        h+='<p class="sub">'+((r.mening_togri||(oyinNatija&&oyinNatija.togri))?'To\'g\'ri! +100 ball':'Xato')
          +'. Keyingi savolni kuting...</p>'+oyinReyting(r);
      else if(qolgan<=0)
        h+='<p class="sub" style="color:#E05B5B;font-weight:700">Vaqt tugadi, javob qabul qilinmadi</p>'+oyinReyting(r);
    }
  }else if(r.holat=='tugadi'){
    h+='<p style="font-size:20px"><b>Natijalar</b></p>'+oyinReyting(r);
    if(r.oqituvchi)h+='<button class="btn alt" onclick="oqituvchi()">Panelga qaytish</button>';
  }
  el.innerHTML=h+'</div>';
  clearInterval(oyinSanoq);
  if(r.holat=='davom'){oyinTaymerChiz(); oyinSanoq=setInterval(oyinTaymerChiz,100);}
};
async function oyinJavob(tartib,tanlov){
  document.querySelectorAll('.opt').forEach(b=>b.disabled=true);
  const r=await api('/api/oyin_javob',{id:oyinId,tartib:tartib,tanlov:tanlov});
  oyinNatija={kalit:oyinKalit,tanlov:tanlov,togri_index:r.togri_index,togri:r.togri};
  if(r.holat=='vaqt')alert('Vaqt tugadi, javob qabul qilinmadi');
  oyinYangila(true);
}
"""
MINIAPP_HTML = MINIAPP_HTML.replace("boshlanish();\n</script>",
                                    V16_JS + "\nboshlanish();\n</script>")


c.execute("UPDATE users SET sinf=NULL,harf='' WHERE role IN ('oqituvchi','kutubxonachi')")
# ================= V17: Kutubxonachi, band qilish, sana, haftalik ro'yxat =================
for _ustun in ("band_sana TIMESTAMP","yetkazish_sana DATE","olingan_sana TIMESTAMP",
               "keyingi_eslatma TIMESTAMP","eslatma_soni INTEGER DEFAULT 0",
               "sharh TEXT","joy TEXT DEFAULT 'oquvchi'","viloyat TEXT","tuman TEXT","maktab INTEGER"):
    c.execute(f"ALTER TABLE books ADD COLUMN IF NOT EXISTS {_ustun}")
c.execute("""CREATE TABLE IF NOT EXISTS book_history(id SERIAL PRIMARY KEY, book_id INTEGER,
    kimdan BIGINT, kimga BIGINT, sana TIMESTAMP DEFAULT NOW())""")
# eski kitoblarga maktabni egasidan yozib qo'yamiz
c.execute("""UPDATE books b SET viloyat=us.viloyat,tuman=us.tuman,maktab=us.maktab
    FROM users us WHERE us.id=b.user_id AND b.maktab IS NULL""")

async def _xabar(uid, matn, kb=None):
    if not uid: return
    try: await bot.send_message(uid, matn, reply_markup=kb)
    except Exception: pass

def kutubxonachimi(uid):
    me=profil_qator(uid)
    return bool(me and me.get("role")=="kutubxonachi" and me.get("tasdiq"))

async def kitob_band_qil(uid, bid):
    b=c.execute("SELECT * FROM books WHERE id=%s",(bid,)).fetchone()
    if not b or b["status"]!="mavjud": return "Bu kitob hozir band yoki mavjud emas."
    if b["user_id"]==uid: return "Bu o'zingizning kitobingiz 📖"
    me=profil_qator(uid)
    if not me or me.get("role")!="oquvchi": return "Kitobni faqat o'quvchi band qiladi."
    if b.get("joy")=="kutubxona":
        c.execute("""UPDATE books SET status='kutubxonada',requested_by=%s,band_sana=NOW(),
            holat_sana=NOW() WHERE id=%s""",(uid,bid))
        return f"✅ '{b['title']}' band qilindi, kitob kutubxonada turibdi. 1 kun ichida borib oling 📚"
    c.execute("""UPDATE books SET status='band',requested_by=%s,band_sana=NOW(),
        yetkazish_sana=NULL,holat_sana=NOW() WHERE id=%s""",(uid,bid))
    kb=InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text="Bugun",callback_data=f"kitob_sana:{bid}:0"),
        InlineKeyboardButton(text="Ertaga",callback_data=f"kitob_sana:{bid}:1"),
        InlineKeyboardButton(text="Indinga",callback_data=f"kitob_sana:{bid}:2")],
        [InlineKeyboardButton(text="❌ Bera olmayman",callback_data=f"kitob_yoq:{bid}")]])
    await _xabar(b["user_id"],
        f"📖 '{b['title']}' kitobingizni {me.get('name')} ({me.get('sinf')}-{me.get('harf')}) band qildi.\n"
        "Kutubxonaga qachon olib borasiz?", kb)
    return "✅ Band qilindi! Egasi sana belgilasa, sizga xabar boradi."

async def kitob_sana_belgila(uid, bid, kun):
    b=c.execute("SELECT * FROM books WHERE id=%s",(bid,)).fetchone()
    if not b or b["user_id"]!=uid or b["status"]!="band": return "Bu band endi yo'q."
    sana=c.execute("SELECT (CURRENT_DATE + %s) sana",(kun,)).fetchone()["sana"]
    c.execute("UPDATE books SET status='yolda',yetkazish_sana=%s,holat_sana=NOW() WHERE id=%s",(sana,bid))
    await _xabar(b["requested_by"],
        f"📅 '{b['title']}' kitobi {sana.strftime('%d.%m')} kuni kutubxonada bo'ladi. "
        "O'sha kuni borib oling, kutubxonachi tasdiqlab beradi 📚")
    return f"✅ Belgilandi: {sana.strftime('%d.%m')} kuni kutubxonaga olib boring."

@dp.callback_query(F.data.startswith("kitob_sana:"))
async def cb_kitob_sana(cb: CallbackQuery):
    _,bid,kun=cb.data.split(":")
    await cb.message.answer(await kitob_sana_belgila(cb.from_user.id,int(bid),int(kun)))
    await cb.answer()

@dp.callback_query(F.data.startswith("kitob_band:"))
async def cb_kitob_band(cb: CallbackQuery):
    bid=int(cb.data.split(":")[1])
    await cb.message.answer(await kitob_band_qil(cb.from_user.id,bid))
    await cb.answer()

async def kitob_topshirildi(b):
    eski_ega, yangi_ega = b["user_id"], b["requested_by"]
    coin_xabar=""
    if not b.get("coin_berildi"):
        coin(eski_ega,10)
        coin_xabar=" +10 coin 🪙"
    c.execute("""UPDATE books SET status='yopiq',user_id=%s,requested_by=NULL,coin_berildi=TRUE,
        olingan_sana=NOW(),keyingi_eslatma=NOW()+INTERVAL '7 days',eslatma_soni=0,
        joy='oquvchi',holat_sana=NOW() WHERE id=%s""",(yangi_ega,b["id"]))
    c.execute("INSERT INTO book_history(book_id,kimdan,kimga) VALUES(%s,%s,%s)",
              (b["id"],eski_ega,yangi_ega))
    await _xabar(eski_ega,f"🤲 '{b['title']}' kitobingiz o'quvchiga yetib bordi.{coin_xabar}")
    await _xabar(yangi_ega,f"📖 '{b['title']}' endi sizniki, yoqimli o'qish! "
                           "Bir haftadan keyin taassurotingizni so'raymiz 😊")

async def kitob_muddatlar():
    # sana belgilanmadi: 1 kun
    rows=c.execute("""SELECT * FROM books WHERE status='band' AND band_sana < NOW()-INTERVAL '1 day'""").fetchall()
    for b in rows:
        c.execute("UPDATE books SET status='mavjud',requested_by=NULL,holat_sana=NOW() WHERE id=%s",(b["id"],))
        await _xabar(b["requested_by"],f"😔 '{b['title']}' egasi sana belgilamadi, band bekor bo'ldi.")
    # belgilangan sana + 1 kun o'tdi, yetib kelmadi
    rows=c.execute("""SELECT * FROM books WHERE status='yolda' AND yetkazish_sana < CURRENT_DATE-1""").fetchall()
    for b in rows:
        c.execute("UPDATE books SET status='mavjud',requested_by=NULL,yetkazish_sana=NULL,holat_sana=NOW() WHERE id=%s",(b["id"],))
        await _xabar(b["requested_by"],f"😔 '{b['title']}' belgilangan kunda kutubxonaga kelmadi, band bekor bo'ldi, kitob yana ochiq.")
        await _xabar(b["user_id"],f"📖 '{b['title']}' muddati o'tgani uchun yana ochiq holatga qaytdi.")
    # kutubxonada 1 kun turdi, olinmadi
    rows=c.execute("""SELECT * FROM books WHERE status='kutubxonada' AND holat_sana < NOW()-INTERVAL '1 day'""").fetchall()
    for b in rows:
        c.execute("UPDATE books SET status='mavjud',requested_by=NULL,joy='kutubxona',holat_sana=NOW() WHERE id=%s",(b["id"],))
        await _xabar(b["requested_by"],f"😔 '{b['title']}' ni 1 kun ichida olmadigiz, band bekor bo'ldi.")

# --- ro'yxatdan o'tish: kutubxonachi ham admin tasdig'i bilan ---
async def api_profile(request):
    data = await request.json()
    u = tg_user(data.get("initData", ""))
    if not u: return web.json_response({"ok": False})
    ism=(data.get("ism") or u.get("first_name","")).strip()[:80]
    eski=profil_qator(u["id"])
    c.execute("INSERT INTO users(id,name,sinf,role,viloyat,tuman,maktab,harf) VALUES(%s,%s,%s,%s,%s,%s,%s,%s) "
              "ON CONFLICT (id) DO UPDATE SET name=EXCLUDED.name, sinf=EXCLUDED.sinf, role=EXCLUDED.role, "
              "viloyat=EXCLUDED.viloyat, tuman=EXCLUDED.tuman, maktab=EXCLUDED.maktab, harf=EXCLUDED.harf",
              (u["id"], ism, int(data["sinf"]) if data["role"]=="oquvchi" and str(data.get("sinf","")).isdigit() else None, data["role"], (data.get("viloyat") or "")[:60],
               (data.get("tuman") or "").strip()[:60], int(data["maktab"]) if str(data.get("maktab","")).isdigit() else None,
               (data.get("harf") or "")[:3] if data["role"]=="oquvchi" else ""))
    if data.get("fan"):
        c.execute("UPDATE users SET fan=%s WHERE id=%s",(str(data["fan"])[:40],u["id"]))
    rol=data["role"]
    if rol in ("oqituvchi","kutubxonachi") and not (eski and eski.get("role")==rol and eski.get("tasdiq")):
        c.execute("UPDATE users SET tasdiq=FALSE WHERE id=%s",(u["id"],))
        kb=InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text="✅ Tasdiqlash",callback_data=f"oq_tasdiq:{u['id']}"),
            InlineKeyboardButton(text="❌ Rad etish",callback_data=f"oq_rad:{u['id']}")]])
        belgi="👩‍🏫 O'qituvchi" if rol=="oqituvchi" else "📚 Kutubxonachi"
        await admin_xabar(f"{belgi} tasdiq so'rayapti\n{ism}"
            + (f" · {data.get('fan','')} fani" if rol=="oqituvchi" else "")
            + f"\n{data.get('viloyat')} · {data.get('tuman')} · {data.get('maktab')}-maktab",kb)
    return web.json_response({"ok": True})

# --- katalog va mening kitoblarim ---
async def api_books(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    me=profil_qator(u["id"]) if u else None
    if not maktab_toliqmi(me): return web.json_response({"royxat":[]})
    rows=c.execute(f"""SELECT b.id,b.title,b.author,b.status,b.sharh,b.joy,us.name egasi,
        us.sinf egasi_sinf,us.harf egasi_harf,b.user_id,
        to_char(b.yetkazish_sana,'DD.MM') sana
        FROM books b JOIN users us ON us.id=b.user_id JOIN users me ON me.id=%s
        WHERE {MAKTAB_SHART} AND b.status IN ('mavjud','band','yolda','kutubxonada')
        ORDER BY (b.status='mavjud') DESC, b.id DESC LIMIT 50""",(u["id"],)).fetchall()
    for r in rows: r["meniki"]=r.pop("user_id")==u["id"]
    return web.json_response({"royxat":rows})

async def api_book_add(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u: return web.json_response({"ok":False})
    me=profil_qator(u["id"])
    bor=c.execute("SELECT id FROM books WHERE user_id=%s AND lower(title)=lower(%s) AND status!='yopiq'",
                  (u["id"],data["title"])).fetchone()
    if bor: return web.json_response({"ok":False,"xato":"Bu kitobni allaqachon qo'shgansiz."})
    c.execute("""INSERT INTO books(user_id,title,author,status,viloyat,tuman,maktab)
        VALUES(%s,%s,%s,'tekshiruvda',%s,%s,%s)""",
        (u["id"],data["title"][:100],data["author"][:100],
         me.get("viloyat") if me else None, me.get("tuman") if me else None, me.get("maktab") if me else None))
    return web.json_response({"ok":True})

async def api_book_request(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u: return web.json_response({"ok":False})
    javob=await kitob_band_qil(u["id"],int(data["id"]))
    return web.json_response({"ok":javob.startswith("✅"),"xabar":javob})

async def api_mening_kitoblarim(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u: return web.json_response({"royxat":[]})
    rows=c.execute("""SELECT b.id,b.title,b.author,b.status,b.sharh,b.user_id,b.requested_by,
        to_char(b.yetkazish_sana,'DD.MM') sana,
        (SELECT us.name FROM users us WHERE us.id=b.requested_by) band_qilgan,
        (SELECT us.name FROM users us JOIN book_history h ON h.kimdan=us.id
         WHERE h.book_id=b.id ORDER BY h.id DESC LIMIT 1) kimdan
        FROM books b
        WHERE b.user_id=%s OR b.id IN (SELECT book_id FROM book_history WHERE kimdan=%s)
        ORDER BY b.id DESC LIMIT 50""",(u["id"],u["id"])).fetchall()
    for r in rows:
        r["meniki"]=r.pop("user_id")==u["id"]
        r["men_band_qildim"]=r.pop("requested_by")==u["id"]
    bandlar=c.execute("""SELECT b.id,b.title,b.author,b.status,to_char(b.yetkazish_sana,'DD.MM') sana,
        us.name egasi FROM books b LEFT JOIN users us ON us.id=b.user_id
        WHERE b.requested_by=%s ORDER BY b.id DESC""",(u["id"],)).fetchall()
    return web.json_response({"royxat":rows,"bandlar":bandlar})

async def api_kitob_amal(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u: return web.json_response({"ok":False})
    b=c.execute("SELECT * FROM books WHERE id=%s",(int(data["id"]),)).fetchone()
    if not b: return web.json_response({"ok":False,"xato":"Topilmadi"})
    amal=data.get("amal")
    if amal=="ochir" and b["user_id"]==u["id"] and b["status"] in ("mavjud","tekshiruvda"):
        c.execute("DELETE FROM books WHERE id=%s",(b["id"],))
    elif amal=="qayta" and b["user_id"]==u["id"] and b["status"]=="yopiq":
        c.execute("UPDATE books SET status='mavjud',holat_sana=NOW() WHERE id=%s",(b["id"],))
    elif amal=="sharh" and b["user_id"]==u["id"]:
        c.execute("UPDATE books SET sharh=%s WHERE id=%s",(str(data.get("sharh",""))[:300],b["id"]))
    elif amal=="band_bekor" and b["requested_by"]==u["id"]:
        c.execute("""UPDATE books SET status='mavjud',requested_by=NULL,yetkazish_sana=NULL,
            holat_sana=NOW() WHERE id=%s""",(b["id"],))
        await _xabar(b["user_id"],f"📖 '{b['title']}' bandi bekor qilindi, kitob yana ochiq.")
    elif amal=="sana" and b["user_id"]==u["id"]:
        javob=await kitob_sana_belgila(u["id"],b["id"],max(0,min(2,int(data.get("kun",0)))))
        return web.json_response({"ok":javob.startswith("✅"),"xabar":javob})
    else:
        return web.json_response({"ok":False,"xato":"Bu amal hozir mumkin emas"})
    return web.json_response({"ok":True})

# --- kutubxonachi paneli ---
async def api_kutubxona(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u: return web.json_response({})
    me=profil_qator(u["id"])
    if not me or me.get("role")!="kutubxonachi": return web.json_response({"xato":"Kutubxonachi emas"})
    if not me.get("tasdiq"): return web.json_response({"tasdiq_kutilmoqda":True})
    rows=c.execute("""SELECT b.id,b.title,b.author,b.status,b.joy,
        to_char(b.yetkazish_sana,'DD.MM') sana,
        eg.name egasi,eg.sinf egasi_sinf,eg.harf egasi_harf,
        ol.name oluvchi,ol.sinf oluvchi_sinf,ol.harf oluvchi_harf
        FROM books b LEFT JOIN users eg ON eg.id=b.user_id
        LEFT JOIN users ol ON ol.id=b.requested_by
        WHERE b.viloyat=%s AND lower(b.tuman)=lower(%s) AND b.maktab=%s
        ORDER BY CASE b.status WHEN 'tekshiruvda' THEN 0 WHEN 'yolda' THEN 1
                 WHEN 'kutubxonada' THEN 2 WHEN 'band' THEN 3 ELSE 4 END, b.id DESC
        LIMIT 100""",(me["viloyat"],me["tuman"],me["maktab"])).fetchall()
    tarix=c.execute("""SELECT b.title,kimdan.name kimdan,kimga.name kimga,
        to_char(h.sana,'DD.MM') sana FROM book_history h
        JOIN books b ON b.id=h.book_id
        LEFT JOIN users kimdan ON kimdan.id=h.kimdan
        LEFT JOIN users kimga ON kimga.id=h.kimga
        WHERE b.viloyat=%s AND lower(b.tuman)=lower(%s) AND b.maktab=%s
        ORDER BY h.id DESC LIMIT 20""",(me["viloyat"],me["tuman"],me["maktab"])).fetchall()
    return web.json_response({"royxat":rows,"tarix":tarix})

async def api_kutubxona_harakat(request):
    data=await request.json(); u=tg_user(data.get("initData",""))
    if not u or not kutubxonachimi(u["id"]):
        return web.json_response({"ok":False,"xato":"Faqat tasdiqlangan kutubxonachi"})
    b=c.execute("SELECT * FROM books WHERE id=%s",(int(data["id"]),)).fetchone()
    if not b: return web.json_response({"ok":False})
    amal=data["amal"]
    if amal=="tasdiq" and b["status"]=="tekshiruvda":
        c.execute("UPDATE books SET status='mavjud',holat_sana=NOW() WHERE id=%s",(b["id"],))
        await _xabar(b["user_id"],f"✅ '{b['title']}' kitobingiz tasdiqlandi, katalogda chiqdi 📚")
    elif amal=="rad" and b["status"]=="tekshiruvda":
        c.execute("DELETE FROM books WHERE id=%s",(b["id"],))
        await _xabar(b["user_id"],f"❌ '{b['title']}' kitobi tasdiqlanmadi.")
    elif amal=="qabul" and b["status"] in ("yolda","band"):
        c.execute("UPDATE books SET status='kutubxonada',joy='kutubxona',holat_sana=NOW() WHERE id=%s",(b["id"],))
        await _xabar(b["requested_by"],f"📚 '{b['title']}' kutubxonaga keldi! 1 kun ichida borib oling.")
    elif amal=="topshir" and b["status"]=="kutubxonada":
        await kitob_topshirildi(b)
    elif amal=="qaytar" and b["status"]=="berildi":
        c.execute("UPDATE books SET status='mavjud',requested_by=NULL,holat_sana=NOW() WHERE id=%s",(b["id"],))
    else:
        return web.json_response({"ok":False,"xato":"Holat o'zgarib ketgan"})
    return web.json_response({"ok":True})

# --- haftalik eslatma va kitoblar ro'yxati ---
class KitobSharhHolat(StatesGroup):
    sharh = State()

@dp.callback_query(F.data.startswith("kitob_qayta:"))
async def cb_kitob_qayta(cb: CallbackQuery):
    bid=int(cb.data.split(":")[1])
    b=c.execute("SELECT * FROM books WHERE id=%s AND user_id=%s AND status='yopiq'",(bid,cb.from_user.id)).fetchone()
    if b:
        c.execute("UPDATE books SET status='mavjud',holat_sana=NOW() WHERE id=%s",(bid,))
        await cb.message.answer(f"📚 '{b['title']}' yana katalogda! Kimdir band qilsa xabar boradi.")
    await cb.answer()

@dp.callback_query(F.data.startswith("kitob_hali:"))
async def cb_kitob_hali(cb: CallbackQuery):
    bid=int(cb.data.split(":")[1])
    c.execute("UPDATE books SET keyingi_eslatma=NOW()+INTERVAL '7 days' WHERE id=%s AND user_id=%s",(bid,cb.from_user.id))
    await cb.message.answer("Yaxshi, bir haftadan keyin yana so'rayman 😊 Yoqimli o'qish!")
    await cb.answer()

@dp.callback_query(F.data.startswith("kitob_sharh:"))
async def cb_kitob_sharh(cb: CallbackQuery, state: FSMContext):
    bid=int(cb.data.split(":")[1])
    await state.set_state(KitobSharhHolat.sharh); await state.update_data(bid=bid)
    await cb.message.answer("Taassurotingizni yozing, kitob yonida chiqadi ✍️")
    await cb.answer()

@dp.message(KitobSharhHolat.sharh, F.text, ~F.text.startswith("/"))
async def kitob_sharh_saqlash(m: Message, state: FSMContext):
    bid=(await state.get_data()).get("bid"); await state.clear()
    c.execute("UPDATE books SET sharh=%s WHERE id=%s AND user_id=%s",(m.text[:300],bid,m.from_user.id))
    await m.answer("Rahmat! Taassurotingiz kitob yonida chiqadi 📖")

async def kitob_eslatmalar():
    rows=c.execute("""SELECT * FROM books WHERE status='yopiq' AND keyingi_eslatma<=NOW()
        AND eslatma_soni<3""").fetchall()
    for b in rows:
        kb=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="📚 O'qib bo'ldim, qayta chiqaraman",callback_data=f"kitob_qayta:{b['id']}")],
            [InlineKeyboardButton(text="✍️ Taassurotimni yozaman",callback_data=f"kitob_sharh:{b['id']}"),
             InlineKeyboardButton(text="😊 Hali o'qiyapman",callback_data=f"kitob_hali:{b['id']}")]])
        await _xabar(b["user_id"],
            f"📖 '{b['title']}' haqida taassurotlaringiz qanday? O'qib bo'ldingizmi?\n"
            "Yana kimgadir bermoqchi bo'lsangiz, kitobni qayta chiqaring 📚", kb)
        c.execute("""UPDATE books SET eslatma_soni=eslatma_soni+1,
            keyingi_eslatma=NOW()+INTERVAL '7 days' WHERE id=%s""",(b["id"],))

async def kitob_haftalik_royxat():
    kutubxonachilar=c.execute("""SELECT * FROM users WHERE role='kutubxonachi' AND tasdiq
        AND maktab IS NOT NULL""").fetchall()
    for kt in kutubxonachilar:
        kalit=f"kitob_digest:{kt['viloyat']}|{kt['tuman']}|{kt['maktab']}"
        oxirgi=sozlama(kalit,"")
        bugun=c.execute("SELECT CURRENT_DATE::text sana").fetchone()["sana"]
        if oxirgi:
            otgan=c.execute("SELECT (CURRENT_DATE-%s::date) kun",(oxirgi,)).fetchone()["kun"]
            if otgan<7: continue
        kitoblar=c.execute("""SELECT id,title,author FROM books WHERE status='mavjud'
            AND viloyat=%s AND lower(tuman)=lower(%s) AND maktab=%s
            ORDER BY id DESC LIMIT 8""",(kt["viloyat"],kt["tuman"],kt["maktab"])).fetchall()
        if not kitoblar: continue
        c.execute("""INSERT INTO settings VALUES(%s,%s)
            ON CONFLICT (kalit) DO UPDATE SET qiymat=EXCLUDED.qiymat""",(kalit,bugun))
        matn=(f"📚 Kutubxonachi {kt['name']} xabar qiladi:\n\n"
              "Maktabimizda o'qish mumkin bo'lgan kitoblar:\n"
              + "\n".join(f"{i+1}. {b['title']} — {b['author']}" for i,b in enumerate(kitoblar))
              + "\n\nQaysi birini o'qiysiz? 👇")
        kb=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=f"🙋 Men o'qiyman: {b['title']}"[:60],
                                  callback_data=f"kitob_band:{b['id']}")] for b in kitoblar])
        oquvchilar=c.execute("""SELECT id FROM users WHERE role='oquvchi' AND viloyat=%s
            AND lower(tuman)=lower(%s) AND maktab=%s""",
            (kt["viloyat"],kt["tuman"],kt["maktab"])).fetchall()
        for o in oquvchilar:
            await _xabar(o["id"],matn,kb)

async def kitob_fon_vazifa():
    import asyncio as _aio
    while True:
        try:
            await kitob_muddatlar()
            await kitob_eslatmalar()
            await kitob_haftalik_royxat()
        except Exception:
            pass
        await _aio.sleep(3600)

try:
    import asyncio as _aio2
    @dp.startup()
    async def _kitob_fon_boshla():
        _aio2.create_task(kitob_fon_vazifa())
except Exception:
    pass

V17_JS = r"""
// ===== V17: kitoblar, mening kitoblarim, kutubxonachi paneli =====
const KITOB_HOLAT={mavjud:'Ochiq',tekshiruvda:'Tekshiruvda',band:'Band qilingan',
  yolda:'Kutubxonaga keladi',kutubxonada:'Kutubxonada',yopiq:'Meniki',berildi:"O'quvchida"};
async function kitoblar(){
  document.getElementById('nav').classList.remove('hide');
  E.innerHTML=`<div style="display:flex;justify-content:space-between;align-items:center">
    <h2 style="margin:0">Kitob almashish</h2>
    <button class="btn alt" style="width:auto;padding:8px 14px" onclick="meningKitoblarim()">Mening kitoblarim</button></div>
  <p class="sub">Almashinuv maktab kutubxonasi orqali o'tadi. Kitobingizni kimdir olib o'qisa 10 coin olasiz.</p>
  <div id="royxat"><p class="sub">Yuklanmoqda...</p></div>
  <div class="card"><b>Kitob qo'shish</b>
  <input id="knom" placeholder="Kitob nomi"><input id="kmual" placeholder="Muallifi">
  <button class="btn" onclick="kitobQosh()">Qo'shish</button></div>`;
  const r=await api('/api/books',{});
  const el=document.getElementById('royxat'); if(!el)return;
  if(!r.royxat||!r.royxat.length){el.innerHTML='<div class="card"><p class="sub">Katalog bo\'sh. Birinchi bo\'lib kitob qo\'shing!</p></div>';return;}
  el.innerHTML=r.royxat.map(b=>`<div class="card"><b>${esc(b.title)}</b> — ${esc(b.author)}
    <span class="badge ${b.status=='mavjud'?'':'band'}">${KITOB_HOLAT[b.status]||b.status}${b.sana?' · '+b.sana:''}</span>
    <p class="sub">Egasi: ${esc(b.egasi||'')} · ${b.egasi_sinf||'?'}-${esc(b.egasi_harf||'')} sinf</p>
    ${b.sharh?`<p class="sub">💬 ${esc(b.sharh)}</p>`:''}
    ${b.status=='mavjud'&&!b.meniki?`<button class="btn alt" onclick="kitobSora(${b.id})">🙋 Men o'qiyman</button>`:''}
    ${b.meniki?'<p class="sub">Sizning kitobingiz</p>':''}</div>`).join('');
}
async function kitobQosh(){
  const nom=document.getElementById('knom').value.trim(), mual=document.getElementById('kmual').value.trim();
  if(!nom||!mual){alert('Nom va muallifni yozing');return;}
  const r=await api('/api/book_add',{title:nom,author:mual});
  alert(r.ok?'Kitob yuborildi! Kutubxonachi tasdiqlagach katalogda chiqadi.':(r.xato||'Xato'));
  kitoblar();
}
async function kitobSora(id){
  const r=await api('/api/book_request',{id:id});
  alert(r.xabar||(r.ok?'Band qilindi!':'Bu kitob hozir band.'));
  kitoblar();
}
async function meningKitoblarim(){
  E.innerHTML=`<div style="display:flex;justify-content:space-between;align-items:center">
    <h2 style="margin:0">Mening kitoblarim</h2>
    <button class="btn alt" style="width:auto;padding:8px 14px" onclick="kitoblar()">Katalog</button></div>
  <div id="mkjoy"><p class="sub">Yuklanmoqda...</p></div>`;
  const r=await api('/api/mening_kitoblarim',{});
  const el=document.getElementById('mkjoy'); if(!el)return;
  let h='';
  if(r.bandlar&&r.bandlar.length){
    h+='<p><b>Band qilganlarim</b></p>'+r.bandlar.map(b=>`<div class="card"><b>${esc(b.title)}</b> — ${esc(b.author)}
      <span class="badge band">${KITOB_HOLAT[b.status]||b.status}${b.sana?' · '+b.sana:''}</span>
      <p class="sub">Egasi: ${esc(b.egasi||'')}</p>
      <button class="btn alt" onclick="kitobAmal(${b.id},'band_bekor')">Bandni bekor qilish</button></div>`).join('');
  }
  h+='<p><b>Kitoblarim</b></p>'+((r.royxat||[]).map(b=>{
    let tugmalar='';
    if(b.meniki&&b.status=='band')
      tugmalar='<div class="row">'+[['0','Bugun'],['1','Ertaga'],['2','Indinga']].map(([k,t])=>
        `<button class="btn alt" onclick="kitobSana(${b.id},${k})">${t} olib boraman</button>`).join('')+'</div>';
    if(b.meniki&&(b.status=='mavjud'||b.status=='tekshiruvda'))
      tugmalar+=`<button class="btn alt" style="color:#B03A3A" onclick="kitobAmal(${b.id},'ochir')">O'chirish</button>`;
    if(b.meniki&&b.status=='yopiq')
      tugmalar+=`<input id="sharh${b.id}" placeholder="Taassurotingiz" value="${esc(b.sharh||'')}">
        <button class="btn alt" onclick="kitobSharh(${b.id})">Taassurotni saqlash</button>
        <button class="btn" onclick="kitobAmal(${b.id},'qayta')">Qayta almashinuvga chiqarish</button>`;
    return `<div class="card"><b>${esc(b.title)}</b> — ${esc(b.author)}
      <span class="badge ${b.status=='mavjud'?'':'band'}">${b.meniki?(KITOB_HOLAT[b.status]||b.status):'Berib yuborganman'}${b.sana?' · '+b.sana:''}</span>
      ${b.kimdan&&b.meniki?`<p class="sub">${esc(b.kimdan)} dan olganman</p>`:''}
      ${b.band_qilgan?`<p class="sub">Band qilgan: ${esc(b.band_qilgan)}</p>`:''}
      ${tugmalar}</div>`;}).join('')||'<div class="card"><p class="sub">Hali kitobingiz yo\'q. Katalogdan kitob qo\'shing yoki band qiling.</p></div>');
  el.innerHTML=h;
}
async function kitobAmal(id,amal){
  if(amal=='ochir'&&!confirm('Kitob o\'chirilsinmi?'))return;
  const r=await api('/api/kitob_amal',{id:id,amal:amal});
  if(!r.ok)alert(r.xato||'Xato chiqdi');
  meningKitoblarim();
}
async function kitobSana(id,kun){
  const r=await api('/api/kitob_amal',{id:id,amal:'sana',kun:kun});
  alert(r.xabar||'Belgilandi');
  meningKitoblarim();
}
async function kitobSharh(id){
  const sharh=document.getElementById('sharh'+id).value.trim();
  await api('/api/kitob_amal',{id:id,amal:'sharh',sharh:sharh});
  alert('Taassurotingiz saqlandi');
}
let ktBolim='ishlar';
async function kutubxonachi(){
  const nav=document.getElementById('nav');
  nav.innerHTML=`<button onclick="kutubxonachi()"><svg viewBox="0 0 24 24"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/></svg>Panel</button>
  <button onclick="profil()"><svg viewBox="0 0 24 24"><circle cx="12" cy="8" r="4"/><path d="M4.5 21c.9-4 3.9-6 7.5-6s6.6 2 7.5 6"/></svg>Profil</button>`;
  nav.classList.remove('hide');
  E.innerHTML=`<h2>Kutubxonachi paneli</h2><div id="kpanel"><p class="sub">Yuklanmoqda...</p></div>`;
  const r=await api('/api/kutubxona',{});
  const el=document.getElementById('kpanel'); if(!el)return;
  if(r.tasdiq_kutilmoqda){
    el.innerHTML=`<div class="card"><b>Tasdiq kutilmoqda</b>
    <p class="sub">Admin tasdiqlagach panel ochiladi. Tasdiqlanganda botda xabar keladi.</p></div>`;return;
  }
  const royxat=r.royxat||[];
  const ishlar=royxat.filter(b=>['tekshiruvda','yolda','kutubxonada','band'].includes(b.status));
  const soni={tekshiruvda:0,yolda:0,kutubxonada:0,mavjud:0,yopiq:0};
  royxat.forEach(b=>{if(soni[b.status]!=null)soni[b.status]++;});
  let h=`<div class="card"><div class="row">
    <span class="badge">Tekshiruvda: ${soni.tekshiruvda}</span>
    <span class="badge">Keladi: ${soni.yolda}</span>
    <span class="badge">Kutubxonada: ${soni.kutubxonada}</span>
    <span class="badge">Ochiq: ${soni.mavjud}</span></div></div>
  <div class="tabs">${[['ishlar','Ishlar'],['kitoblar','Maktabdagi kitoblar'],['tarix','Tarix']]
    .map(([v,t])=>`<button class="${ktBolim==v?'on':''}" onclick="ktBolim='${v}';kutubxonachi()">${t}</button>`).join('')}</div>`;
  const tugma={tekshiruvda:[['tasdiq','Tasdiqlash'],['rad','Rad etish']],
    yolda:[['qabul','Qabul qildim']],band:[['qabul','Qabul qildim']],
    kutubxonada:[['topshir','Topshirdim']],berildi:[['qaytar','Qaytarildi']]};
  const qator=b=>`<div class="card"><b>${esc(b.title)}</b> — ${esc(b.author)}
    <span class="badge ${b.status=='mavjud'?'':'band'}">${KITOB_HOLAT[b.status]||b.status}${b.sana?' · '+b.sana:''}</span>
    <p class="sub">Egasi: ${esc(b.egasi||'')} · ${b.egasi_sinf||'?'}-${esc(b.egasi_harf||'')} sinf
    ${b.oluvchi?`<br>Oluvchi: ${esc(b.oluvchi)} · ${b.oluvchi_sinf||'?'}-${esc(b.oluvchi_harf||'')} sinf`:''}</p>
    ${(tugma[b.status]||[]).map(([a,t])=>`<button class="btn alt" onclick="kitobHarakat(${b.id},'${a}')">${t}</button>`).join('')}
    </div>`;
  if(ktBolim=='ishlar')h+=ishlar.length?ishlar.map(qator).join(''):'<div class="card"><p class="sub">Hozir ish yo\'q.</p></div>';
  else if(ktBolim=='kitoblar')h+=royxat.length?royxat.map(qator).join(''):'<div class="card"><p class="sub">Kitoblar yo\'q.</p></div>';
  else h+=(r.tarix||[]).length?r.tarix.map(t=>`<div class="card"><b>${esc(t.title)}</b>
    <p class="sub">${esc(t.kimdan||'')} → ${esc(t.kimga||'')} · ${t.sana||''}</p></div>`).join('')
    :'<div class="card"><p class="sub">Hali almashinuv bo\'lmagan.</p></div>';
  el.innerHTML=h;
}
async function kitobHarakat(id,amal){
  const r=await api('/api/kutubxona_harakat',{id:id,amal:amal});
  if(!r.ok)alert(r.xato||'Xato chiqdi');
  kutubxonachi();
}
"""
MINIAPP_HTML = MINIAPP_HTML.replace("boshlanish();\n</script>",
                                    V17_JS + "\nboshlanish();\n</script>")
V18_JS = r"""
// ===== V18: sinf faqat o'quvchida, fan faqat o'qituvchida =====
const _eskiChiz=chiz;
chiz=function(){
  _eskiChiz();
  const sinfEl=document.getElementById('sinf');
  if(sinfEl)sinfEl.closest('.card').style.display=tanlov.role=='oquvchi'?'':'none';
  const fanEl=document.getElementById('rfan');
  if(fanEl)fanEl.parentElement.style.display=tanlov.role=='oqituvchi'?'':'none';
};
const _eskiSalom2=salom;
salom=function(){_eskiSalom2();chiz();};
boshlanish=async function(){
  const m=await api('/api/me',{});
  if(m)ME={...ME,...m};
  const tumanlar=TUMANLAR[ME.viloyat]||[];
  if(m&&m.maktab&&tumanlar.includes(m.tuman)&&(m.role!='oquvchi'||m.sinf))bosh();
  else salom();
};
"""
MINIAPP_HTML = MINIAPP_HTML.replace("boshlanish();\n</script>", V18_JS + "\nboshlanish();\n</script>")


def main():
    app = web.Application()
    app.router.add_get("/", health)
    app.router.add_get("/app", miniapp_sahifa)
    app.router.add_post("/api/me", api_me)
    app.router.add_post("/api/profile", api_profile)
    app.router.add_post("/api/test", api_test)
    app.router.add_post("/api/results", api_results)
    app.router.add_post("/api/teacher", api_teacher)
    app.router.add_post("/api/books", api_books)
    app.router.add_post("/api/book_add", api_book_add)
    app.router.add_post("/api/book_request", api_book_request)
    app.router.add_post("/api/savollar", api_savollar)
    app.router.add_post("/api/savol_qosh", api_savol_qosh)
    app.router.add_post("/api/javob_yoz", api_javob_yoz)
    app.router.add_post("/api/foydali", api_foydali)
    app.router.add_post("/api/reyting", api_reyting)
    app.router.add_post("/api/kutubxona", api_kutubxona)
    app.router.add_post("/api/kutubxona_harakat", api_kutubxona_harakat)
    app.router.add_post("/api/mavzu_qidir", api_mavzu_qidir)
    app.router.add_post("/api/mavzu", api_mavzu)
    app.router.add_post("/api/ai_chats", api_ai_chats)
    app.router.add_post("/api/ai_history", api_ai_history)
    app.router.add_post("/api/ai", api_ai)
    app.router.add_post("/api/ai_test", api_ai_test)
    app.router.add_post("/api/shikoyat", api_shikoyat)
    app.router.add_post("/api/chat", api_chat)
    app.router.add_post("/api/chat_ochir", api_chat_ochir)
    app.router.add_post("/api/oqituvchi", api_oqituvchi)
    app.router.add_post("/api/oyin_yarat", api_oyin_yarat)
    app.router.add_post("/api/oyin_holat", api_oyin_holat)
    app.router.add_post("/api/oyin_tayyor", api_oyin_tayyor)
    app.router.add_post("/api/oyin_boshqar", api_oyin_boshqar)
    app.router.add_post("/api/oyin_javob", api_oyin_javob)
    app.router.add_post("/api/admin_ochir", api_admin_ochir)
    app.router.add_post("/api/mening_kitoblarim", api_mening_kitoblarim)
    app.router.add_post("/api/kitob_amal", api_kitob_amal)
    app.router.add_post("/api/elon_yubor", api_elon_yubor)
    app.router.add_post("/api/elonlar", api_elonlar)
    app.router.add_post("/api/chat_reaksiya", api_chat_reaksiya)
    app.router.add_post("/api/chat_shikoyat", api_chat_shikoyat)
    app.router.add_post("/api/mavzu_rejim", api_mavzu_rejim)
    app.router.add_post("/api/mavzular_royxat", api_mavzular_royxat)
    app.router.add_post("/api/oyin_natija", api_oyin_natija)
    app.router.add_post("/api/hamyon", api_hamyon)
    app.router.add_post("/api/ragbat", api_ragbat)
    app.router.add_post("/api/admin", api_admin)
    app.router.add_post("/api/sovga", api_sovga)
    SimpleRequestHandler(dispatcher=dp, bot=bot).register(app, path="/webhook")
    setup_application(app, dp, bot=bot)
    app.on_startup.append(on_startup)
    web.run_app(app, host="0.0.0.0", port=int(os.getenv("PORT", "10000")))


# ===== V19: mavzu rejimlari, o'yin, hamyon, admin, koin qoidasi =====
c.execute("""CREATE TABLE IF NOT EXISTS hamyon(teacher_id BIGINT PRIMARY KEY, balans INT DEFAULT 0)""")
c.execute("""CREATE TABLE IF NOT EXISTS ragbat(id SERIAL PRIMARY KEY, teacher_id BIGINT, student_id BIGINT,
    miqdor INT, sabab TEXT, sana TIMESTAMP DEFAULT NOW())""")
c.execute("""CREATE TABLE IF NOT EXISTS mavzu_kesh(id SERIAL PRIMARY KEY, fan TEXT, mavzu TEXT, rejim TEXT,
    sinf INT, mazmun TEXT, sana TIMESTAMP DEFAULT NOW(), UNIQUE(fan,mavzu,rejim,sinf))""")
c.execute("""CREATE TABLE IF NOT EXISTS oyin_natija(id SERIAL PRIMARY KEY, user_id BIGINT, fan TEXT, oyin TEXT,
    daraja TEXT, togri INT, jami INT, vaqt INT, tafsilot TEXT, sana TIMESTAMP DEFAULT NOW())""")

QOSHIMCHA_ADMINLAR = {"8731054947"}  # do'st admin, huquqi asosiy admin bilan teng
def admin_ids():
    xos = (os.getenv("ADMIN_IDS", "") + "," + os.getenv("ADMIN_ID", ""))
    return {x.strip() for x in xos.split(",") if x.strip()} | QOSHIMCHA_ADMINLAR

def adminmi(uid):
    return str(uid) in admin_ids()

async def api_mavzu_rejim(request):
    data = await request.json(); u = tg_user(data.get("initData", ""))
    if not u: return web.json_response({"xato": "Avval bot orqali kiring."})
    fan = str(data.get("fan", ""))[:40]; mavzu = str(data.get("mavzu", "")).strip()[:80]
    rejim = str(data.get("rejim", "tiklash"))[:20]
    if not fan or len(mavzu) < 3: return web.json_response({"xato": "Mavzuni aniqroq yozing."})
    me = profil_qator(u["id"]) or {}
    sinf = int(me.get("sinf") or 9)
    kalit = mavzu.lower()
    row = c.execute("SELECT mazmun FROM mavzu_kesh WHERE fan=%s AND mavzu=%s AND rejim=%s AND sinf=%s",
                    (fan, kalit, rejim, sinf)).fetchone()
    if row:
        try: return web.json_response(_json.loads(row["mazmun"]))
        except Exception: pass
    shakl = {
        "tiklash": '{"tushuntirish":"...","qoida":"...","misol":"..."}',
        "qadam": '{"masala":"...","qadamlar":["1-qadam...","2-qadam..."],"javob":"..."}',
        "fakt": '{"kartalar":[{"savol":"...","javob":"..."}]}',
        "test": '{"savollar":[{"savol":"...","variantlar":["a","b","c","d"],"togri":0,"izoh":"..."}]}',
    }.get(rejim, '{"tushuntirish":"..."}')
    qosh = {"tiklash": "Qisqa tushuntirish, asosiy qoida va bitta yechilgan misol ber.",
            "qadam": "Bitta misol ol va yechimini 3-5 qadamga bo'l, har qadam alohida tushuntirilsin.",
            "fakt": "6-8 ta kartochka: savol va qisqa javob.",
            "test": "Aniq 5 ta savol, 4 variant, bittasi to'g'ri, har biriga qisqa izoh."}[rejim if rejim in shakl else "tiklash"]
    prompt = (f"Sen {sinf}-sinf o'quvchisiga {fan} fanidan '{mavzu}' mavzusini o'rgatasan.\n"
              f"Agar mavzu {fan} faniga tegishli bo'lmasa yoki juda umumiy bo'lsa, faqat shuni qaytar: "
              '{"xato":"Bu mavzu bu fanga mos emas yoki aniqroq yozing, masalan: ..."}\n'
              f"{qosh} Til sodda, o'zbekcha. FAQAT JSON qaytar:\n{shakl}")
    javob = await gemini_sora(prompt, max_token=4000)
    if not javob: return web.json_response({"xato": "AI hozir tayyorlay olmadi, birozdan keyin urinib ko'ring."})
    i, j = javob.find("{"), javob.rfind("}")
    if i < 0 or j <= i: return web.json_response({"xato": "AI javobi tushunarsiz, qayta urinib ko'ring."})
    try: mazmun = _json.loads(javob[i:j+1])
    except Exception: return web.json_response({"xato": "AI javobi tushunarsiz, qayta urinib ko'ring."})
    if not mazmun.get("xato"):
        c.execute("""INSERT INTO mavzu_kesh(fan,mavzu,rejim,sinf,mazmun) VALUES(%s,%s,%s,%s,%s)
                     ON CONFLICT(fan,mavzu,rejim,sinf) DO NOTHING""",
                  (fan, kalit, rejim, sinf, _json.dumps(mazmun, ensure_ascii=False)))
    return web.json_response(mazmun)

async def api_mavzular_royxat(request):
    data = await request.json(); u = tg_user(data.get("initData", ""))
    fan = str(data.get("fan", ""))[:40]; rejim = str(data.get("rejim", ""))[:20]
    rows = c.execute("""SELECT mavzu, COUNT(*) soni FROM mavzu_kesh WHERE fan=%s AND rejim=%s
                        GROUP BY mavzu ORDER BY soni DESC, MAX(sana) DESC LIMIT 8""", (fan, rejim)).fetchall()
    return web.json_response({"royxat": [r["mavzu"] for r in rows]})

async def api_oyin_natija(request):
    data = await request.json(); u = tg_user(data.get("initData", ""))
    if not u: return web.json_response({})
    if data.get("saqla"):
        c.execute("""INSERT INTO oyin_natija(user_id,fan,oyin,daraja,togri,jami,vaqt,tafsilot)
                     VALUES(%s,%s,%s,%s,%s,%s,%s,%s)""",
                  (u["id"], str(data.get("fan",""))[:40], str(data.get("oyin",""))[:60],
                   str(data.get("daraja",""))[:20], int(data.get("togri") or 0), int(data.get("jami") or 0),
                   int(data.get("vaqt") or 0), _json.dumps(data.get("tafsilot") or [], ensure_ascii=False)[:20000]))
        return web.json_response({"ok": True})
    if data.get("id"):
        r = c.execute("SELECT * FROM oyin_natija WHERE id=%s AND user_id=%s", (int(data["id"]), u["id"])).fetchone()
        if r:
            r["sana"] = str(r["sana"])[:16]
            try: r["tafsilot"] = _json.loads(r["tafsilot"] or "[]")
            except Exception: r["tafsilot"] = []
        return web.json_response({"natija": r})
    rows = c.execute("""SELECT id,fan,oyin,daraja,togri,jami,vaqt,sana FROM oyin_natija
                        WHERE user_id=%s ORDER BY id DESC LIMIT 15""", (u["id"],)).fetchall()
    for r in rows: r["sana"] = str(r["sana"])[:16]
    return web.json_response({"royxat": rows})

async def api_hamyon(request):
    data = await request.json(); u = tg_user(data.get("initData", ""))
    if not u: return web.json_response({})
    me = profil_qator(u["id"]) or {}
    if me.get("role") != "oqituvchi": return web.json_response({"xato": "Faqat o'qituvchi uchun."})
    h = c.execute("SELECT balans FROM hamyon WHERE teacher_id=%s", (u["id"],)).fetchone()
    sinflar = c.execute(f"""SELECT us.sinf,us.harf,COUNT(*) soni FROM users us JOIN users me ON me.id=%s
        WHERE {MAKTAB_SHART} AND us.role='oquvchi' GROUP BY us.sinf,us.harf ORDER BY us.sinf,us.harf""",
        (u["id"],)).fetchall()
    out = {"balans": (h or {}).get("balans", 0), "sinflar": sinflar, "tasdiq": bool(me.get("tasdiq"))}
    if data.get("sinf"):
        out["oquvchilar"] = c.execute(f"""SELECT us.id,us.name,us.coins FROM users us JOIN users me ON me.id=%s
            WHERE {MAKTAB_SHART} AND us.role='oquvchi' AND us.sinf=%s AND us.harf=%s ORDER BY us.name""",
            (u["id"], int(data["sinf"]), str(data.get("harf",""))[:3])).fetchall()
    return web.json_response(out)

async def api_ragbat(request):
    data = await request.json(); u = tg_user(data.get("initData", ""))
    if not u: return web.json_response({})
    me = profil_qator(u["id"]) or {}
    miqdor = int(data.get("miqdor") or 0); sabab = str(data.get("sabab", ""))[:80]
    sid = int(data.get("student_id") or 0)
    if me.get("role") != "oqituvchi" or not me.get("tasdiq"):
        return web.json_response({"xato": "Faqat tasdiqlangan o'qituvchi bera oladi."})
    if miqdor not in (5, 10, 15): return web.json_response({"xato": "Miqdor 5, 10 yoki 15 bo'ladi."})
    st = profil_qator(sid)
    if not st or st.get("role") != "oquvchi" or st.get("maktab") != me.get("maktab") or st.get("viloyat") != me.get("viloyat"):
        return web.json_response({"xato": "O'quvchi topilmadi."})
    bugun = c.execute("""SELECT COUNT(*) soni FROM ragbat WHERE teacher_id=%s AND student_id=%s
                         AND sana::date=CURRENT_DATE""", (u["id"], sid)).fetchone()["soni"]
    if bugun: return web.json_response({"xato": "Bu o'quvchiga bugun allaqachon berdingiz."})
    h = c.execute("SELECT balans FROM hamyon WHERE teacher_id=%s", (u["id"],)).fetchone()
    if not h or h["balans"] < miqdor:
        return web.json_response({"xato": "Hamyonda koin yetarli emas. Admin bilan gaplashing."})
    c.execute("UPDATE hamyon SET balans=balans-%s WHERE teacher_id=%s", (miqdor, u["id"]))
    coin(sid, miqdor)
    c.execute("INSERT INTO ragbat(teacher_id,student_id,miqdor,sabab) VALUES(%s,%s,%s,%s)",
              (u["id"], sid, miqdor, sabab))
    try:
        await bot.send_message(sid, f"🪙 O'qituvchingiz {me.get('name','')} sizga {miqdor} koin berdi!\nSabab: {sabab}")
    except Exception: pass
    return web.json_response({"ok": True, "balans": h["balans"] - miqdor})

async def api_admin(request):
    data = await request.json(); u = tg_user(data.get("initData", ""))
    if not u: return web.json_response({})
    amal = str(data.get("amal", ""))
    if amal == "kirish":
        parol = str(data.get("parol", "")).strip()
        if adminmi(u["id"]) and parol == str(u["id"]):
            return web.json_response({"ok": True})
        return web.json_response({"xato": "Parol xato yoki siz admin emassiz."})
    if not adminmi(u["id"]): return web.json_response({"xato": "Admin emassiz."})
    if amal == "hamyon_soli":
        tid = int(data.get("teacher_id") or 0); miqdor = int(data.get("miqdor") or 0)
        c.execute("""INSERT INTO hamyon(teacher_id,balans) VALUES(%s,%s)
                     ON CONFLICT(teacher_id) DO UPDATE SET balans=hamyon.balans+EXCLUDED.balans""", (tid, miqdor))
        return web.json_response({"ok": True})
    if amal == "tasdiq":
        tid = int(data.get("id") or 0)
        c.execute("UPDATE users SET tasdiq=TRUE WHERE id=%s", (tid,))
        try: await bot.send_message(tid, "✅ Admin sizni tasdiqladi! Panelingiz ochildi.")
        except Exception: pass
        return web.json_response({"ok": True})
    if amal == "nol":
        c.execute("UPDATE users SET coins=0")
        return web.json_response({"ok": True})
    oqituvchilar = c.execute("""SELECT us.id,us.name,us.fan,us.maktab,us.tuman,us.tasdiq,
        COALESCE(h.balans,0) balans FROM users us LEFT JOIN hamyon h ON h.teacher_id=us.id
        WHERE us.role='oqituvchi' ORDER BY us.tasdiq,us.name""").fetchall()
    kutub = c.execute("""SELECT id,name,maktab,tuman,tasdiq FROM users WHERE role='kutubxonachi'
                         ORDER BY tasdiq,name""").fetchall()
    tarix = c.execute("""SELECT t.name ustoz, s.name oquvchi, r.miqdor, r.sabab, r.sana
        FROM ragbat r JOIN users t ON t.id=r.teacher_id JOIN users s ON s.id=r.student_id
        ORDER BY r.id DESC LIMIT 30""").fetchall()
    for r in tarix: r["sana"] = str(r["sana"])[:16]
    jami = c.execute("SELECT COUNT(*) soni FROM users").fetchone()["soni"]
    return web.json_response({"oqituvchilar": oqituvchilar, "kutubxonachilar": kutub,
                              "tarix": tarix, "jami": jami})

V19_JS = r"""
// ===== V19 =====
const FANLAR19=["Matematika","Ona tili","Adabiyot","Ingliz tili","Rus tili","Tarix","Geografiya","Biologiya","Fizika","Kimyo","Informatika"];
const REJIM19={tiklash:"Mavzuni tiklash",qadam:"Qadam-baqadam",fakt:"Tezkor faktlar",test:"Test bilan sinash"};
let rejim19=null, fan19=null;
const _eskiBosh19=bosh;
bosh=async function(){await _eskiBosh19();
  const t=E.querySelectorAll(".tile");
  ["tiklash","qadam","fakt","test"].forEach((r,i)=>{if(t[i])t[i].onclick=()=>rejimBoshla(r);});
  natijalarChiz();
};
function rejimBoshla(r){rejim19=r;fan19=null;
  E.innerHTML="<h2>"+REJIM19[r]+"</h2><p class=sub>Fan tanlang</p><div class=grid>"+
   FANLAR19.map(f=>"<button class=tile onclick=\"fanTanla19('"+f+"')\"><b>"+f+"</b></button>").join("")+"</div>";
  window.scrollTo(0,0);
}
async function fanTanla19(f){fan19=f;
  E.innerHTML="<h2>"+REJIM19[rejim19]+"</h2><p class=sub>"+f+" · mavzuni yozing</p>"+
   "<input id=mavzu19 placeholder=\"Masalan: kasrlar, Present Simple\">"+
   "<button class=btn id=mbtn19 onclick=mavzuYubor19()>Tayyorlash</button><div id=taklif19></div><div id=mjoy19></div>";
  const r=await api("/api/mavzular_royxat",{fan:f,rejim:rejim19});
  const el=document.getElementById("taklif19");
  if(el&&r.royxat&&r.royxat.length)el.innerHTML="<p class=sub>Sinfdoshlaringiz so'ragan mavzular:</p><div class=row>"+
    r.royxat.map(m=>"<button class=\"btn alt\" onclick=\"document.getElementById('mavzu19').value='"+esc(m).replace(/'/g,"")+"';mavzuYubor19()\">"+esc(m)+"</button>").join("")+"</div>";
}
async function mavzuYubor19(){
  const mavzu=document.getElementById("mavzu19").value.trim(); if(mavzu.length<3){alert("Mavzuni aniqroq yozing");return;}
  const joy=document.getElementById("mjoy19"); joy.innerHTML="<div class=card><p class=sub>AI siz uchun tayyorlamoqda...</p></div>";
  const r=await api("/api/mavzu_rejim",{fan:fan19,mavzu:mavzu,rejim:rejim19});
  if(r.xato){joy.innerHTML="<div class=card><p>"+esc(r.xato)+"</p></div>";return;}
  if(rejim19=="tiklash")joy.innerHTML="<div class=card><b>"+esc(mavzu)+"</b><p>"+esc(r.tushuntirish||"")+"</p><p><b>Qoida:</b> "+esc(r.qoida||"")+"</p><p><b>Misol:</b> "+esc(r.misol||"")+"</p></div>";
  else if(rejim19=="qadam"){window._qadam=r.qadamlar||[];window._qadamI=0;
    joy.innerHTML="<div class=card><b>Masala:</b><p>"+esc(r.masala||"")+"</p><div id=qadamjoy></div>"+
     "<button class=btn onclick=qadamKeyingi()>Keyingi qadam</button><p class=sub id=qjavob></p></div>";
    window._qjavob=r.javob||"";}
  else if(rejim19=="fakt")joy.innerHTML=(r.kartalar||[]).map(k=>"<button class=\"btn alt\" style=text-align:left onclick=\"this.innerHTML='"+esc(k.javob||"").replace(/'/g,"")+"'\">"+esc(k.savol||"")+"</button>").join("");
  else if(rejim19=="test"){window._test19=r.savollar||[];window._testI=0;window._testT=0;testChiz19();}
}
function qadamKeyingi(){const j=document.getElementById("qadamjoy");if(!j)return;
  if(window._qadamI<window._qadam.length){j.innerHTML+="<p>"+esc(window._qadam[window._qadamI])+"</p>";window._qadamI++;}
  else document.getElementById("qjavob").textContent="Javob: "+window._qjavob;}
function testChiz19(){const joy=document.getElementById("mjoy19");const s=window._test19[window._testI];
  if(!s){joy.innerHTML="<div class=card><h2>"+window._testT+" / "+window._test19.length+"</h2></div>";return;}
  joy.innerHTML="<div class=card><p class=sub>"+(window._testI+1)+" / "+window._test19.length+"</p><b>"+esc(s.savol)+"</b>"+
   s.variantlar.map((v,i)=>"<button class=\"btn alt opt\" onclick=testJavob19(this,"+i+")>"+esc(v)+"</button>").join("")+
   "<p class=sub id=tizoh></p></div>";}
function testJavob19(btn,i){const s=window._test19[window._testI];
  btn.parentElement.querySelectorAll("button").forEach(b=>b.disabled=true);
  btn.classList.add(i==s.togri?"ok":"bad");
  if(i!=s.togri)btn.parentElement.querySelectorAll("button")[s.togri].classList.add("ok");
  else window._testT++;
  document.getElementById("tizoh").textContent=s.izoh||"";
  setTimeout(()=>{window._testI++;testChiz19();},1600);}
// --- O'yin yangilanishi ---
let oyin19={fan:null,oyin:null,daraja:null,savollar:[],i:0,togri:0,boshlandi:0,taymer:null,tafsilot:[]};
oyinlar=function(){oyin19={fan:null,oyin:null,daraja:null,savollar:[],i:0,togri:0,boshlandi:0,taymer:null,tafsilot:[]};
  E.innerHTML="<h2>O'yinlar</h2><p class=sub>Fan tanlang</p><div class=grid>"+
   FANLAR19.map(f=>"<button class=tile onclick=\"oyinFan19('"+f+"')\"><b>"+f+"</b></button>").join("")+"</div>";};
function oyinFan19(f){oyin19.fan=f;const turlar=(typeof OYINLAR!=="undefined"&&OYINLAR[f])?OYINLAR[f]:["Oddiy test","Tez javob","Mantiq"];
  E.innerHTML="<h2>"+f+"</h2><p class=sub>O'yin turini tanlang</p>"+
   turlar.map(t=>"<button class=\"btn alt\" onclick=\"oyinTur19('"+t.replace(/'/g,"")+"')\">"+t+"</button>").join("");}
function oyinTur19(t){oyin19.oyin=t;
  E.innerHTML="<h2>Daraja tanlang</h2>"+
   [["Oson","Hamma biladigan savollar"],["O'rta","Darslik darajasidagi savollar"],["Qiyin","O'ylantiradigan savollar"]]
   .map(d=>"<button class=\"btn alt\" onclick=\"oyinDaraja19('"+d[0]+"')\"><b>"+d[0]+"</b><br><span class=sub>"+d[1]+"</span></button>").join("");}
async function oyinDaraja19(d){oyin19.daraja=d;
  E.innerHTML="<div class=card><p class=sub>AI 10 ta savol tuzayapti...</p></div>";
  const r=await api("/api/ai_test",{fan:oyin19.fan,mavzu:"",daraja:d,oyin:oyin19.oyin,soni:10});
  if(!r.savollar){E.innerHTML="<div class=card><p>"+esc(r.xato||"Xato chiqdi")+"</p><button class=btn onclick=oyinlar()>Qayta urinish</button></div>";return;}
  oyin19.savollar=r.savollar;oyin19.i=0;oyin19.togri=0;oyin19.tafsilot=[];oyin19.boshlandi=Date.now();
  oyinSavol19();}
function oyinSavol19(){const s=oyin19.savollar[oyin19.i];
  if(!s){oyinYakun19();return;}
  const vaqt=oyin19.daraja=="Oson"?20:oyin19.daraja=="Qiyin"?45:30;
  E.innerHTML="<p class=sub>"+(oyin19.i+1)+" / "+oyin19.savollar.length+" · "+oyin19.fan+" · "+oyin19.daraja+"</p>"+
   "<div style=\"height:8px;background:#EEF0FA;border-radius:8px\"><div id=tchiziq style=\"height:8px;background:#5B6CFF;border-radius:8px;width:100%\"></div></div>"+
   "<div class=card><b>"+esc(s.savol)+"</b>"+
   s.variantlar.map((v,i)=>"<button class=\"btn alt opt\" onclick=oyinJavob19(this,"+i+")>"+esc(v)+"</button>").join("")+
   "<p class=sub id=oizoh></p></div>";
  let qoldi=vaqt*10;clearInterval(oyin19.taymer);
  oyin19.taymer=setInterval(()=>{qoldi--;const c=document.getElementById("tchiziq");
    if(c)c.style.width=Math.max(0,qoldi/(vaqt*10)*100)+"%";
    if(qoldi<=0){clearInterval(oyin19.taymer);oyinJavob19(null,-1);}},100);}
function oyinJavob19(btn,i){clearInterval(oyin19.taymer);const s=oyin19.savollar[oyin19.i];
  const tugmalar=E.querySelectorAll(".opt");tugmalar.forEach(b=>b.disabled=true);
  if(btn)btn.classList.add(i==s.togri?"ok":"bad");
  if(i!=s.togri&&tugmalar[s.togri])tugmalar[s.togri].classList.add("ok");
  if(i==s.togri)oyin19.togri++;
  oyin19.tafsilot.push({savol:s.savol,variantlar:s.variantlar,tanlangan:i,togri:s.togri,izoh:s.izoh||""});
  const iz=document.getElementById("oizoh");if(iz)iz.textContent=(i<0?"Vaqt tugadi. ":"")+(s.izoh||"");
  setTimeout(()=>{oyin19.i++;oyinSavol19();},1500);}
async function oyinYakun19(){const vaqt=Math.round((Date.now()-oyin19.boshlandi)/1000);
  await api("/api/oyin_natija",{saqla:1,fan:oyin19.fan,oyin:oyin19.oyin,daraja:oyin19.daraja,
    togri:oyin19.togri,jami:oyin19.savollar.length,vaqt:vaqt,tafsilot:oyin19.tafsilot});
  const xato=oyin19.tafsilot.filter(t=>t.tanlangan!=t.togri);
  E.innerHTML="<div class=card style=text-align:center><h2>"+oyin19.togri+" / "+oyin19.savollar.length+"</h2>"+
   "<p class=sub>To'g'ri: "+oyin19.togri+" · Xato: "+xato.length+" · Vaqt: "+vaqt+" soniya</p></div>"+
   (xato.length?"<h2>Xato qilingan savollar</h2>"+xato.map(t=>"<div class=card><b>"+esc(t.savol)+"</b><p class=sub>Sizning javob: "+(t.tanlangan>=0?esc(t.variantlar[t.tanlangan]):"vaqt tugadi")+"<br>To'g'ri javob: "+esc(t.variantlar[t.togri])+"</p></div>").join(""):"")+
   "<button class=btn onclick=oyinlar()>Yana o'ynash</button><button class=\"btn alt\" onclick=bosh()>Bosh sahifa</button>";}
async function natijalarChiz(){const r=await api("/api/oyin_natija",{});
  if(!r.royxat||!r.royxat.length)return;
  E.insertAdjacentHTML("beforeend","<h2>Mening natijalarim</h2>"+r.royxat.map(n=>"<button class=chatrow onclick=natijaTahlil19("+n.id+")><b>"+esc(n.fan)+" · "+esc(n.oyin)+"</b> · "+esc(n.daraja)+"<br><span class=sub>"+n.sana+" · "+n.togri+"/"+n.jami+"</span></button>").join("")); }
async function natijaTahlil19(id){const r=await api("/api/oyin_natija",{id:id});const n=r.natija;if(!n)return;
  E.innerHTML="<h2>"+esc(n.fan)+" · "+n.togri+"/"+n.jami+"</h2><p class=sub>"+esc(n.oyin)+" · "+esc(n.daraja)+" · "+n.sana+"</p>"+
   (n.tafsilot||[]).map((t,i)=>"<div class=card><b>"+(i+1)+". "+esc(t.savol)+"</b><p class=sub>Sizning javob: "+(t.tanlangan>=0?esc(t.variantlar[t.tanlangan]):"vaqt tugadi")+"<br>To'g'ri javob: "+esc(t.variantlar[t.togri])+(t.izoh?"<br>"+esc(t.izoh):"")+"</p></div>").join("")+
   "<button class=btn onclick=oyinlar()>Qayta o'ynash</button><button class=\"btn alt\" onclick=bosh()>Bosh sahifa</button>";
  window.scrollTo(0,0);}
// --- Rag'batlantirish ---
async function ragbatEkran(){const r=await api("/api/hamyon",{});
  if(r.xato){E.innerHTML="<div class=card><p>"+esc(r.xato)+"</p></div>";return;}
  E.innerHTML="<h2>Rag'batlantirish</h2><div class=card><p class=sub>Hamyondagi koin</p><h2>"+r.balans+"</h2></div>"+
   "<p class=sub>Sinf tanlang</p><div class=grid>"+
   (r.sinflar||[]).map(s=>"<button class=tile onclick=\"ragbatSinf19("+s.sinf+",'"+esc(s.harf||"")+"')\"><b>"+s.sinf+"-"+esc(s.harf||"")+"</b><span class=sub>"+s.soni+" o'quvchi</span></button>").join("")+"</div>";}
async function ragbatSinf19(sinf,harf){const r=await api("/api/hamyon",{sinf:sinf,harf:harf});
  E.innerHTML="<h2>"+sinf+"-"+harf+"</h2><p class=sub>Hamyonda: "+r.balans+" koin</p>"+
   (r.oquvchilar||[]).map(o=>"<button class=chatrow onclick=\"ragbatOquvchi19("+o.id+",'"+esc(o.name).replace(/'/g,"")+"')\"><b>"+esc(o.name)+"</b> <span class=sub>"+o.coins+" koin</span></button>").join("")+
   "<button class=\"btn alt\" onclick=ragbatEkran()>Orqaga</button>";}
function ragbatOquvchi19(id,ism){window._ragId=id;window._ragMiqdor=10;window._ragSabab="Darsda faol qatnashdi";
  E.innerHTML="<h2>"+esc(ism)+"</h2><p class=sub>Miqdor tanlang</p><div class=row>"+
   [[5,"Qatnashdi"],[10,"O'rtacha"],[15,"Juda yaxshi"]].map(m=>"<button class=\"btn alt\" onclick=\"window._ragMiqdor="+m[0]+";this.parentElement.querySelectorAll('button').forEach(b=>b.classList.remove('sel'));this.classList.add('sel')\">"+m[0]+"<br><span class=sub>"+m[1]+"</span></button>").join("")+"</div>"+
   "<p class=sub>Sabab</p>"+
   ["Darsda faol qatnashdi","Uy vazifasi zo'r","Sinfdoshiga yordam berdi","Tartibli va e'tiborli","Qo'shimcha vazifa bajardi"]
   .map(s=>"<button class=\"btn alt\" onclick=\"window._ragSabab='"+s+"';this.parentElement.querySelectorAll('.sabab').forEach(b=>b.classList.remove('sel'));this.classList.add('sel')\" >"+s+"</button>").join("")+
   "<button class=btn onclick=ragbatBer19()>Koin taqdim qilish</button><div id=ragjoy></div>";}
async function ragbatBer19(){const r=await api("/api/ragbat",{student_id:window._ragId,miqdor:window._ragMiqdor,sabab:window._ragSabab});
  const j=document.getElementById("ragjoy");
  j.innerHTML="<div class=card><p>"+(r.ok?"Berildi! Hamyonda qoldi: "+r.balans:esc(r.xato||"Xato"))+"</p></div>";}
const _eskiOqituvchi19=oqituvchi;
oqituvchi=async function(){await _eskiOqituvchi19();
  E.innerHTML+="<button class=btn onclick=ragbatEkran()>Rag'batlantirish</button>";};
// --- Admin ---
function adminKirish(){const p=prompt("Admin parolini kiriting");if(!p)return;
  api("/api/admin",{amal:"kirish",parol:p}).then(r=>{if(r.ok)adminEkran();else alert(r.xato||"Xato");});}
async function adminEkran(){const r=await api("/api/admin",{amal:"royxat"});
  if(r.xato){alert(r.xato);return;}
  E.innerHTML="<h2>Admin paneli</h2><p class=sub>Jami foydalanuvchi: "+r.jami+"</p>"+
   "<h2>O'qituvchilar</h2>"+(r.oqituvchilar||[]).map(o=>"<div class=card><b>"+esc(o.name)+"</b><p class=sub>"+esc(o.fan||"")+" · "+o.maktab+"-maktab · "+esc(o.tuman||"")+"<br>Hamyon: "+o.balans+" koin"+(o.tasdiq?"":" · tasdiq kutilmoqda")+"</p>"+
    (o.tasdiq?"<button class=\"btn alt\" onclick=adminHamyon19("+o.id+")>Hamyonga koin solish</button>":"<button class=btn onclick=adminTasdiq19("+o.id+")>Tasdiqlash</button>")+"</div>").join("")+
   "<h2>Kutubxonachilar</h2>"+(r.kutubxonachilar||[]).map(o=>"<div class=card><b>"+esc(o.name)+"</b><p class=sub>"+o.maktab+"-maktab · "+esc(o.tuman||"")+(o.tasdiq?"":" · tasdiq kutilmoqda")+"</p>"+
    (o.tasdiq?"":"<button class=btn onclick=adminTasdiq19("+o.id+")>Tasdiqlash</button>")+"</div>").join("")+
   "<h2>Koin tarixi</h2>"+((r.tarix||[]).map(t=>"<div class=card><p>"+esc(t.ustoz)+" → "+esc(t.oquvchi)+": <b>"+t.miqdor+"</b></p><p class=sub>"+esc(t.sabab||"")+" · "+t.sana+"</p></div>").join("")||"<p class=sub>Hali yo'q</p>")+
   "<button class=\"btn alt\" onclick=adminNol19()>Barcha koinlarni 0 ga qaytarish</button>";
  window.scrollTo(0,0);}
async function adminHamyon19(id){const m=prompt("Qancha koin solamiz?");if(!m)return;
  await api("/api/admin",{amal:"hamyon_soli",teacher_id:id,miqdor:parseInt(m)||0});adminEkran();}
async function adminTasdiq19(id){await api("/api/admin",{amal:"tasdiq",id:id});adminEkran();}
async function adminNol19(){if(!confirm("Hamma koinlar 0 bo'ladi. Ishonchingiz komilmi?"))return;
  await api("/api/admin",{amal:"nol"});alert("Bajarildi");}
const _eskiSalom19=salom;
salom=function(){_eskiSalom19();E.innerHTML+="<button class=\"btn alt\" onclick=adminKirish()>Admin bo'lib kirish</button>";};
const _eskiProfil19=profil;
profil=function(){_eskiProfil19();E.innerHTML+="<button class=\"btn alt\" onclick=adminKirish()>Admin bo'lib kirish</button>";};
"""
MINIAPP_HTML = MINIAPP_HTML.replace("boshlanish();\n</script>", V19_JS + "\nboshlanish();\n</script>")



# ===== V20: Sovg'a bo'limi =====
async def api_sovga(request):
    data = await request.json(); u = tg_user(data.get("initData", ""))
    if not u: return web.json_response({})
    me = profil_qator(u["id"]) or {}
    rows = c.execute(f"""SELECT us.name,us.sinf,us.harf,us.coins FROM users us JOIN users me ON me.id=%s
        WHERE {MAKTAB_SHART} AND us.role='oquvchi' ORDER BY us.coins DESC, us.name LIMIT 3""",
        (u["id"],)).fetchall()
    orin = c.execute(f"""SELECT COUNT(*)+1 orin FROM users us JOIN users me ON me.id=%s
        WHERE {MAKTAB_SHART} AND us.role='oquvchi' AND us.coins>%s""",
        (u["id"], me.get("coins") or 0)).fetchone()
    return web.json_response({"top": rows, "mening": me.get("coins") or 0,
                              "orin": (orin or {}).get("orin"), "maktab": me.get("maktab")})

V20_JS = r"""
// ===== V20: Fanlar -> Kitoblar, Savollar -> Sovg'a =====
function navTuzat20(){
  document.querySelectorAll("#nav button").forEach(b=>{
    if(b.textContent.includes("Fanlar")){b.setAttribute("onclick","kitoblar()");
      b.innerHTML=b.innerHTML.replace("Fanlar","Kitoblar");}
    if(b.textContent.includes("Savollar")){b.setAttribute("onclick","sovgaEkran()");
      b.innerHTML='<svg viewBox="0 0 24 24"><rect x="3" y="8" width="18" height="4"/><path d="M5 12v9h14v-9M12 8v13M12 8s-4 0-4-2.5S12 3 12 8zM12 8s4 0 4-2.5S12 3 12 8z"/></svg>Sovg\'a';}
  });
}
navTuzat20();
const _eskiBosh20=bosh;
bosh=async function(){await _eskiBosh20();navTuzat20();};
async function sovgaEkran(){
  document.getElementById("nav").classList.remove("hide");navTuzat20();
  E.innerHTML="<h2>Sovg'alar</h2><p class=sub>Yuklanmoqda...</p>";
  const r=await api("/api/sovga",{});
  const sovgalar=[["1-o'rin","🎧 Quloqchin"],["2-o'rin","📚 Kitob"],["3-o'rin","✏️ Kanselyariya to'plami"]];
  const medallar=["🥇","🥈","🥉"];
  E.innerHTML="<h2>Sovg'alar</h2><p class=sub>Maktab bo'yicha eng ko'p koin yig'gan 3 ta o'quvchi sovg'a bilan rag'batlantiriladi.</p>"+
   sovgalar.map((s,i)=>{const o=(r.top||[])[i];
     return "<div class=card><b>"+medallar[i]+" "+s[0]+": "+s[1]+"</b>"+
      (o?"<p class=sub>Hozir: "+esc(o.name)+" ("+(o.sinf||"?")+"-"+esc(o.harf||"")+") · "+o.coins+" koin</p>"
        :"<p class=sub>Hali hech kim yo'q</p>")+"</div>";}).join("")+
   "<div class=card><b>Sizning koiningiz: "+(r.mening||0)+"</b>"+
   (r.orin?"<p class=sub>Maktab bo'yicha o'rningiz: "+r.orin+"</p>":"")+
   "<p class=sub>Koin darsda faol qatnashsangiz o'qituvchi tomonidan beriladi. Sovg'alar ro'yxati tez orada aniqlanadi.</p></div>";
  window.scrollTo(0,0);
}
"""
MINIAPP_HTML = MINIAPP_HTML.replace("boshlanish();\n</script>", V20_JS + "\nboshlanish();\n</script>")



# ===== V21: kasr/ildiz/darajani kitobdagidek chiqarish =====
V21_JS = r"""
(function(){
 const s=document.createElement('style');
 s.textContent='.kasr{display:inline-flex;flex-direction:column;text-align:center;vertical-align:middle;margin:0 3px;line-height:1.15;font-size:.92em}'
  +'.kasr .surat{border-bottom:2px solid currentColor;padding:0 5px}'
  +'.kasr .maxraj{padding:0 5px}';
 document.head.appendChild(s);
 const eskiEsc=esc;
 esc=function(t){
  t=String(t==null?'':t);
  let h=eskiEsc(t);
  for(let i=0;i<6;i++){
   const yangi=h.replace(/\\d?frac\{([^{}]+)\}\{([^{}]+)\}/g,
     '<span class="kasr"><span class="surat">$1</span><span class="maxraj">$2</span></span>');
   if(yangi===h)break; h=yangi;
  }
  h=h.replace(/\\sqrt\{([^{}]+)\}/g,'√($1)')
     .replace(/\\neq/g,'≠').replace(/\\leq/g,'≤').replace(/\\geq/g,'≥')
     .replace(/\\cdot/g,'·').replace(/\\times/g,'×').replace(/\\pm/g,'±')
     .replace(/\^\{([0-9]+)\}/g,function(m,d){return d.replace(/\d/g,function(c){return '⁰¹²³⁴⁵⁶⁷⁸⁹'[+c];});})
     .replace(/\^([0-9nx])/g,function(m,d){return {'n':'ⁿ','x':'ˣ'}[d]||'⁰¹²³⁴⁵⁶⁷⁸⁹'[+d];})
     .replace(/\$+/g,'').replace(/\\[a-zA-Z]+/g,'');
  return h;
 };
})();
"""
MINIAPP_HTML = MINIAPP_HTML.replace("boshlanish();\n</script>", V21_JS + "\nboshlanish();\n</script>")


# ===== V22: O'rta daraja + fan rasmlari + bo'lim fonlari + kasr + dizayn =====
V22_JS = r"""
(function(){
 const st=document.createElement("style");
 st.textContent=
  "body{transition:background .4s}"+
  ".card{background:rgba(255,255,255,.92)!important;border-radius:18px!important;box-shadow:0 4px 18px rgba(30,30,80,.10);backdrop-filter:blur(4px)}"+
  ".tile{min-height:86px;border-radius:18px!important;box-shadow:0 6px 16px rgba(30,30,80,.18);font-size:17px}"+
  ".tile:active{transform:scale(.97)}"+
  "#nav{background:rgba(255,255,255,.92)!important;backdrop-filter:blur(8px);box-shadow:0 -4px 18px rgba(30,30,80,.10)}"+
  ".btn{border-radius:14px!important}"+
  ".kasr{display:inline-flex;flex-direction:column;text-align:center;vertical-align:middle;margin:0 .18em;line-height:1.25}"+
  ".kasr .sur{border-bottom:2px solid currentColor;padding:0 .4em}"+
  ".kasr .max{padding:0 .4em}";
 document.head.appendChild(st);
 const eskiEsc22=esc;
 esc=function(x){let t=eskiEsc22(String(x==null?"":x));
  t=t.replace(/\(([^()]{1,40})\)\s*\/\s*\(([^()]{1,40})\)/g,
   "<span class=kasr><span class=sur>$1</span><span class=max>$2</span></span>");
  t=t.replace(/(^|[\s=:(])(-?\d+)\/(\d+)(?=$|[\s.,;:!?)=])/g,
   "$1<span class=kasr><span class=sur>$2</span><span class=max>$3</span></span>");
  return t;};
 const U=function(id){return "https://images.unsplash.com/"+id+"?w=900&q=60&auto=format&fit=crop";};
 const FON22={bosh:U("photo-1503676260728-1c00da094a0b"),kitoblar:U("photo-1507842217343-583bb7270b66"),
  sovga:U("photo-1549465220-1a8b9238cd48"),chat:U("photo-1522202176988-66273c2fd55f"),
  ai:U("photo-1677442136019-21780ecad995"),profil:U("photo-1434030216411-0b793f4b4173"),
  reyting:U("photo-1461896836934-ffe607ba8211"),oyin:U("photo-1511512578047-dfb367046420"),
  rejim:U("photo-1456513080510-7bf3a84b82f8")};
 window.fon22=function(k){const r=FON22[k];if(!r)return;
  document.body.style.background="linear-gradient(rgba(244,246,255,.86),rgba(244,246,255,.93)),url('"+r+"') center/cover fixed";};
 function orash22(nom,kalit){const eski=window[nom];if(typeof eski!=="function")return;
  window[nom]=function(){fon22(kalit);return eski.apply(this,arguments);};}
 orash22("bosh","bosh");orash22("kitoblar","kitoblar");orash22("sovgaEkran","sovga");
 orash22("chatMenyu","chat");orash22("sinfChat","chat");orash22("aiMenyu","ai");
 orash22("aiChat","ai");orash22("profil","profil");orash22("reyting","reyting");
 const FAN_RASM22={
  "Matematika":U("photo-1509228468518-180dd4864904"),"Ona tili":U("photo-1455390582262-044cdead277a"),
  "Adabiyot":U("photo-1512820790803-83ca734da794"),"Ingliz tili":U("photo-1513635269975-59663e0ac1ad"),
  "Rus tili":U("photo-1513326738677-b964603b136d"),"Tarix":U("photo-1552832230-c0197dd311b5"),
  "Geografiya":U("photo-1451187580459-43490279c0fa"),"Biologiya":U("photo-1501004318641-b39e6451bec6"),
  "Fizika":U("photo-1507413245164-6160d8298b31"),"Kimyo":U("photo-1532187863486-abf9dbad1b69"),
  "Informatika":U("photo-1461749280684-dccba630e2f6")};
 window.fanTile22=function(f,fn){const r=FAN_RASM22[f];
  const fon=r?" style=\"background-image:linear-gradient(rgba(10,10,40,.42),rgba(10,10,40,.58)),url('"+r+"');background-size:cover;background-position:center;color:#fff;text-shadow:0 1px 5px rgba(0,0,0,.8)\"":"";
  return "<button class=tile"+fon+" onclick=\""+fn+"('"+f+"')\"><b>"+f+"</b></button>";};
 rejimBoshla=function(r){fon22("rejim");rejim19=r;fan19=null;
  E.innerHTML="<h2>"+REJIM19[r]+"</h2><p class=sub>Fan tanlang</p><div class=grid>"+
   FANLAR19.map(function(f){return fanTile22(f,"fanTanla19");}).join("")+"</div>";window.scrollTo(0,0);};
 oyinlar=function(){fon22("oyin");
  oyin19={fan:null,oyin:null,daraja:null,savollar:[],i:0,togri:0,boshlandi:0,taymer:null,tafsilot:[]};
  E.innerHTML="<h2>O'yinlar</h2><p class=sub>Fan tanlang</p><div class=grid>"+
   FANLAR19.map(function(f){return fanTile22(f,"oyinFan19");}).join("")+"</div>";window.scrollTo(0,0);};
 const DARAJA22=[["Oson","Hamma biladigan savollar"],["O'rta","Darslik darajasidagi savollar"],["Qiyin","O'ylantiradigan savollar"]];
 oyinTur19=function(t){oyin19.oyin=t;
  E.innerHTML="<h2>Daraja tanlang</h2>"+DARAJA22.map(function(d,i){
   return "<button class=\"btn alt\" onclick=\"oyinDaraja22("+i+")\"><b>"+d[0]+"</b><br><span class=sub>"+d[1]+"</span></button>";}).join("");};
 window.oyinDaraja22=function(i){oyinDaraja19(DARAJA22[i][0]);};
})();
"""
MINIAPP_HTML = MINIAPP_HTML.replace("boshlanish();\n</script>", V22_JS + "\nboshlanish();\n</script>")

if __name__ == "__main__":
    main()
