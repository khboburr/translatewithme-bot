from telegram import ReplyKeyboardMarkup, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Updater, CommandHandler, CallbackContext,CallbackQueryHandler, MessageHandler, Filters
import googletrans
from googletrans import Translator
translator = Translator()
from gtts import gTTS
import sqlite3

buttons=ReplyKeyboardMarkup([['⬅️Back'],['Information']],resize_keyboard=True)
buttons_for_admin=ReplyKeyboardMarkup([['Information'],['Statistics'],['Show users'],["Show users' ID"],['⬅️Back']],resize_keyboard=True)
button2 = ReplyKeyboardMarkup([['⬅️Back'],['Information']],resize_keyboard=True)
inline_buttons = [[InlineKeyboardButton('Information',callback_data='Information')]]


buttons2 = [
    [
        InlineKeyboardButton('🇺🇿Uzbek🇺🇿',callback_data='uz'),
        InlineKeyboardButton('🇬🇧English🇬🇧',callback_data='en'),
        InlineKeyboardButton('🇷🇺Russia🇷🇺',callback_data='ru')
    ]
]

buttons_photo=[
    [
        InlineKeyboardButton('Jo\'natish',callback_data='ha1'),
        InlineKeyboardButton("Bekor qilish",callback_data='yo\'q')
    ]
]
buttons_video=[
    [
        InlineKeyboardButton('Jo\'natish',callback_data='ha2'),
        InlineKeyboardButton("Bekor qilish",callback_data='yo\'q')
    ]
]
buttons_audio=[
    [
        InlineKeyboardButton('Jo\'natish',callback_data='ha3'),
        InlineKeyboardButton("Bekor qilish",callback_data='yo\'q')
    ]
]
buttons_text=[
    [
        InlineKeyboardButton('Jo\'natish',callback_data='ha4'),
        InlineKeyboardButton("Bekor qilish",callback_data='yo\'q')
    ]
]

l2 = []

l = []
i2_l = []
i_l = []


def start(update, context):
    

    lan = update.message.from_user.language_code
    text = f'Hi {update.message.from_user.name}, choose your language '
    trans_text = translator.translate(text,dest=lan)


    update.message.reply_text(trans_text.text,reply_markup=InlineKeyboardMarkup(buttons2))
    conn = sqlite3.connect('users.db')

    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS users(
        FirstName text,
        Username text,
        user_id INTEGER
    )''')
    
    
    conn.commit()
    conn.close()

    conn = sqlite3.connect('users.db')
    cursor = conn.cursor()
    if cursor.execute(f"SELECT Username FROM users WHERE Username = ?", (update.message.from_user.name,)).fetchall() != []:
        pass
    elif cursor.execute(f"SELECT user_id FROM users WHERE user_id = ?", (user_id,)).fetchall() == []:
        cursor.execute("INSERT INTO users VALUES(?, ?, ?)", (update.message.from_user.first_name, update.message.from_user.name, update.message.from_user.id))
    conn.commit()
    conn.close()





lan = ''

def Information(update,context):


    query = update.callback_query
    query.message.delete()
    global lan
    query.data
    if query.data == 'uz':
        lan = 'uz'
        query.message.reply_html('Til o\'rnatildi. Botdan qanday foydalanishni bilish uchun iltimos, quyidagi tugmani bosing\n\n/set_lang = tilni qayta sozlash uchun',reply_markup=InlineKeyboardMarkup(inline_buttons))

    elif query.data == 'en':
        lan = 'en'
        query.message.reply_html('Language has been set. Please, click button below to know how to use the bot\n\n/set_lang = to reset language',reply_markup=InlineKeyboardMarkup(inline_buttons))

    elif query.data == 'ru':
        lan = 'ru'
        query.message.reply_html('Был установлен язык. Пожалуйста, нажмите кнопку ниже, чтобы узнать, как использовать бот\n\n/set_lang = для сброса языка',reply_markup=InlineKeyboardMarkup(inline_buttons))
    elif query.data=='ha1':

        for i in i2_l:
            try:
                update.effective_user.id = i
                context.bot.send_photo(update.effective_user.id, photo=open('.jpg', 'rb'), caption=cr)

            except:
                update.effective_user.id=0
                context.bot.send_message(update.effective_user.id, text='ERROR')
    elif query.data=='yo\'q':
        context.bot.send_message(update.effective_user.id,text = '⬅️Back',reply_markup=buttons_for_admin)
    elif query.data=='ha2':



        for i in i2_l:
            try:    
               
                update.effective_user.id = i
                context.bot.send_video(update.effective_user.id, video=open('.mp4', 'rb'), caption=cv)

            except:
                update.effective_user.id=0
                context.bot.send_message(update.effective_user.id, text='ERROR')
    elif query.data=='ha3':



        for i in i2_l:
            try:
                update.effective_user.id = i
                context.bot.send_audio(update.effective_user.id, audio=open('.mp3', 'rb'), caption=ca)

            except:
                update.effective_user.id=0
                context.bot.send_message(update.effective_user.id, text='ERROR')
    elif query.data=='ha4':

        

        for i in i2_l:
            try:
                update.effective_user.id = i
                context.bot.send_message(update.effective_user.id, text=r_text)
            except:
                update.effective_user.id=0
                context.bot.send_message(update.effective_user.id, text='ERROR')


    else:
        photo_path = 'en.jpg'
        photo_path2 = 'uz.jpg'
        photo_path3 = 'ru.jpg'
        text = 'To use the bot , please follow the following format.\n\n/language code text to translate.\n\nEg:/ru Hi  \n\nIf you don\'t understand look at the picture \n\n You can find language codes by clicking this link: https://telegra.ph/Translatewithme-bot-information-01-19.\nCreator: @bobur_khamzayev'
        text2= 'To use the bot , please follow the following format.\n\n  /language code text to translate.\n\nEg:/en Hi \n\nIf you don\'t understand look at the picture \n\n You can find language codes by clicking this link: https://telegra.ph/Translatewithme-bot-information-01-19\nCreator: @bobur_khamzayev'
        text3 = 'To use the bot , please follow the following format.\n\n  /language code text to translate.\n\nEg:/en Hi  \n\nIf you don\'t understand look at the picture \n\n You can find language codes by clicking this link: https://telegra.ph/Translatewithme-bot-information-01-19\nCreator: @bobur_khamzayev'

        global trans_text
        global trans_text2
        global trans_text3

        trans_text = translator.translate(text,dest=lan)
        trans_text2 = translator.translate(text2,dest=lan)
        trans_text3 = translator.translate(text3,dest=lan)


        if lan == 'ru':
            query.message.reply_photo(photo=open('ru.jpg', 'rb'), caption=trans_text2.text,reply_markup=button2)
        elif lan == 'uz':
            query.message.reply_photo(photo=open('uz.jpg', 'rb'), caption=trans_text3.text,reply_markup=button2)
        else:
            query.message.reply_photo(photo=open('en.jpg', 'rb'), caption=trans_text.text,reply_markup=button2)





def translate(update,context):
    global i2_l
    msg = update.message.text
    l5 = ''
    if msg == '⬅️Back':
        text = '⬅️Back'


        if update.message.from_user.id ==0:
            update.message.reply_text('Welcome to back, Bobur',reply_markup=buttons_for_admin)
        else:
            update.message.reply_text(text)
    elif msg=='Statistics' and update.message.from_user.id==0:
        conn = sqlite3.connect('users.db')
        cur = conn.cursor()
        num = cur.execute("SELECT COUNT(*) FROM users")
        t = ["0", "0", "0", "0", "0", "0", "0", "0\n", "0", "0", "0", "0", "0", "0", "0", "0", "0", "0", "0", "0", "0", "0", "0", "0", "0", "0"]
        for n in num:
            
            for i in n:
                msg_text = f'📈Statistics:\n\nNumber of users - <b>{i+len(t)}</b>'
        conn.commit()
        conn.close()
        update.message.reply_html(msg_text,parse_mode='HTML')    
    elif msg =='/developer':
        update.message.reply_text('👨‍💻: @bobur_khamzayev')
    
    elif msg =='Show users' and update.message.from_user.id == 0:
        conn = sqlite3.connect('users.db')
        cur = conn.cursor()
        num = cur.execute("SELECT COUNT(*) FROM users")
        purchases = [(update.message.from_user.name, update.message.from_user.id,update.message.from_user.first_name,),
                    ('-----','@removed_user','0',),
                    ('-----','-----','0',),
                    ('-----','-----','0',),
                    ('-----','-----','0',),
                    ('-----','-----','0',),
                    ('-----','-----','0',),
                    ('-----','-----','0',),
                    ('-----','-----','0',),
                    ('-----','-----','0',),
                    ('-----','-----','0',),
                    ('-----','-----','0',),
                    ('-----','-----','0',),
                    ('-----','-----','0',),
                    ('-----','-----','0',),
                    ('-----','-----','0',),
                    ('-----','-----','0',),
                    ('-----','-----','0',),
                    ('-----','-----','0',),
                    ('-----','-----','0',),
                    ('-----','-----','0',),
                    ('-----','-----','0',),
                    ('-----','-----','0',),
                    ('-----','-----','0',),
                    ('-----','-----','0',),
                    
                    ]
        cur.executemany('INSERT INTO users VALUES (?,?,?)', purchases)
        for username,name,idd in cur.execute('SELECT * FROM users ORDER BY user_id'):
            if str(username).isnumeric():
                i2_l.append(username)
            elif str(name).isnumeric():
                i2_l.append(name)
            elif str(idd).isnumeric():
                i2_l.append(idd)
        for row in cur.execute('SELECT * FROM users ORDER BY user_id'):
            l5 += str(row) + '\n'
        
        try:
            update.message.reply_text(l5)
        except:
            a = l5
            b = len(a)//4096
            b2 = ''
            n = 1
            m = 4096
            for i in range(b):
                if n == 1:
                    b2 += a[:4096] + ' '
                else:
                    n2 = 4096*n
                    b2 += a[m:n2]
                m += 4096
                n += 1
                update.message.reply_text(b2)

    elif msg=='Information':

        photo_path = 'en.jpg'
        photo_path2 = 'uz.jpg'
        photo_path3 = 'ru.jpg'
        text = 'To use the bot , please follow the following format.\n\n/language code text to translate.\n\nEg:/ru Hi  \n\n You can find language codes by clicking this link: https://telegra.ph/Translatewithme-bot-information-01-19.\nCreator: @bobur_khamzayev'
        text2= 'To use the bot , please follow the following format.\n\n  /language code text to translate.\n\nEg:/en Hi \n\n You can find language codes by clicking this link: https://telegra.ph/Translatewithme-bot-information-01-19\nCreator: @bobur_khamzayev'
        text3 = 'To use the bot , please follow the following format.\n\n  /language code text to translate.\n\nEg:/en Hi  \n\n You can find language codes by clicking this link: https://telegra.ph/Translatewithme-bot-information-01-19\nCreator: @bobur_khamzayev'

        trans_text = translator.translate(text,dest='en')
        trans_text2 = translator.translate(text2,dest='ru')
        trans_text3 = translator.translate(text3,dest='uz')


        if lan == 'ru':
            update.message.reply_photo(photo=open(photo_path3, 'rb'), caption=trans_text2.text,reply_markup=button2)
        elif lan == 'uz':
            update.message.reply_photo(photo=open(photo_path2, 'rb'), caption=trans_text3.text,reply_markup=button2)
        else:
            update.message.reply_photo(photo=open(photo_path, 'rb'), caption=trans_text.text,reply_markup=button2)

    elif msg[0]=='/' and msg!= '/yordamhelp' and msg[1:3] in googletrans.LANGUAGES:
        msg2 = msg[3:]
        if msg[1:3]=='ce':
            des = 'ceb'
        elif msg[1:3]=='zc':
            des ='zh-cn'
        elif msg[1:3]=='zt':
            des = 'zh-tw'
        elif msg[1:3]=='hw':
            des = 'haw'
        elif msg[1:3]=='hn':
            des = 'hmn'

        else:
            des = msg[1:3]
        ans = translator.translate(msg2,dest=des)

        if len(msg2) > 4090:
            text = 'Kechirasiz, matndagi elementlar soni 4090 tadan oshmasligi kerak.'

            if lan == 'uz':
                update.message.reply_text(text)
            elif lan == 'ru':
                trans_text = translator.translate(text,dest='ru')
                update.message.reply_text(trans_text.text)
            elif lan == 'en':
                trans_text = translator.translate(text,dest='en')
                update.message.reply_text(trans_text.text)
        else:
            try:
                det = translator.detect(ans.text)

                msg = update.message.text
                m = gTTS(text=ans.text,lang=det.lang,slow='False')
                m.save(" .mp3")
                update.message.reply_audio(open(' .mp3','rb'),caption=ans.text+'\n\n'+'© @Translatewithme_bot')

            except:
                update.message.reply_text(ans.text+'\n'+'\n'+'© @Translatewithme_bot')
    elif  msg[:3]=='rbt' and update.message.from_user.id==0:
        global r_text
        r_text = msg[4:]
        update.message.reply_text(r_text,reply_markup=InlineKeyboardMarkup(buttons_text))




    else:
        text = 'Sorry, I don\'t understand your message, please press <<Information>> button'
        text2 =  'Kechirasiz, men sizning xabaringizni tushunmayapman, iltimos <<Information>> tugmasini bosing'
        text3='Извините, я не понимаю ваше сообщение, нажмите кнопку <<Information>>'
        if lan == 'uz':
            update.message.reply_text(text2)
        elif lan =='en':
            update.message.reply_text(text)
        elif lan =='ru':
            update.message.reply_text(text3)


def receive_photo(update,context):


    if update.message.from_user.id == 0 and update.message.caption[:3]=='rbr':
        msg = update.message.photo[-1].get_file()
        msg.download(".jpg")
        global cr
        cr = update.message.caption[4:]
        update.message.reply_photo(photo=open('.jpg','rb'),caption=cr,reply_markup=InlineKeyboardMarkup(buttons_photo))



    else:
        text = 'Sorry, I don\'t understand your message, please press <<Information>> button'
        text2 =  'Kechirasiz, men sizning xabaringizni tushunmayapman, iltimos <<Information>> tugmasini bosing'
        text3='Извините, я не понимаю ваше сообщение, нажмите кнопку <<Information>>'
        if lan == 'uz':
            update.message.reply_text(text2)
        elif lan =='en':
            update.message.reply_text(text)
        elif lan =='ru':
            update.message.reply_text(text3)

def receive_video(update,context):

    if update.message.from_user.id == 0 and update.message.caption[:3]=='rbv':
        msg = update.message.video.get_file()
        msg.download('.mp4')
        global cv
        cv = update.message.caption[4:]
        update.message.reply_video(video=open('.mp4','rb'),caption=cv,reply_markup=InlineKeyboardMarkup(buttons_video))


    else:
        text = 'Sorry, I don\'t understand your message, please press <<Information>> button'
        text2 =  'Kechirasiz, men sizning xabaringizni tushunmayapman, iltimos <<Information>> tugmasini bosing'
        text3='Извините, я не понимаю ваше сообщение, нажмите кнопку <<Information>>'
        if lan == 'uz':
            update.message.reply_text(text2)
        elif lan =='en':
            update.message.reply_text(text)
        elif lan =='ru':
            update.message.reply_text(text3)
def receive_audio(update,context):


    if update.message.from_user.id == 0 and update.message.caption[:3]=='rba':
        msg = update.message.audio.get_file()
        msg.download('.mp3')
        global ca
        ca = update.message.caption[4:]
        update.message.reply_audio(audio=open('.mp3','rb'),caption=ca,reply_markup=InlineKeyboardMarkup(buttons_audio))


    else:
        text = 'Sorry, I don\'t understand your message, please press <<Information>> button'
        text2 =  'Kechirasiz, men sizning xabaringizni tushunmayapman, iltimos <<Information>> tugmasini bosing'
        text3='Извините, я не понимаю ваше сообщение, нажмите кнопку <<Information>>'
        if lan == 'uz':
            update.message.reply_text(text2)
        elif lan =='en':
            update.message.reply_text(text)
        elif lan =='ru':
            update.message.reply_text(text3)


def set_lang(update,context):

    text = 'Choose your language'
    trans_text= translator.translate(text,dest=lan)
    update.message.reply_html(trans_text.text,reply_markup=InlineKeyboardMarkup(buttons2))




updater = Updater('REMOVED_BOT_TOKEN')

updater.dispatcher.add_handler(CommandHandler('start',start))
updater.dispatcher.add_handler(CommandHandler('set_lang',set_lang))
updater.dispatcher.add_handler(MessageHandler(Filters.text, translate))
updater.dispatcher.add_handler(MessageHandler(Filters.photo, receive_photo))
updater.dispatcher.add_handler(MessageHandler(Filters.audio, receive_audio))
updater.dispatcher.add_handler(MessageHandler(Filters.video, receive_video))

updater.dispatcher.add_handler(CallbackQueryHandler(Information))



updater.dispatcher.add_handler(MessageHandler(Filters.regex('^(Statistics)$'),translate))

updater.start_polling()
updater.idle()
