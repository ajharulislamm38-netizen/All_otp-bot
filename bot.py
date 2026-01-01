import telebot
from telebot import types
import json
import os
import time
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

#  
API_TOKEN = '8247047956:AAGpILfNSVNt-62GZIqF80ZNF1eXUbikX9k'
ADMIN_ID = 8220394592

bot = telebot.TeleBot(API_TOKEN)
DATA_FILE = 'bot_storage.json'

# --- Selenium Headless Setup ---
def get_otp_from_site(number, service_name):
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    
    # Render     (       )
    driver = webdriver.Chrome(options=chrome_options)
    
    try:
        #      (    )
        driver.get("https://example-otp-site.com/check?num=" + str(number))
        
        #       
        wait = WebDriverWait(driver, 10)
        otp_element = wait.until(EC.presence_of_element_id("otp-display"))
        
        return otp_element.text
    except Exception as e:
        return None
    finally:
        driver.quit()

# ---  / ---
def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f: return json.load(f)
    return {"services": {}}

def save_data(data):
    with open(DATA_FILE, 'w') as f: json.dump(data, f, indent=4)

# ---   ---
@bot.message_handler(commands=['start'])
def start(message):
    if message.from_user.id == ADMIN_ID:
        markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
        markup.add(" Create Service", " Add Numbers")
        markup.add(" Stats", " Clear All Data")
        bot.send_message(message.chat.id, " **Admin Panel Active**", reply_markup=markup, parse_mode="Markdown")
    else:
        markup = types.InlineKeyboardMarkup()
        markup.add(types.InlineKeyboardButton(" Take Number", callback_data="u_take"))
        bot.send_message(message.chat.id, "    !", reply_markup=markup)

# ---     ---
@bot.callback_query_handler(func=lambda call: call.data.startswith("buy_"))
def buy_number(call):
    data = load_data()
    srv_name = call.data.split("_")[1]
    
    if data["services"][srv_name]:
        number = data["services"][srv_name].pop(0) 
        save_data(data)
        
        box_design = (
            f"ÚÄ NUMBER VERIFIED ÄÄÄ¿\n\n"
            f" : `{number}`\n"
            f" OTP: ** ...** \n\n"
            f"ÀÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÄÙ"
        )
        
        sent_msg = bot.send_message(call.message.chat.id, box_design, parse_mode="Markdown")
        
        # ---     ---
        otp = get_otp_from_site(number, srv_name)
        
        if otp:
            final_design = box_design.replace("** ...** ", f"`{otp}` ")
            bot.edit_message_text(final_design, call.message.chat.id, sent_msg.message_id, parse_mode="Markdown")
        else:
            bot.edit_message_text("      ", call.message.chat.id, sent_msg.message_id)
            
    else:
        bot.answer_callback_query(call.id, ",   ", show_alert=True)

#       ...
bot.infinity_polling()
