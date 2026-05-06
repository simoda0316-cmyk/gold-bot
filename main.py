import yfinance as yf
import requests
import time
from datetime import datetime

TOKEN = "8573397235:AAG82hbgKQ1wj-_AEshq7VQyp1x-rtqSgd0"
CHAT_ID = "1505969420"

last_signal = None

def get_data():
    gold = yf.Ticker("GC=F")
    return gold.history(period="1d", interval="1m")

def send_telegram(msg):
    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    params = {"chat_id": CHAT_ID, "text": msg}
    try:
        requests.get(url, params=params)
    except:
        print("Error enviando mensaje")

def in_session():
    hour = datetime.utcnow().hour

    # Londres: 7 - 12 UTC
    # NY: 13 - 20 UTC
    return (7 <= hour <= 12) or (13 <= hour <= 20)

def check_signal():
    global last_signal

    data = get_data()

    if data is None or len(data) < 50:
        print("Esperando datos...")
        return

    if not in_session():
        print("Fuera de sesión")
        return

    # 📊 EMA 50
    data["EMA50"] = data["Close"].ewm(span=50).mean()

    last = data.iloc[-1]
    prev = data.iloc[-2]

    price = last["Close"]
    ema = last["EMA50"]

    recent_high = data["High"].iloc[-15:-1].max()
    recent_low = data["Low"].iloc[-15:-1].min()

    signal = None

    # 🔴 SELL PRO
    if (
        price < ema and
        last["High"] > recent_high and
        price < prev["Close"]
    ):
        signal = "SELL 🔻"
        sl = price + 10
        tp = price - 30

    # 🟢 BUY PRO
    elif (
        price > ema and
        last["Low"] < recent_low and
        price > prev["Close"]
    ):
        signal = "BUY 🔺"
        sl = price - 10
        tp = price + 30

    else:
        print(f"Precio: {round(price,2)} | Sin señal PRO")
        return

    # 🚫 EVITAR REPETICIÓN
    if signal == last_signal:
        return

    last_signal = signal

    msg = f"""
🚨 SEÑAL HEDGE XAUUSD 🚨

📊 Precio: {round(price,2)}
📉 EMA50: {round(ema,2)}

📍 Entrada: {round(price,2)}
🛑 SL: {round(sl,2)}
🎯 TP: {round(tp,2)}

📊 Setup: Liquidez + Tendencia + Confirmación
⏰ Sesión activa
💰 R:R 1:3

📢 Señal: {signal}
"""

    print(msg)
    send_telegram(msg)

# LOOP
while True:
    check_signal()
    time.sleep(60)