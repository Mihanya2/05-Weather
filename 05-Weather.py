import telebot
import requests

bot = telebot.TeleBot('5454290976:AAHHFrQLxqD5QZGvdPDXHjUD1rm8vv68bL8')#NewBot

keyboard = telebot.types.ReplyKeyboardMarkup(True, True)
keyboard.row('OpenWeatherMap',  'WeatherAPI')

windrose = {"NNE":22.5, "NE":45,     "ENE":67.5,   "E":90,      "ESE":112.5,
            "SE": 135,  "SSE":157.5, "S":180,      "SSW":202.5, "SW":225,
            "WSW":247.5,"W":270,     "WNW": 292.5, "NW":315,    "NNW":337.5}

@bot.message_handler(commands=['start'])
def start_message(m):
    bot.send_message(m.from_user.id, "You must choose weather site",
                     reply_markup=keyboard)
    bot.register_next_step_handler(m, get_site)

def get_site(m):
    if m.text.lower() == "openweathermap":
        bot.send_message(m.from_user.id,
                         "Input query as {city name} or {city name},{country code}")
        bot.register_next_step_handler(m, get_оpenweathermap)
    elif m.text.lower() == "weatherapi":
        bot.send_message(m.from_user.id,
                         "Input query as {city name}")
        bot.register_next_step_handler(m, get_weatherapi)
    else:
        bot.send_message(m.from_user.id, "You must choose weather site",
                     reply_markup=keyboard)
        bot.register_next_step_handler(m, get_site)

def get_оpenweathermap(m):
    tmp = m.text.split(',')
    city_code = tmp[0]
    if len(tmp)>1:
        country_code = ','+tmp[1]
    else:
        country_code = ''
    query =  'https://api.openweathermap.org/data/2.5/weather?q='
    query += city_code
    query += country_code
    query += '&appid=0d5d1e841fbecab4193afd37e5a4bc51&units=metric'
    flag = True
    while flag:
        response = requests.get(query)
        try:
            answer = response.json()
            flag = False
        except Exception:
            flag = True
    #print(answer)
    if answer['cod']==200:
        bot.send_message(m.from_user.id, answer['name']+','+answer['sys']['country'])
        bot.send_message(m.from_user.id, answer['weather'][0]['description'].upper())
        icon = 'http://openweathermap.org/img/wn/'+answer['weather'][0]['icon']+'.png'
        bot.send_photo(m.from_user.id, icon)
        bot.send_message(m.from_user.id, "Temp: " + str(answer['main']['temp'])+'°C')
        pressure = answer['main']['pressure'] * 0.750061683
        pressure = round(pressure, 1)
        bot.send_message(m.from_user.id, "Pressure: " + str(pressure)+' mm Hg')
        bot.send_message(m.from_user.id, "Humidity: " + str(answer['main']['humidity'])+'%')
        bot.send_message(m.from_user.id, "Visibility: " + str(answer['visibility'])+' m')
        deg = answer['wind']['deg']
        rw = ""
        for key,val in windrose.items():
            max_deg = val + 11.25
            min_deg = val - 11.25
            if min_deg <= deg < max_deg:
                rw = key
                break
        if rw == "":
            rw = "N"
        bot.send_message(m.from_user.id, "Wind: " + str(answer['wind']['speed'])+' m/s ' + rw)        
        start_message(m)
    else:
        bot.send_message(m.from_user.id, "City not found!")
        bot.send_message(m.from_user.id,
                         "Input query as {city name} or {city name},{country code}")
        bot.register_next_step_handler(m, get_оpenweathermap)

def get_weatherapi(m):
    city_code = m.text
    query =  'http://api.weatherapi.com/v1/current.json?q='
    query += city_code
    query += '&key=9b71b06506c94277bdc74153223007&aqi=no'
    flag = True
    while flag:
        response = requests.get(query)
        try:
            answer = response.json()
            flag = False
        except Exception:
            flag = True
    #print(answer)
    if 'error' not in answer.keys():
        bot.send_message(m.from_user.id, answer['location']['name']+
                                         ', '+answer['location']['region']+
                                         ', '+answer['location']['country'])
        bot.send_message(m.from_user.id, answer['current']['condition']['text'].upper())
        icon = 'http:'+answer['current']['condition']['icon']
        bot.send_photo(m.from_user.id, icon)
        bot.send_message(m.from_user.id, "Temp: " + str(answer['current']['temp_c'])+'°C')
        bot.send_message(m.from_user.id, "Feels like: " +
                                         str(answer['current']['feelslike_c'])+'°C')
        pressure = answer['current']['pressure_mb'] * 0.750061683
        pressure = round(pressure, 1)
        bot.send_message(m.from_user.id, "Pressure: " + str(pressure)+' mm Hg')
        bot.send_message(m.from_user.id, "Humidity: " + str(answer['current']['humidity'])+'%')
        bot.send_message(m.from_user.id, "Visibility: " + str(answer['current']['vis_km'])+' km')
        rw = answer['current']['wind_dir']
        sw = answer['current']['wind_kph']*1000/3600
        sw = str(round(sw, 1))
        bot.send_message(m.from_user.id, "Wind: " + sw +' m/s ' + rw)
        sw = answer['current']['gust_kph']*1000/3600
        sw = str(round(sw, 1))
        bot.send_message(m.from_user.id, "Gust: " + sw +' m/s')
        bot.send_message(m.from_user.id, "UV-index: " + str(answer['current']['uv']))
        bot.send_message(m.from_user.id, "Cloud: " + str(answer['current']['cloud'])+'%')
        start_message(m)
    else:
        bot.send_message(m.from_user.id, "City not found!")
        bot.send_message(m.from_user.id,
                         "Input query as {city name}")
        bot.register_next_step_handler(m, get_weatherapi)
    
bot.polling(none_stop=True, interval=1)#Listener
