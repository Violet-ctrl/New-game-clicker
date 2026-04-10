import tkinter as tk
from tkinter import messagebox, simpledialog
import random
import math
import time

class QiwiTerminalPro:
    def __init__(self, root):
        self.root = root
        self.root.title("QIWI Terminal Pro v6.3 - Elite Edition")
        self.root.geometry("400x750")
        self.root.configure(bg="#f5f5f5")
        
        self.init_game_data()
        
        self.main_frame = tk.Frame(self.root, bg="#f5f5f5")
        self.shop_frame = tk.Frame(self.root, bg="white")
        
        self.setup_main_ui()
        self.setup_shop_ui()
        self.main_frame.pack(fill="both", expand=True)
        
        self.loop_income()
        self.loop_events()
        self.loop_parrot()

    def init_game_data(self):
        self.balance = 0
        self.click_power = 1
        self.upgrades = {
            "Реклама": {"base_min": 5, "base_max": 10, "price": 100, "level": 0},
            "Ларёк": {"base_min": 20, "base_max": 35, "price": 1000, "level": 0},
            "Инвестиции": {"base_min": 400, "base_max": 600, "price": 15000, "level": 0},
            "Шаурмечная": {"base_min": 2500, "base_max": 4500, "price": 100000, "level": 0}
        }
        self.gamepasses = {
            "Двойной клик": {"multiplier": 2, "price": 500, "bought": False},
            "Мега-палец": {"multiplier": 5, "price": 5000, "bought": False}
        }
        self.pepper_spray_level = 0
        self.pepper_spray_max = 3
        self.pepper_prices = [1500, 4000, 10000]
        self.parrot_active = False 
        self.parrot_pacified_until = 0 
        self.semki_unlocked = False 
        self.easter_egg_used = False
        self.starter_pack_used = False

    def get_current_income_range(self, name, level):
        if level <= 0: return 0, 0
        data = self.upgrades[name]
        multiplier = 1.1 ** (level - 1)
        cur_min = math.floor(data["base_min"] * multiplier)
        cur_max = math.ceil(data["base_max"] * multiplier)
        return cur_min, cur_max

    def refresh_ui(self):
        self.balance_label.config(text=f"{self.balance} руб.")
        total_avg = 0
        for name, data in self.upgrades.items():
            for l in range(1, data["level"] + 1):
                mi, ma = self.get_current_income_range(name, l)
                total_avg += (mi + ma) / 2
        
        self.info_label.config(text=f"Доход: ~{int(total_avg)} руб./с | Клик: {self.click_power} руб.")
        
        if self.parrot_active:
            remaining = int(self.parrot_pacified_until - time.time())
            if remaining > 0:
                self.parrot_label.config(text=f"😴 Попугай ест (еще {remaining}с)", fg="#2E7D32")
            else:
                self.parrot_label.config(text="⚠ ПЕРНАТЫЙ РЭКЕТ (-1000 руб./мин)", fg="#D32F2F")
        else: self.parrot_label.config(text="")

        chances = {0: "40%", 1: "55%", 2: "70%", 3: "90%"}
        self.protection_label.config(text=f"Защита: Баллон ур.{self.pepper_spray_level} ({chances[self.pepper_spray_level]})")

    def setup_shop_ui(self):
        for widget in self.shop_frame.winfo_children(): widget.destroy()
        tk.Label(self.shop_frame, text="ИМПЕРИЯ БИЗНЕСА", font=("Arial", 18, "bold"), bg="white").pack(pady=10)
        
        for name, data in self.upgrades.items():
            f = tk.Frame(self.shop_frame, bg="#f9f9f9", bd=1, relief="flat")
            f.pack(fill="x", padx=15, pady=3)
            nxt_min, nxt_max = self.get_current_income_range(name, data["level"] + 1)
            inc_txt = f"{nxt_min}-{nxt_max} руб."
            color = "#FF8C00" if name == "Шаурмечная" else "#4CAF50"
            
            tk.Label(f, text=f"{name} (ур.{data['level']})\nСлед: +{inc_txt} | {data['price']} руб.", 
                     bg="#f9f9f9", font=("Arial", 9), justify="left").pack(side="left", padx=5)
            tk.Button(f, text="КУПИТЬ", bg=color, fg="white", font=("Arial", 8, "bold"),
                      command=lambda n=name: self.buy_upg(n)).pack(side="right", padx=5, pady=5)

        if self.semki_unlocked:
            f_semki = tk.Frame(self.shop_frame, bg="#fffde7", bd=1, relief="solid")
            f_semki.pack(fill="x", padx=15, pady=10)
            tk.Label(f_semki, text="🌻 Элитный корм\nЦена: 3000 руб. (5 мин)", bg="#fffde7", font=("Arial", 9)).pack(side="left", padx=10)
            tk.Button(f_semki, text="КУПИТЬ", bg="#FBC02D", font=("Arial", 8, "bold"), command=self.buy_semki).pack(side="right", padx=10, pady=5)

        f_spray = tk.Frame(self.shop_frame, bg="#e1f5fe")
        f_spray.pack(fill="x", padx=15, pady=5)
        btn_st = "normal" if self.pepper_spray_level < self.pepper_spray_max else "disabled"
        tk.Label(f_spray, text=f"Защита ур.{self.pepper_spray_level}", bg="#e1f5fe").pack(side="left", padx=5)
        tk.Button(f_spray, text="АПГРЕЙД", bg="#0288d1", fg="white", state=btn_st, command=self.buy_pepper).pack(side="right", padx=5)

        tk.Button(self.shop_frame, text="ВЕРНУТЬСЯ", bg="#607D8B", fg="white", command=lambda: self.switch_to(self.main_frame)).pack(pady=10)

    def ask_code(self):
        res = simpledialog.askstring("Система", "Введите код активации:")
        if not res: return
        res = res.upper()

        if res == "STARTERPACK":
            if self.starter_pack_used:
                messagebox.showwarning("Внимание", "Этот пакет уже активирован!")
                return
            
            # Маскировка пароля QW-99
            v1 = "QW"; v2 = "-"; v3 = str(33 * 3) 
            access_key = v1 + v2 + v3 
            
            check = simpledialog.askstring("ТЕРМИНАЛ", "Введите КЛЮЧ АДМИНИСТРАТОРА:")
            
            if check == access_key:
                self.upgrades["Шаурмечная"]["level"] += 1
                self.starter_pack_used = True
                self.balance += 5000
                messagebox.showinfo("!!!", "АКТИВИРОВАНО: Шаурмечная для птиц (1 ур.)\n+ 5000 руб. бонусом!")
                self.setup_shop_ui()
            else:
                messagebox.showerror("ОШИБКА", "Неверный ключ доступа.")
        
        elif res == "KOTIKI" and not self.easter_egg_used: 
            self.balance += 5000; self.easter_egg_used = True
        elif res == "POPYGAICHIK": 
            self.balance += 10000; self.parrot_active = True
        elif res == "SEMKI": 
            self.semki_unlocked = True; messagebox.showinfo("!", "Корм доступен в магазине!")
        
        self.refresh_ui()

    # --- Управление балансом и логика ---
    def buy_upg(self, name):
        u = self.upgrades[name]
        if self.balance >= u["price"]:
            self.balance -= u["price"]; u["level"] += 1; u["price"] = int(u["price"] * 1.5)
            self.setup_shop_ui(); self.refresh_ui()
        else: messagebox.showwarning("Упс", "Мало денег!")

    def check_bankruptcy(self):
        if self.balance < 0:
            messagebox.showerror("ФИАСКО", "Вы обанкротились!")
            self.reset_game(); return True
        return False

    def reset_game(self):
        self.init_game_data(); self.setup_shop_ui(); self.switch_to(self.main_frame); self.refresh_ui()

    def loop_parrot(self):
        if self.parrot_active and time.time() > self.parrot_pacified_until:
            self.balance -= 1000
            if not self.check_bankruptcy(): self.refresh_ui()
        self.root.after(60000, self.loop_parrot)

    def loop_income(self):
        total_inc = 0
        for name, data in self.upgrades.items():
            for l in range(1, data["level"] + 1):
                mi, ma = self.get_current_income_range(name, l)
                total_inc += random.randint(mi, ma)
        self.balance += total_inc; self.refresh_ui()
        self.root.after(1000, self.loop_income)

    def setup_main_ui(self):
        tk.Label(self.main_frame, text="QIWI TERMINAL PRO", font=("Arial", 18, "bold"), bg="#FF8C00", fg="white").pack(fill="x")
        self.balance_label = tk.Label(self.main_frame, text="0 руб.", font=("Arial", 32, "bold"), bg="#f5f5f5")
        self.balance_label.pack(pady=20)
        self.info_label = tk.Label(self.main_frame, text="", font=("Arial", 10), bg="#f5f5f5")
        self.info_label.pack()
        self.protection_label = tk.Label(self.main_frame, text="", font=("Arial", 9), fg="red", bg="#f5f5f5")
        self.protection_label.pack()
        self.parrot_label = tk.Label(self.main_frame, text="", font=("Arial", 10, "bold"), bg="#f5f5f5")
        self.parrot_label.pack(pady=10)
        self.btn_click = tk.Button(self.main_frame, text="ПОПОЛНИТЬ СЧЕТ", font=("Arial", 14, "bold"), bg="#FF8C00", fg="white", width=20, height=3, command=self.click_earn)
        self.btn_click.pack(pady=20)
        nav = tk.Frame(self.main_frame, bg="#f5f5f5")
        nav.pack(side="bottom", pady=20)
        tk.Button(nav, text="МАГАЗИН", bg="#607D8B", fg="white", width=12, command=lambda: self.switch_to(self.shop_frame)).pack(side="left", padx=10)
        tk.Button(nav, text="???", bg="#9C27B0", fg="white", width=5, command=self.ask_code).pack(side="left", padx=10)

    def buy_semki(self):
        if self.balance >= 3000:
            if self.upgrades["Инвестиции"]["level"] >= 2:
                self.balance -= 3000; self.parrot_pacified_until = time.time() + 300 
                messagebox.showinfo("🌻", "Попугай доволен."); self.refresh_ui()
            else: messagebox.showwarning("Масштаб", "Нужны Инвестиции 2 уровня.")
        else: messagebox.showwarning("Упс", "Нужно 3000 руб.")

    def click_earn(self): self.balance += self.click_power; self.refresh_ui()
    def buy_pepper(self):
        p = self.pepper_prices[self.pepper_spray_level]
        if self.balance >= p: self.balance -= p; self.pepper_spray_level += 1; self.setup_shop_ui(); self.refresh_ui()
    def switch_to(self, frame): self.main_frame.pack_forget(); self.shop_frame.pack_forget(); frame.pack(fill="both", expand=True)
    def loop_events(self): self.root.after(random.randint(20000, 45000), self.event_gop_stop)
    def event_gop_stop(self):
        if self.balance > 500:
            self.btn_click.config(state="disabled")
            if random.random() <= 0.05: self.balance += 500; messagebox.showinfo("ОПА", "Держи 500!")
            else:
                loss = int(self.balance * 0.2)
                if messagebox.askyesno("Гоп-стоп", f"Отдашь {loss} руб.?"): self.balance -= loss; self.check_bankruptcy()
                else:
                    if random.random() <= {0:0.4, 1:0.55, 2:0.7, 3:0.9}[self.pepper_spray_level]: messagebox.showinfo("Успех", "Убежал!")
                    else:
                        hl = int(self.balance * 0.5); self.balance -= hl
                        if not self.check_bankruptcy(): messagebox.showerror("Эх", f"Поймали... -{hl} руб.")
            self.btn_click.config(state="normal"); self.refresh_ui()
        self.loop_events()

if __name__ == "__main__":
    root = tk.Tk(); app = QiwiTerminalPro(root); root.mainloop()
