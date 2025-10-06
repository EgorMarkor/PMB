from telethon import TelegramClient
from telethon.tl.functions.contacts import ImportContactsRequest
from telethon.tl.types import InputPhoneContact
import requests
import pandas as pd
import io
import time
import random

url = "https://docs.google.com/spreadsheets/d/e/2PACX-1vScTF7s_ZCpdobfZ-Rh48dnZzr_xVa3uTz2fE0FfVqeOYyE9qRHVbxkQH1qFTHfmaarJn54QQnAcxrA/pub?gid=0&single=true&output=csv"

response = requests.get(url)
response.raise_for_status()

# Читаем CSV с таблицы
df = pd.read_csv(io.StringIO(response.content.decode("utf-8")))

data = df.to_dict(orient="records")

# Данные авторизации
api_id = 24733634      
api_hash = '553319645d024ed8353cb482a98f23f1'
phone_number = '+79958332217'

async def main():
    # авторизация
    await client.start(phone=phone_number)
    for i in data:
        phone_number_client = str('+' + str(i['phone']))
        print(phone_number_client)
        result = await client(ImportContactsRequest(
            [InputPhoneContact(client_id=0, phone=phone_number_client, first_name="Temp", last_name="")]
        ))
        
        sleep_time = random.randint(3, 5)
        time.sleep(sleep_time)

        if result.users:
            user = result.users[0]
            print("Найден пользователь:", user.id, user.username)

            # если есть картинка в таблице
            if "image" in i and pd.notna(i["image"]) and str(i["image"]).strip():
                await client.send_file(
                    user.id,
                    file=i["image"],        # ссылка или путь до файла
                    caption=i["message"],
                    parse_mode="html"    # текст под картинкой
                )
            else:
                await client.send_message(user.id, i["message"], parse_mode="html")

        else:
            print("Пользователь с таким номером не найден в Телеграме.")
        time.sleep(sleep_time)
        

with TelegramClient('session_name', api_id, api_hash) as client:
    client.loop.run_until_complete(main())