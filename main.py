import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date

DB_NAME = "life_quest.db"

# ---------- Pastel theme ----------
BG = "#F7F4FF"
SIDEBAR = "#EEE8FF"
CARD = "#FFFFFF"
TEXT = "#403B55"
MUTED = "#8B86A3"
PURPLE = "#8D78D6"
PURPLE_DARK = "#715DB8"
PINK = "#F6DCEB"
MINT = "#DDF3E8"
YELLOW = "#FFF0C9"
BLUE = "#DDEBFA"
LINE = "#EEEAF5"
FONT = ("Microsoft JhengHei UI", 10)
FONT_BOLD = ("Microsoft JhengHei UI", 10, "bold")
TITLE_FONT = ("Microsoft JhengHei UI", 22, "bold")


class LifeQuestDB:
    """SQLite data layer for tasks and player progress."""

    def __init__(self, path=DB_NAME):
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row
        self.create_tables()
        self.seed_tasks()

    def create_tables(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                category TEXT DEFAULT '生活',
                xp INTEGER DEFAULT 10,
                completed INTEGER DEFAULT 0,
                task_date TEXT NOT NULL
            )
        """)
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS player (
                id INTEGER PRIMARY KEY CHECK (id = 1),
                name TEXT NOT NULL,
                xp INTEGER NOT NULL DEFAULT 0,
                total_completed INTEGER NOT NULL DEFAULT 0
            )
        """)
        self.conn.execute(
            "INSERT OR IGNORE INTO player (id, name, xp, total_completed) VALUES (1, '冒險家', 0, 0)"
        )
        self.conn.commit()

    def seed_tasks(self):
        today = date.today().isoformat()
        count = self.conn.execute(
            "SELECT COUNT(*) FROM tasks WHERE task_date=?", (today,)
        ).fetchone()[0]
        if count == 0:
            examples = [
                ("閱讀 20 分鐘", "學習", 15, 0, today),
                ("完成今日作業", "學習", 20, 0, today),
                ("散步或伸展 15 分鐘", "健康", 15, 0, today),
                ("整理桌面與書包", "生活", 10, 0, today),
            ]
            self.conn.executemany(
                "INSERT INTO tasks (title, category, xp, completed, task_date) VALUES (?, ?, ?, ?, ?)",
                examples,
            )
            self.conn.commit()

    def tasks_today(self):
        return self.conn.execute(
            "SELECT * FROM tasks WHERE task_date=? ORDER BY id DESC",
            (date.today().isoformat(),)
        ).fetchall()

    def add_task(self, title, category, xp):
        self.conn.execute(
            "INSERT INTO tasks (title, category, xp, task_date) VALUES (?, ?, ?, ?)",
            (title, category, xp, date.today().isoformat())
        )
        self.conn.commit()

    def complete_task(self, task_id):
        row = self.conn.execute(
            "SELECT completed, xp FROM tasks WHERE id=?", (task_id,)
        ).fetchone()
        if row and not row["completed"]:
            self.conn.execute("UPDATE tasks SET completed=1 WHERE id=?", (task_id,))
            self.conn.execute(
                "UPDATE player SET xp=xp+?, total_completed=total_completed+1 WHERE id=1",
                (row["xp"],)
            )
            self.conn.commit()
            return True
        return False

    def player(self):
        return self.conn.execute("SELECT * FROM player WHERE id=1").fetchone()

    def all_stats(self):
        return self.conn.execute("""
            SELECT COUNT(*) AS total,
                   SUM(CASE WHEN completed=1 THEN 1 ELSE 0 END) AS done
            FROM tasks
        """).fetchone()

    def close(self):
        self.conn.close()


class LifeQuestApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Life-Quest｜生命探索系統")
        self.geometry("1180x760")
        self.minsize(980, 650)
        self.configure(bg=BG)
        self.db = LifeQuestDB()
        self.active_page = "首頁"
        self.nav_buttons = {}
        self.build_shell()
        self.show_page("首頁")
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    # ---------- Shared UI helpers ----------
    def card(self, parent, **kwargs):
        frame = tk.Frame(parent, bg=CARD, highlightbackground=LINE,
                         highlightthickness=1, bd=0, **kwargs)
        return frame

    def label(self, parent, text, size=10, color=TEXT, bold=False, bg=CARD, **kwargs):
        font = ("Microsoft JhengHei UI", size, "bold" if bold else "normal")
        return tk.Label(parent, text=text, font=font, fg=color, bg=bg, **kwargs)

    def button(self, parent, text, command, bg=PURPLE, fg="white", **kwargs):
        return tk.Button(
            parent, text=text, command=command, bg=bg, fg=fg,
            activebackground=PURPLE_DARK if bg == PURPLE else bg,
            activeforeground=fg, relief="flat", bd=0, cursor="hand2",
            font=FONT_BOLD, padx=14, pady=9, **kwargs
        )

    def build_shell(self):
        self.sidebar = tk.Frame(self, bg=SIDEBAR, width=225)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        brand = tk.Frame(self.sidebar, bg=SIDEBAR)
        brand.pack(fill="x", padx=22, pady=(25, 28))
        self.label(brand, "✦ LIFE-QUEST", 17, PURPLE_DARK, True, SIDEBAR).pack(anchor="w")
        self.label(brand, "生命探索・每日成長", 9, MUTED, False, SIDEBAR).pack(anchor="w", pady=(5, 0))

        avatar = tk.Frame(self.sidebar, bg="#F8F1FF", highlightbackground="#E2D8F6",
                          highlightthickness=1)
        avatar.pack(fill="x", padx=16, pady=(0, 22))
        self.label(avatar, "🧑🏻‍🚀", 34, TEXT, False, "#F8F1FF").pack(pady=(12, 2))
        self.label(avatar, "我的冒險角色", 10, TEXT, True, "#F8F1FF").pack()
        self.level_sidebar = self.label(avatar, "Lv. 1 初心探索者", 9, PURPLE_DARK, False, "#F8F1FF")
        self.level_sidebar.pack(pady=(3, 13))

        self.label(self.sidebar, "MENU", 8, MUTED, True, SIDEBAR).pack(anchor="w", padx=24, pady=(0, 8))
        items = [
            ("首頁", "⌂"),
            ("任務管理", "☑"),
            ("角色成長", "✧"),
            ("成就徽章", "♕"),
            ("統計分析", "▥"),
        ]
        for name, icon in items:
            b = tk.Button(
                self.sidebar, text=f"  {icon}   {name}", anchor="w",
                command=lambda n=name: self.show_page(n),
                bg=SIDEBAR, fg=TEXT, activebackground="#E4DBF8",
                activeforeground=PURPLE_DARK, relief="flat", bd=0,
                padx=22, pady=12, cursor="hand2", font=FONT_BOLD
            )
            b.pack(fill="x", padx=10, pady=2)
            self.nav_buttons[name] = b

        self.label(self.sidebar, "讓每一天，都成為新的冒險。", 9, MUTED, False, SIDEBAR,
                   wraplength=180, justify="left").pack(side="bottom", anchor="w", padx=22, pady=22)

        self.main = tk.Frame(self, bg=BG)
        self.main.pack(side="left", fill="both", expand=True)
        self.header = tk.Frame(self.main, bg=BG)
        self.header.pack(fill="x", padx=32, pady=(25, 12))
        self.page_title = self.label(self.header, "首頁", 22, TEXT, True, BG)
        self.page_title.pack(side="left")
        self.date_label = self.label(self.header, date.today().strftime("%Y / %m / %d"), 10, MUTED, False, BG)
        self.date_label.pack(side="right", pady=9)
        self.content = tk.Frame(self.main, bg=BG)
        self.content.pack(fill="both", expand=True, padx=32, pady=(5, 28))

    def clear_content(self):
        for child in self.content.winfo_children():
            child.destroy()

    def show_page(self, page):
        self.active_page = page
        self.page_title.config(text=page)
        for name, btn in self.nav_buttons.items():
            btn.configure(bg="#E2D9F7" if name == page else SIDEBAR,
                          fg=PURPLE_DARK if name == page else TEXT)
        self.clear_content()
        {
            "首頁": self.page_dashboard,
            "任務管理": self.page_tasks,
            "角色成長": self.page_character,
            "成就徽章": self.page_achievements,
            "統計分析": self.page_statistics,
        }[page]()

    def progress_bar(self, parent, value, maximum, color=PURPLE, bg="#F0EDF7", height=10):
        outer = tk.Frame(parent, bg=bg, height=height)
        outer.pack(fill="x")
        outer.pack_propagate(False)
        fill = tk.Frame(outer, bg=color, height=height)
        fill.place(relx=0, rely=0, relheight=1, relwidth=max(0, min(1, value / max(maximum, 1))))

    def player_level(self, xp):
        level = xp // 100 + 1
        current = xp % 100
        titles = ["初心探索者", "勇氣旅人", "夢想實踐家", "生命冒險王"]
        title = titles[min(level - 1, len(titles) - 1)]
        return level, current, title

    # ---------- Pages ----------
    def page_dashboard(self):
        player = self.db.player()
        tasks = self.db.tasks_today()
        done = sum(1 for t in tasks if t["completed"])
        total = len(tasks)
        xp = player["xp"]
        level, current_xp, title = self.player_level(xp)

        hero = tk.Frame(self.content, bg="#EDE6FF", highlightbackground="#E3D9FA", highlightthickness=1)
        hero.pack(fill="x", pady=(0, 18))
        left = tk.Frame(hero, bg="#EDE6FF")
        left.pack(side="left", fill="both", expand=True, padx=24, pady=22)
        self.label(left, f"嗨，{player['name']}！今天也來探索新的可能吧 ✨", 17, TEXT, True, "#EDE6FF").pack(anchor="w")
        self.label(left, "完成小小任務，累積屬於自己的成長經驗。", 10, MUTED, False, "#EDE6FF").pack(anchor="w", pady=(7, 15))
        self.label(left, f"Lv. {level}  {title}     XP：{current_xp} / 100", 10, PURPLE_DARK, True, "#EDE6FF").pack(anchor="w")
        self.progress_bar(left, current_xp, 100, PURPLE, "#DCD2F3", 12)
        self.label(hero, "🧑🏻‍🚀", 58, TEXT, False, "#EDE6FF").pack(side="right", padx=38, pady=8)

        stats = tk.Frame(self.content, bg=BG)
        stats.pack(fill="x", pady=(0, 18))
        stat_items = [
            ("今日任務", f"{done} / {total}", "📌", BLUE),
            ("今日完成率", f"{int(done / total * 100) if total else 0}%", "🌷", PINK),
            ("累積經驗值", f"{xp} XP", "⭐", YELLOW),
            ("完成總任務", str(player["total_completed"]), "🎯", MINT),
        ]
        for i, (name, value, emoji, tint) in enumerate(stat_items):
            box = self.card(stats)
            box.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 9, 0))
            stats.grid_columnconfigure(i, weight=1)
            self.label(box, emoji, 20, TEXT, False, CARD).pack(anchor="w", padx=15, pady=(13, 3))
            self.label(box, value, 18, TEXT, True, CARD).pack(anchor="w", padx=15)
            self.label(box, name, 9, MUTED, False, CARD).pack(anchor="w", padx=15, pady=(2, 14))

        lower = tk.Frame(self.content, bg=BG)
        lower.pack(fill="both", expand=True)
        task_card = self.card(lower)
        task_card.pack(side="left", fill="both", expand=True, padx=(0, 10))
        top = tk.Frame(task_card, bg=CARD)
        top.pack(fill="x", padx=18, pady=(16, 8))
        self.label(top, "今日冒險任務", 13, TEXT, True, CARD).pack(side="left")
        self.button(top, "+ 新增任務", lambda: self.show_page("任務管理"), padx=10, pady=6).pack(side="right")
        if not tasks:
            self.label(task_card, "今天還沒有任務，新增一項小挑戰吧！", 10, MUTED, False, CARD).pack(pady=25)
        for task in tasks[:5]:
            row = tk.Frame(task_card, bg=CARD)
            row.pack(fill="x", padx=18, pady=7)
            mark = "✓" if task["completed"] else "○"
            color = "#68A98A" if task["completed"] else PURPLE
            self.label(row, mark, 14, color, True, CARD).pack(side="left")
            self.label(row, task["title"], 10, TEXT if not task["completed"] else MUTED,
                       task["completed"], CARD).pack(side="left", padx=10)
            self.label(row, f"+{task['xp']} XP", 9, PURPLE_DARK, True, CARD).pack(side="right")
        quote = self.card(lower)
        quote.configure(width=220)
        quote.pack_propagate(False)
        quote.pack(side="right", fill="y")
        self.label(quote, "今日小提醒", 12, TEXT, True, CARD).pack(anchor="w", padx=17, pady=(18, 12))
        self.label(quote, "🌱", 34, TEXT, False, CARD).pack(pady=5)
        self.label(quote, "不需要一次做到完美，\n只要比昨天前進一點點。", 10, MUTED, False, CARD,
                   justify="center").pack(padx=12, pady=8)

    def page_tasks(self):
        top = self.card(self.content)
        top.pack(fill="x", pady=(0, 16))
        self.label(top, "建立今日新任務", 13, TEXT, True, CARD).pack(anchor="w", padx=18, pady=(15, 8))
        form = tk.Frame(top, bg=CARD)
        form.pack(fill="x", padx=18, pady=(0, 16))
        self.task_title = tk.Entry(form, font=FONT, relief="solid", bd=1, highlightthickness=0)
        self.task_title.insert(0, "輸入任務名稱")
        self.task_title.pack(side="left", fill="x", expand=True, ipady=8, padx=(0, 8))
        self.task_category = ttk.Combobox(form, values=["學習", "健康", "生活", "興趣"], state="readonly", width=9, font=FONT)
        self.task_category.set("生活")
        self.task_category.pack(side="left", padx=5, ipady=5)
        self.task_xp = ttk.Combobox(form, values=["10", "15", "20", "30"], state="readonly", width=5, font=FONT)
        self.task_xp.set("10")
        self.task_xp.pack(side="left", padx=5, ipady=5)
        self.button(form, "新增任務", self.add_task).pack(side="left", padx=(8, 0))

        listing = self.card(self.content)
        listing.pack(fill="both", expand=True)
        self.label(listing, "任務清單", 13, TEXT, True, CARD).pack(anchor="w", padx=18, pady=(16, 8))
        self.task_list_area = tk.Frame(listing, bg=CARD)
        self.task_list_area.pack(fill="both", expand=True, padx=18, pady=(0, 15))
        self.refresh_task_list()

    def refresh_task_list(self):
        for w in self.task_list_area.winfo_children():
            w.destroy()
        tasks = self.db.tasks_today()
        if not tasks:
            self.label(self.task_list_area, "目前沒有任務。", 10, MUTED, False, CARD).pack(pady=20)
        for task in tasks:
            row = tk.Frame(self.task_list_area, bg="#FCFBFE", highlightbackground=LINE, highlightthickness=1)
            row.pack(fill="x", pady=5)
            status = "已完成 ✓" if task["completed"] else "尚未完成"
            self.label(row, task["title"], 11, TEXT, True, "#FCFBFE").pack(side="left", padx=13, pady=12)
            self.label(row, f"{task['category']}  ·  +{task['xp']} XP", 9, MUTED, False, "#FCFBFE").pack(side="left", padx=10)
            if task["completed"]:
                self.label(row, status, 9, "#5C9B7D", True, "#FCFBFE").pack(side="right", padx=14)
            else:
                self.button(row, "完成任務", lambda tid=task["id"]: self.finish_task(tid),
                            bg=MINT, fg="#397A5B").pack(side="right", padx=10, pady=7)

    def add_task(self):
        title = self.task_title.get().strip()
        if not title or title == "輸入任務名稱":
            messagebox.showwarning("提醒", "請先輸入任務名稱。")
            return
        self.db.add_task(title, self.task_category.get(), int(self.task_xp.get()))
        self.task_title.delete(0, "end")
        self.refresh_task_list()

    def finish_task(self, task_id):
        if self.db.complete_task(task_id):
            messagebox.showinfo("任務完成！", "太棒了！已獲得經驗值，繼續累積你的成長吧 ✨")
        self.refresh_task_list()

    def page_character(self):
        player = self.db.player()
        level, current_xp, title = self.player_level(player["xp"])
        panel = tk.Frame(self.content, bg="#F0EAFE", highlightbackground="#E3D9FA", highlightthickness=1)
        panel.pack(fill="x", pady=(0, 16))
        self.label(panel, "🧑🏻‍🚀", 70, TEXT, False, "#F0EAFE").pack(pady=(22, 5))
        self.label(panel, player["name"], 17, TEXT, True, "#F0EAFE").pack()
        self.label(panel, f"Lv. {level}｜{title}", 11, PURPLE_DARK, True, "#F0EAFE").pack(pady=5)
        self.label(panel, f"累積經驗值：{player['xp']} XP", 10, MUTED, False, "#F0EAFE").pack(pady=(0, 14))
        box = self.card(self.content)
        box.pack(fill="x")
        self.label(box, "下一階段成長進度", 12, TEXT, True, CARD).pack(anchor="w", padx=18, pady=(17, 8))
        self.progress_bar(box, current_xp, 100, PURPLE, "#F0EDF7", 14)
        self.label(box, f"距離下一級還差 {100-current_xp} XP", 10, MUTED, False, CARD).pack(anchor="w", padx=18, pady=(8, 16))
        self.label(self.content, "完成任務即可獲得 XP，累積 100 XP 升級一次。", 9, MUTED, False, BG).pack(anchor="w", pady=14)

    def page_achievements(self):
        player = self.db.player()
        completed = player["total_completed"]
        badges = [
            ("🌱", "踏出第一步", "完成第 1 個任務", completed >= 1, PINK),
            ("⭐", "持續前進", "完成 5 個任務", completed >= 5, YELLOW),
            ("🏅", "任務達人", "完成 10 個任務", completed >= 10, BLUE),
            ("🏆", "探索大師", "完成 25 個任務", completed >= 25, MINT),
        ]
        grid = tk.Frame(self.content, bg=BG)
        grid.pack(fill="both", expand=True)
        for i, (emoji, name, desc, unlocked, tint) in enumerate(badges):
            box = self.card(grid)
            box.grid(row=i//2, column=i%2, sticky="nsew", padx=8, pady=8)
            grid.grid_columnconfigure(i%2, weight=1)
            grid.grid_rowconfigure(i//2, weight=1)
            self.label(box, emoji if unlocked else "🔒", 38, TEXT, False, CARD).pack(pady=(22, 8))
            self.label(box, name, 13, TEXT, True, CARD).pack()
            self.label(box, desc, 9, MUTED, False, CARD).pack(pady=5)
            self.label(box, "已解鎖" if unlocked else "尚未解鎖",
                       9, "#5C9B7D" if unlocked else MUTED, True, CARD).pack(pady=(5, 20))

    def page_statistics(self):
        stats = self.db.all_stats()
        total = stats["total"] or 0
        done = stats["done"] or 0
        rate = int(done / total * 100) if total else 0
        player = self.db.player()
        cards = tk.Frame(self.content, bg=BG)
        cards.pack(fill="x", pady=(0, 16))
        for i, (title, value, tint) in enumerate([
            ("累積任務", total, BLUE), ("已完成任務", done, MINT),
            ("尚未完成", total-done, PINK), ("整體完成率", f"{rate}%", YELLOW)
        ]):
            box = self.card(cards)
            box.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 9, 0))
            cards.grid_columnconfigure(i, weight=1)
            self.label(box, title, 9, MUTED, False, CARD).pack(anchor="w", padx=14, pady=(15, 5))
            self.label(box, str(value), 21, TEXT, True, CARD).pack(anchor="w", padx=14, pady=(0, 15))
        panel = self.card(self.content)
        panel.pack(fill="x")
        self.label(panel, "任務完成概況", 13, TEXT, True, CARD).pack(anchor="w", padx=18, pady=(18, 12))
        self.progress_bar(panel, done, total, "#79B99A", "#F0EDF7", 18)
        self.label(panel, f"目前完成 {done} 項，共 {total} 項任務。", 10, MUTED, False, CARD).pack(anchor="w", padx=18, pady=12)
        self.label(self.content, f"目前累積獲得 {player['xp']} XP，繼續保持！", 10, PURPLE_DARK, True, BG).pack(anchor="w", pady=15)

    def on_close(self):
        self.db.close()
        self.destroy()


if __name__ == "__main__":
    app = LifeQuestApp()
    app.mainloop()
