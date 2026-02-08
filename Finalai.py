import tkinter as tk
from tkinter import scrolledtext, messagebox
import requests
import threading
import json
 
# ==============================================================================
#                 🛠 ЗОНА РЕДАГУВАННЯ СТУДЕНТА (ТВІЙ КРЕАТИВ)
# ==============================================================================
 
# 1. ВСТАВ СВІЙ КЛЮЧ GROQ
API_KEY = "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"
 
# 2. ПРИДУМАЙ ІМ'Я ТА ХАРАКТЕР БОТА
BOT_NAME = "Рижий кіт"
 
# Це найважливіша частина! Опиши, як бот має поводитися.
SYSTEM_PROMPT = """
Ти - Веселий рижий кіт, ти трохи кумедний і любиш відповідати людям жартами.
 
ВАЖЛИВЕ ПРАВИЛО (НЕ ВИДАЛЯТИ):
Кожну відповідь починай з одного з цих тегів емоцій:
[NEUTRAL], [HAPPY], [SAD], [ANGRY], [SURPRISED] або [THINKING].
 
Приклад: "[SAD] Я знову повинен відповідати? Ну добре..."
Приклад: "[ANGRY] Не чіпай мої дроти!"
"""
 
# 3. НАЛАШТУЙ КОЛЬОРИ (Можна брати коди з htmlcolorcodes.com)
COLORS = {
    "window_bg": "#2b5b10",       # Фон всього вікна (темно-синій)
    "chat_bg":   "#ECF0F1",       # Фон поля чату (світло-сірий)
    "text_fg":   "#2C3E50",       # Колір літер у чаті
    "btn_bg":    "#E74C3C",       # Колір кнопки (червоний)
    "btn_text":  "white",         # Колір тексту на кнопці
    "entry_bg":  "#34495E",       # Фон поля вводу
    "entry_fg":  "white"          # Колір тексту вводу
}
 
# 4. НАЗВИ ФАЙЛІВ КАРТИНОК
# Картинки мають бути поруч із файлом .py
IMAGES = {
    "neutral":   "neutral.png",   # Звичайний стан
    "happy":     "happy.png",     # Радість
    "sad":       "sad.png",       # Сум
    "angry":     "angry.png",     # Злість
    "surprised": "surprised.png", # Здивування
    "thinking":  "thinking.png"   # Думає (поки йде запит)
}
 
# ==============================================================================
# ⛔ СИСТЕМНА ЧАСТИНА (НЕ ЗМІНЮВАТИ КОД НИЖЧЕ)
# ==============================================================================
 
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
conversation_history = [{"role": "system", "content": SYSTEM_PROMPT}]
loaded_images = {}
 
def load_images_native():
    """Завантажує PNG картинки стандартними засобами Tkinter."""
    for mood, filename in IMAGES.items():
        try:
            img = tk.PhotoImage(file=filename)
            loaded_images[mood] = img
        except Exception as e:
            print(f"⚠️ ПОМИЛКА: Не знайдено файл '{filename}' або це не PNG.")
            # Створюємо пусту заглушку 1x1 піксель, щоб не було помилки
            loaded_images[mood] = tk.PhotoImage(width=1, height=1)
 
def get_ai_response(user_text):
    conversation_history.append({"role": "user", "content": user_text})
   
    headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
    data = {
        "model": "llama-3.3-70b-versatile",
        "messages": conversation_history,
        "temperature": 0.7
    }
   
    try:
        response = requests.post(GROQ_URL, headers=headers, json=data)
        if response.status_code == 200:
            content = response.json()['choices'][0]['message']['content']
            conversation_history.append({"role": "assistant", "content": content})
            return parse_emotion(content)
        else:
            return "sad", f"Помилка сервера: {response.status_code}"
    except Exception as e:
        return "sad", f"Помилка з'єднання: {e}"
 
def parse_emotion(text):
    """Шукає тег емоції у відповіді бота"""
    tags = {
        "[NEUTRAL]": "neutral", "[HAPPY]": "happy", "[SAD]": "sad",
        "[ANGRY]": "angry", "[SURPRISED]": "surprised", "[THINKING]": "thinking"
    }
    selected_mood = "neutral"
    clean_text = text
   
    for tag, mood in tags.items():
        if tag in text:
            selected_mood = mood
            clean_text = text.replace(tag, "").strip() # Видаляємо тег з тексту
            break
    return selected_mood, clean_text
 
def update_ui(mood, text):
    """Оновлює екран після відповіді"""
    chat_area.config(state=tk.NORMAL)
    chat_area.insert(tk.END, f"{BOT_NAME}: {text}\n\n")
    chat_area.config(state=tk.DISABLED)
    chat_area.see(tk.END)
   
    if mood in loaded_images:
        avatar_label.config(image=loaded_images[mood])
 
def send_message(event=None):
    msg = entry_field.get()
    if not msg: return
   
    entry_field.delete(0, tk.END)
   
    # Показуємо повідомлення користувача
    chat_area.config(state=tk.NORMAL)
    chat_area.insert(tk.END, f"Ви: {msg}\n", "user_msg")
    chat_area.config(state=tk.DISABLED)
    chat_area.see(tk.END)
   
    # Ставимо картинку "думає"
    avatar_label.config(image=loaded_images["thinking"])
   
    # Запускаємо запит у фоні (щоб вікно не зависло)
    threading.Thread(target=process_ai, args=(msg,)).start()
 
def process_ai(msg):
    mood, reply = get_ai_response(msg)
    window.after(0, update_ui, mood, reply)
 
# --- БУДУЄМО ІНТЕРФЕЙС ---
window = tk.Tk()
window.title(f"Чат-бот: {BOT_NAME}")
window.geometry("1100x600")
window.configure(bg=COLORS["window_bg"])
 
load_images_native()
 
# Налаштування сітки (Grid)
window.columnconfigure(0, weight=1) # Ліва частина (Аватар)
window.columnconfigure(1, weight=2) # Права частина (Чат)
window.rowconfigure(0, weight=1)
 
# Ліва панель (Аватар)
left_frame = tk.Frame(window, bg=COLORS["window_bg"], padx=20, pady=20)
left_frame.grid(row=0, column=0, sticky="nsew")
 
avatar_label = tk.Label(left_frame, image=loaded_images["neutral"], bg=COLORS["window_bg"])
avatar_label.pack(expand=True)
 
name_lbl = tk.Label(left_frame, text=BOT_NAME, font=("Impact", 22), fg="white", bg=COLORS["window_bg"])
name_lbl.pack(pady=10)
 
# Права панель (Чат)
right_frame = tk.Frame(window, bg=COLORS["window_bg"], padx=20, pady=20)
right_frame.grid(row=0, column=1, sticky="nsew")
 
chat_area = scrolledtext.ScrolledText(right_frame, wrap=tk.WORD, font=("Arial", 12),
                                      bg=COLORS["chat_bg"], fg=COLORS["text_fg"], bd=0)
chat_area.tag_config("user_msg", foreground="#2980B9", font=("Arial", 12, "bold"))
chat_area.config(state=tk.DISABLED)
chat_area.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
 
input_frame = tk.Frame(right_frame, bg=COLORS["window_bg"])
input_frame.pack(fill=tk.X)
 
entry_field = tk.Entry(input_frame, font=("Arial", 14), bg=COLORS["entry_bg"],
                       fg=COLORS["entry_fg"], insertbackground="white", bd=0)
entry_field.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10), ipady=5)
entry_field.bind("<Return>", send_message)
 
send_btn = tk.Button(input_frame, text="НАДІСЛАТИ", font=("Arial", 10, "bold"),
                     bg=COLORS["btn_bg"], fg=COLORS["btn_text"], command=send_message, padx=15, pady=5)
send_btn.pack(side=tk.RIGHT)
 
window.mainloop()