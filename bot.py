# Enhanced bot connecting full OSINT modules
import os, json, time
from pathlib import Path
from aiogram import Bot, Dispatcher, types
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.utils.keyboard import ReplyKeyboardBuilder

from osint_modules import phone_scan, email_scan, username_scan, market_scan, leaks, risk_ai
from osint_modules import social_scan, olx_parser, pwned_check, tags_store

BASE = Path(__file__).parent
DATA = BASE / "data"
USERS = DATA / "users.json"
ORDERS = DATA / "orders.json"

def load(p, default):
    if p.exists():
        return json.loads(p.read_text(encoding='utf-8'))
    p.write_text(json.dumps(default, ensure_ascii=False, indent=2), encoding='utf-8')
    return default



# admin runtime globals
work_dir = Path(__file__).parent / "data"
DEFAULT_TARIFFS = {"7d": "690", "14d": "990", "30d": "1490"}
TARIFFS = DEFAULT_TARIFFS.copy()

users = load(USERS, {})
orders = load(ORDERS, [])

TOKEN = os.getenv('TELEGRAM_TOKEN','')
ADMIN_ID = int(os.getenv('ADMIN_ID','0')) if os.getenv('ADMIN_ID') else None

bot = Bot(token=TOKEN) if TOKEN else None
dp = Dispatcher()

I18N = {'ru':{'menu':["🕵️ Профиль номера","📧 Email OSINT","🔍 Username OSINT","🔑 Проверка пароля","🛒 KZ Market OSINT","⚠ AI Риск-анализ","💳 Купить Premium","📊 Мой профиль","🆘 Поддержка"], 'welcome':'Привет!'}, 'en':{'menu':["🕵️ Phone profile","📧 Email OSINT","🔍 Username OSINT","🔑 Password check","🛒 KZ Market OSINT","⚠ AI Risk Analysis","💳 Buy Premium","📊 My Profile","🆘 Support"], 'welcome':'Welcome!'}, 'kz':{'menu':["🕵️ Нөмір профилі","📧 Email тексеру","🔍 Username тексеру","🔑 Құпиясөз тексеру","🛒 KZ Market OSINT","⚠ AI Тәуекел талдау","💳 Premium сатып алу","📊 Менің профилім","🆘 Қолдау"], 'welcome':'Қош келдіңіз!'} }

def save_users(): USERS.write_text(json.dumps(users, ensure_ascii=False, indent=2), encoding='utf-8')
def save_orders(): ORDERS.write_text(json.dumps(orders, ensure_ascii=False, indent=2), encoding='utf-8')

def main_kb(lang='ru'):
    kb = ReplyKeyboardMarkup(resize_keyboard=True)
    menu = I18N[lang]['menu']
    rows = [menu[i:i+3] for i in range(0,len(menu),3)]
    for r in rows:
        kb.row(*(KeyboardButton(t) for t in r))
    return kb

@dp.message(commands=['start'])
async def start(m: types.Message):
    kb = ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row(KeyboardButton("🇷🇺 Русский"), KeyboardButton("🇰🇿 Қазақша"), KeyboardButton("🇬🇧 English"))
    await m.answer("Choose language / Тілді таңдаңыз / Выберите язык", reply_markup=kb)

@dp.message()
async def handler(m: types.Message):
    uid = str(m.from_user.id)
    text = m.text.strip()
    # language selection
    if text in ("🇷🇺 Русский","Русский","ru"):
        users.setdefault(uid,{})
        users[uid]['language']='ru'; users[uid].setdefault('stack',[]); save_users()
        await m.answer(I18N['ru']['welcome'], reply_markup=main_kb('ru')); return
    if text in ("🇰🇿 Қазақша","Қазақша","kz"):
        users.setdefault(uid,{})
        users[uid]['language']='kz'; users[uid].setdefault('stack',[]); save_users()
        await m.answer(I18N['kz']['welcome'], reply_markup=main_kb('kz')); return
    if text in ("🇬🇧 English","English","en"):
        users.setdefault(uid,{})
        users[uid]['language']='en'; users[uid].setdefault('stack',[]); save_users()
        await m.answer(I18N['en']['welcome'], reply_markup=main_kb('en')); return

    lang = users.get(uid,{}).get('language','ru')
    menu = I18N[lang]['menu']

    # map menu
    if text == menu[0]:
        users[uid].setdefault('stack',[]); users[uid]['stack'].append('menu'); users[uid]['await']='phone'; save_users()
        await m.answer("Введите номер:", reply_markup=ReplyKeyboardMarkup(keyboard=[[KeyboardButton("⬅ Назад"), KeyboardButton("🏠 Главное меню")]], resize_keyboard=True)); return
    if text == menu[1]:
        users[uid].setdefault('stack',[]); users[uid]['stack'].append('menu'); users[uid]['await']='email'; save_users()
        await m.answer("Enter email:", reply_markup=ReplyKeyboardMarkup(keyboard=[[KeyboardButton("⬅ Назад"), KeyboardButton("🏠 Главное меню")]], resize_keyboard=True)); return
    if text == menu[2]:
        users[uid].setdefault('stack',[]); users[uid]['stack'].append('menu'); users[uid]['await']='username'; save_users()
        await m.answer("Enter username:", reply_markup=ReplyKeyboardMarkup(keyboard=[[KeyboardButton("⬅ Назад"), KeyboardButton("🏠 Главное меню")]], resize_keyboard=True)); return
    if text == menu[3]:
        users[uid].setdefault('stack',[]); users[uid]['stack'].append('menu'); users[uid]['await']='password'; save_users()
        await m.answer("Enter password (will NOT be stored):", reply_markup=ReplyKeyboardMarkup(keyboard=[[KeyboardButton("⬅ Назад"), KeyboardButton("🏠 Главное меню")]], resize_keyboard=True)); return
    if text == menu[4]:
        users[uid].setdefault('stack',[]); users[uid]['stack'].append('menu'); users[uid]['await']='market'; save_users()
        await m.answer("Enter phone/email/username to search marketplaces:", reply_markup=ReplyKeyboardMarkup(keyboard=[[KeyboardButton("⬅ Назад"), KeyboardButton("🏠 Главное меню")]], resize_keyboard=True)); return
    if text == menu[5]:
        users[uid].setdefault('stack',[]); users[uid]['stack'].append('menu'); users[uid]['await']='risk'; save_users()
        await m.answer("Enter phone/email/username for AI risk analysis:", reply_markup=ReplyKeyboardMarkup(keyboard=[[KeyboardButton("⬅ Назад"), KeyboardButton("🏠 Главное меню")]], resize_keyboard=True)); return
    if text == menu[6]:
        await m.answer("Choose plan:\\n⭐ 7 days — 690 ₸\\n🔥 14 days — 990 ₸\\n👑 30 days — 1490 ₸", reply_markup=ReplyKeyboardMarkup(keyboard=[[KeyboardButton("⭐ 7 дней — 690 ₸"), KeyboardButton("🔥 14 дней — 990 ₸")],[KeyboardButton("👑 30 дней — 1490 ₸")],[KeyboardButton("⬅ Назад"), KeyboardButton("🏠 Главное меню")]], resize_keyboard=True)); return
    if text.startswith("⭐") or text.startswith("🔥") or text.startswith("👑"):
        plan = text; orders.append({'user':uid,'plan':plan,'status':'pending','ts':int(time.time())}); save_orders()
        if ADMIN_ID: 
            try:
                bot.send_message(ADMIN_ID, f"New order: {uid} - {plan}")
            except: pass
        await m.answer("Order created. Press 'I paid' and notify admin.", reply_markup=main_kb(lang)); return
    if text == menu[7]:
        u = users.get(uid,{}); premium = u.get('premium',0); days = (premium - int(time.time()))//86400 if premium and premium>int(time.time()) else 0
        await m.answer(f"Status: {'Premium' if days>0 else 'Free'}\\nDays left: {days}", reply_markup=main_kb(lang)); return
    if text == menu[8]:
        await m.answer("Support: @yourusername", reply_markup=ReplyKeyboardMarkup(keyboard=[[KeyboardButton("🏠 Главное меню"), KeyboardButton("🆘 Поддержка")]], resize_keyboard=True)); return

    # navigation
    if text in ("⬅ Назад","⬅ Back","⬅ Артқа"):
        st = users.get(uid,{}).get('stack',[])
        if st:
            st.pop(); users[uid]['stack']=st; save_users()
        await m.answer("Returned.", reply_markup=main_kb(lang)); return
    if text in ("🏠 Главное меню","🏠 Main menu","🏠 Негізгі меню"):
        await m.answer(I18N[lang]['welcome'], reply_markup=main_kb(lang)); return

    # awaiting handlers
    awaiting = users.get(uid,{}).get('await')
    if awaiting:
        val = text.strip()
        if awaiting == 'phone':
            await m.answer("⏳ Searching...")
            rep = phone_scan.report_phone(val)
            # get market details via olx parser and social via social_scan
            markets = olx_parser.search_olx(val)[:5]
            socials = social_scan.scan_username(val) if val.isalpha() else {'found':[]}
            tags = tags_store.get_tags(val)
            msg = f"📞 {val}\\nMarkets: {len(markets)} hits\\nSocials: {len(socials.get('found',[]))}\\nTags: {len(tags)}\\nSummary: {rep.get('summary')}"
            await m.answer(msg, reply_markup=main_kb(lang))
            users[uid]['await']=None; save_users(); return
        if awaiting == 'email':
            await m.answer("⏳ Searching...")
            rep = email_scan.report_email(val)
            breaches = rep.get('breaches',[])
            msg = f"📧 {rep.get('email')}\\nBreaches: {len(breaches)}\\nSummary: {rep.get('summary')}"
            await m.answer(msg, reply_markup=main_kb(lang))
            users[uid]['await']=None; save_users(); return
        if awaiting == 'username':
            await m.answer("⏳ Searching...")
            rep = social_scan.scan_username(val)
            msg = f"🔍 {val}\\nFound on: " + ", ".join([f['service'] for f in rep.get('found',[])]) 
            await m.answer(msg, reply_markup=main_kb(lang))
            users[uid]['await']=None; save_users(); return
        if awaiting == 'password':
            await m.answer("⏳ Checking password...")
            res = pwned_check.check_password(val)
            msg = f"🔑 Found: {res.get('found')} - Count: {res.get('count')}"
            await m.answer(msg, reply_markup=main_kb(lang))
            users[uid]['await']=None; save_users(); return
        if awaiting == 'market':
            await m.answer("⏳ Searching marketplaces...")
            rep = market_scan.report_market(val)
            msg = f"🛒 OLX hits: {len(rep.get('olx',[]))}"
            await m.answer(msg, reply_markup=main_kb(lang))
            users[uid]['await']=None; save_users(); return
        if awaiting == 'risk':
            await m.answer("⏳ Calculating risk...")
            ph = phone_scan.report_phone(val)
            em = email_scan.report_email(val)
            un = social_scan.scan_username(val) if val.isalpha() else {'found':[]}
            profile = {'breaches': em.get('breaches',[]), 'market_hits': ph.get('market_hits',[]), 'socials': un.get('found',[])}
            risk = risk_ai.score_profile(profile)
            msg = f\"⚠ Risk score: {risk['score']}\\nReasons: {', '.join(risk['reasons'])}\"
            await m.answer(msg, reply_markup=main_kb(lang))
            users[uid]['await']=None; save_users(); return

    await m.answer(\"I didn't understand. Use the menu.\", reply_markup=main_kb(lang))

@dp.message(commands=['admin'])
async def admin_cmd(m: types.Message):
    if ADMIN_ID and m.from_user.id==ADMIN_ID:
        text='Orders:\\n'+\"\\n\".join([f\"{i+1}. {o['user']} - {o['plan']} - {o['status']}\" for i,o in enumerate(orders)])
        await m.answer(text)

def main():
    if not TOKEN:
        print('Set TELEGRAM_TOKEN and ADMIN_ID env vars')
        return
    import asyncio
    async def run():
        await dp.start_polling(Bot(token=TOKEN))
    asyncio.run(run())

if __name__=='__main__':
    main()


# --- ADMIN PANEL UPGRADE ---
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

@dp.message(commands=['admin'])
async def admin_start(m):
    if m.from_user.id != ADMIN_ID:
        return
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("📬 Заявки", callback_data="admin_orders"))
    await m.answer("🛠 Админ-панель", reply_markup=kb)

@dp.callback_query(lambda c: c.data == "admin_orders")
async def admin_orders(c):
    if c.from_user.id != ADMIN_ID: return
    if not orders:
        await c.message.answer("📭 Заявок нет")
        return
    for idx,o in enumerate(orders):
        kb = InlineKeyboardMarkup()
        kb.add(
            InlineKeyboardButton("✔ Одобрить", callback_data=f"approve_{idx}"),
            InlineKeyboardButton("❌ Отклонить", callback_data=f"reject_{idx}")
        )
        await c.message.answer(f"Заявка #{idx+1}\nUser: {o['user']}\nПлан: {o['plan']}", reply_markup=kb)

@dp.callback_query(lambda c: c.data.startswith("approve_"))
async def approve(c):
    if c.from_user.id != ADMIN_ID: return
    idx = int(c.data.split("_")[1])
    o = orders[idx]
    uid = o['user']
    plan = o['plan']
    sec = 7*86400 if "7" in plan else 14*86400 if "14" in plan else 30*86400
    users.setdefault(uid,{})
    users[uid]['premium'] = int(time.time()) + sec
    USERS.write_text(json.dumps(users,ensure_ascii=False,indent=2))
    del orders[idx]
    ORDERS.write_text(json.dumps(orders,ensure_ascii=False,indent=2))
    try: await bot.send_message(int(uid),"🎉 Вам выдан PREMIUM!")
    except: pass
    await c.message.answer("✔ Готово")

@dp.callback_query(lambda c: c.data.startswith("reject_"))
async def reject(c):
    if c.from_user.id != ADMIN_ID: return
    idx = int(c.data.split("_")[1])
    del orders[idx]
    ORDERS.write_text(json.dumps(orders,ensure_ascii=False,indent=2))
    await c.message.answer("❌ Удалено")



# --- FULL ADMIN FEATURES ADDED ---
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
import csv
# Admin: view users, give premium, ban/unban, export, stats, deepscan, manage tariffs

def format_user(uid, udata):
    premium = udata.get('premium',0)
    now = int(time.time())
    days = (premium - now)//86400 if premium and premium>now else 0
    trials = udata.get('trials',{})
    banned = udata.get('banned', False)
    return f"User: {uid}\\nPremium days: {days}\\nTrials: {trials}\\nBanned: {banned}"

@dp.callback_query(lambda c: c.data == "admin_users")
async def admin_users(c: types.CallbackQuery):
    if c.from_user.id != ADMIN_ID: return
    if not users:
        await c.message.answer("No users")
        return
    for uid, udata in list(users.items())[:50]:  # show first 50 to avoid long spam
        kb = InlineKeyboardMarkup()
        kb.add(InlineKeyboardButton("⭐ Give Premium", callback_data=f"give_{uid}"),
               InlineKeyboardButton("⛔ Ban/Unban", callback_data=f"ban_{uid}"))
        await c.message.answer(format_user(uid, udata), reply_markup=kb)

@dp.callback_query(lambda c: c.data.startswith("give_"))
async def admin_give(c: types.CallbackQuery):
    if c.from_user.id != ADMIN_ID: return
    uid = c.data.split("_",1)[1]
    # give default 30 days
    users.setdefault(uid,{})
    users[uid]['premium'] = int(time.time()) + 30*86400
    save_users()
    try: await bot.send_message(int(uid), "Admin granted you PREMIUM for 30 days.")
    except: pass
    await c.message.answer("Premium given.")

@dp.callback_query(lambda c: c.data.startswith("ban_"))
async def admin_ban(c: types.CallbackQuery):
    if c.from_user.id != ADMIN_ID: return
    uid = c.data.split("_",1)[1]
    users.setdefault(uid,{})
    users[uid]['banned'] = not users[uid].get('banned', False)
    save_users()
    await c.message.answer(f"User {uid} ban toggled -> {users[uid]['banned']}")

@dp.callback_query(lambda c: c.data == "admin_export")
async def admin_export(c: types.CallbackQuery):
    if c.from_user.id != ADMIN_ID: return
    # export users.json to CSV and send as file
    csv_path = work_dir / "users_export.csv"
    with open(csv_path, "w", newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(["uid","data_json"])
        for uid,ud in users.items():
            w.writerow([uid, json.dumps(ud, ensure_ascii=False)])
    await c.message.answer_document(open(csv_path, "rb"))

@dp.callback_query(lambda c: c.data == "admin_stats")
async def admin_stats(c: types.CallbackQuery):
    if c.from_user.id != ADMIN_ID: return
    total_users = len(users)
    total_orders = len(orders)
    premium_count = sum(1 for u in users.values() if u.get('premium',0) > int(time.time()))
    txt = f"Stats:\\nTotal users: {total_users}\\nTotal orders: {total_orders}\\nPremium active: {premium_count}"
    await c.message.answer(txt)

@dp.callback_query(lambda c: c.data == "admin_deepscan")
async def admin_deepscan(c: types.CallbackQuery):
    if c.from_user.id != ADMIN_ID: return
    # deep scan stub: ask for target in chat reply - simplified implementation
    await c.message.answer("Reply to this message with the phone/email/username to run DeepScan (admin only).")
    # next message handler will process if admin replies (simple approach)

# manage tariffs (view current and set new via chat commands)
@dp.callback_query(lambda c: c.data == "admin_tariffs")
async def admin_tariffs(c: types.CallbackQuery):
    if c.from_user.id != ADMIN_ID: return
    # tariffs stored in global 'TARIFFS' variable
    txt = "Current tariffs:\\n" + "\\n".join([f\"{k}: {v}\" for k,v in TARIFFS.items()])
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("🔁 Reset to default", callback_data="admin_tariffs_reset"))
    await c.message.answer(txt, reply_markup=kb)

@dp.callback_query(lambda c: c.data == "admin_tariffs_reset")
async def admin_tariffs_reset(c: types.CallbackQuery):
    if c.from_user.id != ADMIN_ID: return
    TARIFFS.update(DEFAULT_TARIFFS)
    await c.message.answer("Tariffs reset to default.")

# Add admin buttons to main admin menu (modify /admin handler already present)
# Ensure work_dir var and TARIFFS/DEFAULT_TARIFFS exist
