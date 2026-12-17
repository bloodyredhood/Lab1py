import tkinter as tk
from tkinter import ttk
import threading
import queue
from src.desktop.client import ApiClient, ApiError


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Клиент сервиса")
        self.geometry("600x500")
        self.client = ApiClient()
        self.results = queue.Queue()

        # Поля ввода
        frame = ttk.Frame(self)
        frame.pack(padx=12, pady=8, fill="x")

        ttk.Label(frame, text="shape_area:").grid(row=0, column=0, sticky="w")
        self.entry_area = ttk.Entry(frame)
        self.entry_area.grid(row=0, column=1, sticky="ew")
        self.entry_area.insert(0, "500")

        ttk.Label(frame, text="shape_leng:").grid(row=1, column=0, sticky="w")
        self.entry_leng = ttk.Entry(frame)
        self.entry_leng.grid(row=1, column=1, sticky="ew")
        self.entry_leng.insert(0, "1000")

        ttk.Label(frame, text="year:").grid(row=2, column=0, sticky="w")
        self.entry_year = ttk.Entry(frame)
        self.entry_year.grid(row=2, column=1, sticky="ew")
        self.entry_year.insert(0, "2015")

        ttk.Label(frame, text="family_freq:").grid(row=3, column=0, sticky="w")
        self.entry_famfreq = ttk.Entry(frame)
        self.entry_famfreq.grid(row=3, column=1, sticky="ew")
        self.entry_famfreq.insert(0, "0.01")

        ttk.Label(frame, text="citation_len:").grid(row=4, column=0, sticky="w")
        self.entry_citlen = ttk.Entry(frame)
        self.entry_citlen.grid(row=4, column=1, sticky="ew")
        self.entry_citlen.insert(0, "50")

        ttk.Label(frame, text="citation_words:").grid(row=5, column=0, sticky="w")
        self.entry_citwords = ttk.Entry(frame)
        self.entry_citwords.grid(row=5, column=1, sticky="ew")
        self.entry_citwords.insert(0, "5")

        frame.columnconfigure(1, weight=1)

        # Поле группы
        group_frame = ttk.Frame(self)
        group_frame.pack(padx=12, pady=4, fill="x")
        ttk.Label(group_frame, text="Группа:").pack(side="left")
        self.entry_group = ttk.Entry(group_frame)
        self.entry_group.pack(side="left", fill="x", expand=True, padx=4)
        self.entry_group.insert(0, "MYCTOPHIDAE")

        # Кнопки
        btn_frame = ttk.Frame(self)
        btn_frame.pack(padx=12, pady=8)
        self.btn_health = ttk.Button(btn_frame, text="Health", command=self.on_health)
        self.btn_health.pack(side="left", padx=4)
        self.btn_stats = ttk.Button(btn_frame, text="Stats", command=self.on_stats)
        self.btn_stats.pack(side="left", padx=4)
        self.btn_top = ttk.Button(btn_frame, text="Top Features", command=self.on_top)
        self.btn_top.pack(side="left", padx=4)
        self.btn_predict = ttk.Button(
            btn_frame, text="Predict", command=self.on_predict
        )
        self.btn_predict.pack(side="left", padx=4)

        # Область ответа
        self.text = tk.Text(self, height=15)
        self.text.pack(padx=12, pady=8, fill="both", expand=True)

        # Строка состояния
        self.status = tk.Label(self, text="Готово", anchor="w")
        self.status.pack(fill="x", padx=12, pady=(0, 8))

        self.after(100, self.poll)

    def set_buttons(self, state):
        for b in [self.btn_health, self.btn_stats, self.btn_top, self.btn_predict]:
            b.config(state=state)

    def on_health(self):
        self.set_buttons("disabled")
        self.status.config(text="Запрос отправлен")
        threading.Thread(
            target=self.run, args=(self.client.health,), daemon=True
        ).start()

    def on_stats(self):
        name = self.entry_group.get()
        self.set_buttons("disabled")
        self.status.config(text="Запрос отправлен")
        threading.Thread(
            target=self.run, args=(lambda: self.client.group_stats(name),), daemon=True
        ).start()

    def on_top(self):
        self.set_buttons("disabled")
        self.status.config(text="Запрос отправлен")
        threading.Thread(
            target=self.run, args=(lambda: self.client.top_features(5),), daemon=True
        ).start()

    def on_predict(self):
        payload = {
            "shape_area": float(self.entry_area.get()),
            "shape_leng": float(self.entry_leng.get()),
            "year": int(self.entry_year.get()),
            "family_freq": float(self.entry_famfreq.get()),
            "citation_len": int(self.entry_citlen.get()),
            "citation_words": int(self.entry_citwords.get()),
        }
        self.set_buttons("disabled")
        self.status.config(text="Запрос отправлен")
        threading.Thread(
            target=self.run, args=(lambda: self.client.predict(payload),), daemon=True
        ).start()

    def run(self, call):
        try:
            self.results.put(("ok", call()))
        except ApiError as e:
            self.results.put(("error", str(e)))
        except ValueError as e:
            self.results.put(("error", f"Неверный ввод: {e}"))

    def poll(self):
        while not self.results.empty():
            kind, payload = self.results.get()
            self.set_buttons("normal")
            if kind == "ok":
                self.text.delete(1.0, "end")
                self.text.insert("end", str(payload))
                self.status.config(text="Сервер отвечает")
            else:
                self.text.delete(1.0, "end")
                self.text.insert("end", f"Ошибка: {payload}")
                self.status.config(text=payload)
        self.after(100, self.poll)


if __name__ == "__main__":
    App().mainloop()
