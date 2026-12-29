import customtkinter as ctk
from PIL import Image
import os
import sqlite3
import sys
import math
from datetime import datetime, timedelta
import pygame 
import random

# --- Konfigurasi Tema (Pastel Light Mode) ---
ctk.set_appearance_mode("light")  

# --- PALET WARNA PASTEL KAWAII ---
BG_COLOR = "#FFF0F5"       # Lavender Blush
CARD_COLOR = "#FFE4E1"     # Misty Rose
ACCENT_PINK = "#FF69B4"    # Hot Pink
ACCENT_DARK = "#8B5F65"    # Coklat Keunguan
HOVER_PINK = "#FF1493"     # Deep Pink
TEXT_WHITE = "#FFFFFF"     # Putih
COLOR_IN = "#2E8B57"       # Hijau Pastel
COLOR_OUT = "#C70039"      # Merah Pastel

class MoneyCare(ctk.CTk):
    def __init__(self):
        super().__init__()

        # --- Setup Window Utama ---
        self.title("MoneyCare - Catatan & Reminder 💖")
        self.geometry("900x780") 
        self.configure(fg_color=BG_COLOR) 

        # --- Inisialisasi Audio (Pygame) ---
        pygame.mixer.init()

        if getattr(sys, 'frozen', False):
            self.current_path = os.path.dirname(sys.executable)
        else:
            self.current_path = os.path.dirname(os.path.realpath(__file__))

        self.assets_path = os.path.join(self.current_path, "assets")
        self.db_path = os.path.join(self.current_path, "database")

        if not os.path.exists(self.db_path):
            os.makedirs(self.db_path)
            
        try: self.iconbitmap(os.path.join(self.assets_path, "icon.ico"))
        except Exception: pass 

        # --- INISIALISASI BGM ---
        try:
            pygame.mixer.music.load(os.path.join(self.assets_path, "bgm.mp3"))
            pygame.mixer.music.set_volume(0.3) 
            pygame.mixer.music.play(-1) 
        except Exception: pass
        
        self.init_database()
        
        self.TANGGAL_ULTAH_BEBEEE = "09-01" 

        # --- VARIABEL ANIMASI ---
        self.time_step = 0.0
        self.particles = []
        self.is_raining = False

        # --- MEMBUAT 3 HALAMAN ---
        self.home_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.finance_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.recap_frame = ctk.CTkFrame(self, fg_color="transparent") 

        self.setup_home_page()
        self.setup_finance_page()
        self.setup_recap_page()
        
        self.refresh_dashboard()

        self.home_frame.pack(fill="both", expand=True)
        self.bind("<Escape>", lambda event: self.destroy())
        
        self.update_clock()
        self.after(800, self.cek_tutorial) 
        self.after(2000, self.cek_ulang_tahun) 
        self.type_text_effect(self.title_label, "SELAMAT DATANG DI MONEYCARE!", 0)

    # ==========================================
    # SISTEM ANIMASI 🚀 (FIXED ANTI-GLITCH)
    # ==========================================
    def add_hover_effect(self, button):
        # PERBAIKAN: Hanya ubah warna, jangan ubah teks agar ukuran tombol tidak melar!
        base_border = button.cget("border_color")
        base_text_col = button.cget("text_color")
        def on_enter(e): button.configure(text_color=HOVER_PINK, border_color=HOVER_PINK)
        def on_leave(e): button.configure(text_color=base_text_col, border_color=base_border)
        button.bind("<Enter>", on_enter)
        button.bind("<Leave>", on_leave)

    def add_tab_hover(self, button, tab_name):
        def on_enter(e):
            if self.current_tab != tab_name: button.configure(fg_color=CARD_COLOR, text_color=ACCENT_PINK)
        def on_leave(e):
            if self.current_tab != tab_name: button.configure(fg_color=BG_COLOR, text_color=ACCENT_DARK)
        button.bind("<Enter>", on_enter)
        button.bind("<Leave>", on_leave)

    def type_text_effect(self, label_widget, full_text, index):
        if not label_widget.winfo_exists(): return
        if index <= len(full_text):
            label_widget.configure(text=full_text[:index] + "🎀")
            self.after(80, self.type_text_effect, label_widget, full_text, index + 1)
        else: label_widget.configure(text=full_text)

    def animate_floating(self):
        self.time_step += 0.08
        new_y = self.coin_start_y + math.sin(self.time_step) * 15
        if hasattr(self, 'coin_label') and self.coin_label.winfo_exists():
            self.coin_label.place(relx=0.5, y=new_y, anchor="n")
        self.after(30, self.animate_floating)

    def animate_glow_color(self):
        if hasattr(self, 'balance_label') and self.balance_label.winfo_exists():
            colors = [ACCENT_DARK, "#CD5C5C", ACCENT_PINK, "#9370DB"]
            if not hasattr(self, 'glow_idx'): self.glow_idx = 0
            self.balance_label.configure(text_color=colors[self.glow_idx])
            self.glow_idx = (self.glow_idx + 1) % len(colors)
            self.after(1200, self.animate_glow_color)

    def animate_progress_bar(self, bar, target_val, current_val=0.0):
        if not bar.winfo_exists(): return
        if current_val < target_val:
            current_val += 0.03 
            bar.set(min(current_val, target_val))
            self.after(20, self.animate_progress_bar, bar, target_val, current_val)
        else: bar.set(target_val)

    def update_clock(self):
        waktu_sekarang = datetime.now().strftime("%d %B %Y | %H:%M:%S")
        if hasattr(self, 'clock_label') and self.clock_label.winfo_exists():
            self.clock_label.configure(text=f" Waktu: {waktu_sekarang} ")
        self.after(1000, self.update_clock)

    def start_coin_rain(self):
        for _ in range(35): 
            x_pos = random.randint(20, 850); y_pos = random.randint(-800, -50) 
            char = random.choice(["✨", "🪙", "💖", "🌸", "💸"])
            color = random.choice([ACCENT_PINK, "#FFD700", COLOR_IN, "#9370DB"])
            lbl = ctk.CTkLabel(self.finance_frame, text=char, font=("Arial", random.randint(18, 30)), text_color=color, bg_color="transparent")
            lbl.place(x=x_pos, y=y_pos)
            self.particles.append({"widget": lbl, "x": x_pos, "y": y_pos, "speed": random.uniform(4, 9)})
        if not self.is_raining:
            self.is_raining = True; self.animate_rain()

    def animate_rain(self):
        active_particles = []
        for p in self.particles:
            widget = p["widget"]
            if widget.winfo_exists():
                p["y"] += p["speed"]
                if p["y"] < 800: 
                    widget.place(x=p["x"], y=p["y"]); active_particles.append(p)
                else: widget.destroy() 
        self.particles = active_particles
        if self.particles: self.after(20, self.animate_rain)
        else: self.is_raining = False

    # ==========================================
    # DATABASE LOGIC 
    # ==========================================
    def init_database(self):
        db_file = os.path.join(self.db_path, "moneycare.db")
        conn = sqlite3.connect(db_file); c = conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS transaksi (id INTEGER PRIMARY KEY AUTOINCREMENT, jenis TEXT, nominal INTEGER, keterangan TEXT, tanggal TEXT, dompet TEXT)''')
        c.execute('''CREATE TABLE IF NOT EXISTS target (id INTEGER PRIMARY KEY AUTOINCREMENT, nama TEXT, nominal INTEGER)''')
        c.execute('''CREATE TABLE IF NOT EXISTS pengaturan (key TEXT PRIMARY KEY, value TEXT)''')
        try: c.execute("ALTER TABLE transaksi ADD COLUMN dompet TEXT DEFAULT '💵 Tunai'")
        except sqlite3.OperationalError: pass 
        c.execute("SELECT COUNT(*) FROM target")
        if c.fetchone()[0] == 0:
            c.execute("INSERT INTO target (nama, nominal) VALUES ('Konser Bareng 🎫', 2500000)")
            c.execute("INSERT INTO target (nama, nominal) VALUES ('Ngedate Mewah 🥩', 500000)")
        c.execute("INSERT OR IGNORE INTO pengaturan (key, value) VALUES ('tutorial_selesai', 'belum')")
        conn.commit(); conn.close()

    # ==========================================
    # ONBOARDING TUTORIAL & ULTAH & ABOUT
    # ==========================================
    def cek_tutorial(self):
        db_file = os.path.join(self.db_path, "moneycare.db")
        conn = sqlite3.connect(db_file); c = conn.cursor()
        c.execute("SELECT value FROM pengaturan WHERE key='tutorial_selesai'"); status = c.fetchone()[0]; conn.close()
        if status == 'belum': self.munculkan_tutorial()

    def munculkan_tutorial(self):
        popup = ctk.CTkToplevel(self); popup.title("Panduan MoneyCare 📖"); popup.geometry("520x460"); popup.configure(fg_color=BG_COLOR) 
        popup.transient(self); popup.grab_set() 
        header = ctk.CTkFrame(popup, fg_color=ACCENT_PINK, corner_radius=0, height=30); header.pack(fill="x")
        ctk.CTkLabel(header, text=" 🌸 PESAN DARI NABIL 🌸 ", font=("Courier", 14, "bold"), text_color=TEXT_WHITE).pack(pady=5)
        teks_tujuan = ctk.CTkLabel(popup, text="", font=("Courier", 13, "bold"), text_color=ACCENT_DARK, justify="left"); teks_tujuan.pack(pady=20, padx=20, anchor="w")
        panduan_teks = ("Selamat datang di MoneyCare, Bebeee!\n\n📌 CARA PAKAI:\n1. Klik 'Mulai Catat' buat masuk tabungan.\n2. Klik 'Lihat Rekap' buat cek riwayat.\n\n💡 TUGAS PERTAMA KAMU:\nHapus target contoh dari aku (klik ✏️),\nlalu bikin target mimpimu sendiri!\n\nRajin-rajin nabung ya. I love you! 💖")
        self.type_text_effect(teks_tujuan, panduan_teks, 0)
        def tutup_tutorial():
            db_file = os.path.join(self.db_path, "moneycare.db"); conn = sqlite3.connect(db_file); c = conn.cursor()
            c.execute("UPDATE pengaturan SET value='sudah' WHERE key='tutorial_selesai'"); conn.commit(); conn.close(); popup.destroy()
        btn = ctk.CTkButton(popup, text="NGERTI, BEBEEE! 💕", font=("Courier", 14, "bold"), fg_color=CARD_COLOR, border_width=2, border_color=ACCENT_PINK, text_color=ACCENT_DARK, corner_radius=15, width=200, height=45, command=tutup_tutorial)
        btn.pack(pady=10); self.add_hover_effect(btn)

    def cek_ulang_tahun(self):
        if datetime.now().strftime("%m-%d") == self.TANGGAL_ULTAH_BEBEEE: self.munculkan_kejutan_ultah()

    def munculkan_kejutan_ultah(self):
        popup = ctk.CTkToplevel(self); popup.title("🎉 SURPRISE!!! 🎉"); popup.geometry("560x450"); popup.configure(fg_color="#FFC0CB")
        popup.transient(self); popup.grab_set() 
        try: self.suara_ultah = pygame.mixer.Sound(os.path.join(self.assets_path, "pesan_suara.mp3")); self.suara_ultah.play(); pygame.mixer.music.set_volume(0.05) 
        except: pass
        ctk.CTkLabel(popup, text="🎂 HAPPY 19th BIRTHDAY BIDADARIKU! 🎂", font=("Courier", 20, "bold"), text_color="#8B0000").pack(pady=(30, 10))
        pesan_bucin = ("Cieee yang umurnya udah 19 tahun nih yeee! 😍\n\nSemoga di umur yang baru ini kamu makin pinter, makin cantik, makin sabar ngadepin aku, dan pastinya makin rajin nabung pakai aplikasi buatan pacarmu ini! Semua target kita pasti bisa kecapai kok, asalkan kita bareng-bareng terus.\n\nI love you to the moon, back to the earth, nembus inti bumi, dan melesat ke galaksi lain! 🚀🌌💖😘")
        ctk.CTkLabel(popup, text=pesan_bucin, font=("Courier", 13, "bold"), text_color=ACCENT_DARK, justify="center", wraplength=500).pack(pady=10)
        def tutup_kejutan():
            try: self.suara_ultah.stop(); pygame.mixer.music.set_volume(0.3) 
            except: pass
            popup.destroy()
        btn = ctk.CTkButton(popup, text="MAKASIH BEBEEE 💕", font=("Courier", 14, "bold"), fg_color="#FF1493", border_width=2, border_color="#FFF", text_color=TEXT_WHITE, corner_radius=15, width=200, command=tutup_kejutan)
        btn.pack(pady=20); self.add_hover_effect(btn)

    def buka_about_popup(self):
        popup = ctk.CTkToplevel(self); popup.title("About MoneyCare"); popup.geometry("480x320"); popup.configure(fg_color=BG_COLOR)
        popup.transient(self); popup.grab_set() 
        ctk.CTkLabel(popup, text="🌸 ABOUT MONEYCARE 🌸", font=("Courier", 18, "bold"), text_color=ACCENT_PINK).pack(pady=(25, 10))
        info = ("MoneyCare v2.0 (Dual Wallet Edition) 💖\n\nAplikasi ini diciptakan dengan 10.000 baris kode dan 1.000.000 rasa cinta oleh programmer kesayanganmu:\n\n✨ Muhammad Nabil Ghani (24343063) ✨\n\nDibuat eksklusif HANYA untuk bidadari tercantikku, Bebeee. Dilarang keras diduplikasi, karena cintaku ke kamu udah dipatenkan di hati! Wleee 😝💕")
        ctk.CTkLabel(popup, text=info, font=("Courier", 13, "bold"), text_color=ACCENT_DARK, justify="center", wraplength=440).pack(pady=10)
        btn = ctk.CTkButton(popup, text="TUTUP", font=("Courier", 12, "bold"), fg_color=CARD_COLOR, border_width=1, border_color=ACCENT_PINK, text_color=ACCENT_PINK, corner_radius=10, width=100, command=popup.destroy)
        btn.pack(pady=10); self.add_hover_effect(btn)

    # ==========================================
    # LOGIC KEUANGAN MULTI-DOMPET 💳💵
    # ==========================================
    def hitung_saldo(self):
        db_file = os.path.join(self.db_path, "moneycare.db")
        conn = sqlite3.connect(db_file); c = conn.cursor()
        c.execute("SELECT SUM(nominal) FROM transaksi WHERE jenis='masuk' AND dompet='💵 Tunai'"); in_cash = c.fetchone()[0] or 0
        c.execute("SELECT SUM(nominal) FROM transaksi WHERE jenis='keluar' AND dompet='💵 Tunai'"); out_cash = c.fetchone()[0] or 0
        c.execute("SELECT SUM(nominal) FROM transaksi WHERE jenis='masuk' AND dompet='💳 Saldo'"); in_saldo = c.fetchone()[0] or 0
        c.execute("SELECT SUM(nominal) FROM transaksi WHERE jenis='keluar' AND dompet='💳 Saldo'"); out_saldo = c.fetchone()[0] or 0
        conn.close()
        return ((in_cash - out_cash) + (in_saldo - out_saldo), in_cash - out_cash, in_saldo - out_saldo)

    def tambah_transaksi(self, jenis):
        nominal_str = self.entry_nominal.get(); keterangan = self.entry_ket.get(); pilihan_dompet = self.wallet_selector.get() 
        if not nominal_str or not keterangan: self.show_popup("Oops!", "Nominal & Keterangan harus diisi ya! 🥺", COLOR_OUT); return
        try: nominal = int(nominal_str)
        except ValueError: self.show_popup("Oops!", "Nominal harus angka tanpa titik/koma! 😾", COLOR_OUT); return

        db_file = os.path.join(self.db_path, "moneycare.db")
        conn = sqlite3.connect(db_file); c = conn.cursor()
        tanggal = datetime.now().strftime("%Y-%m-%d %H:%M")
        c.execute("INSERT INTO transaksi (jenis, nominal, keterangan, tanggal, dompet) VALUES (?, ?, ?, ?, ?)", (jenis, nominal, keterangan, tanggal, pilihan_dompet))
        conn.commit(); conn.close()
        self.entry_nominal.delete(0, 'end'); self.entry_ket.delete(0, 'end'); self.refresh_dashboard()
        if jenis == 'masuk': self.start_coin_rain(); self.show_popup("Yeay! 🎉", f"Pinter banget nabungnya ke {pilihan_dompet}! Semangat 💖", COLOR_IN)
        else: self.show_popup("Waduh 💸", f"Jajan pakai {pilihan_dompet} tercatat. Jangan boros ya bebeee! 😘", COLOR_OUT)

    def refresh_dashboard(self):
        total, cash, saldo_bank = self.hitung_saldo()
        self.balance_label.configure(text=f"Rp. {total:,}".replace(",", "."))
        self.wallet_breakdown_label.configure(text=f"💵 Tunai: Rp. {cash:,}  |  💳 Saldo: Rp. {saldo_bank:,}".replace(",", "."))

        db_file = os.path.join(self.db_path, "moneycare.db")
        conn = sqlite3.connect(db_file); c = conn.cursor()
        
        for widget in self.target_inner_frame.winfo_children(): widget.destroy()
        c.execute("SELECT id, nama, nominal FROM target")
        for t in c.fetchall():
            t_id, t_nama, t_nom = t
            t_nom_format = f"Rp. {t_nom:,}".replace(",", ".")
            progress_val = total / t_nom if t_nom > 0 else 0
            if progress_val > 1.0: progress_val = 1.0; progress_val = max(0.0, progress_val)

            row_frame = ctk.CTkFrame(self.target_inner_frame, fg_color="transparent"); row_frame.pack(fill="x", pady=5)
            header_target = ctk.CTkFrame(row_frame, fg_color="transparent"); header_target.pack(fill="x")
            ctk.CTkLabel(header_target, text=f"🎀 {t_nama}", font=("Courier", 14, "bold"), text_color=ACCENT_DARK).pack(side="left")
            ctk.CTkLabel(header_target, text=t_nom_format, font=("Courier", 12, "bold"), text_color=ACCENT_PINK).pack(side="right")
            bar_frame = ctk.CTkFrame(row_frame, fg_color="transparent"); bar_frame.pack(fill="x", pady=5)
            bar = ctk.CTkProgressBar(bar_frame, fg_color=BG_COLOR, progress_color="#32CD32", height=14, border_width=1, border_color=ACCENT_PINK)
            bar.pack(side="left", fill="x", expand=True, padx=(0, 10)); bar.set(0) 
            btn_edit = ctk.CTkButton(bar_frame, text="✏️", width=30, height=24, fg_color=CARD_COLOR, text_color=ACCENT_DARK, border_width=1, border_color=ACCENT_PINK, command=lambda i=t_id, nm=t_nama, no=t_nom: self.buka_edit_target(i, nm, no))
            btn_edit.pack(side="right"); self.add_hover_effect(btn_edit)
            self.animate_progress_bar(bar, progress_val)

        for widget in self.history_inner_frame.winfo_children(): widget.destroy()
        c.execute("SELECT id, jenis, nominal, keterangan, tanggal, dompet FROM transaksi ORDER BY id DESC LIMIT 30")
        riwayat = c.fetchall(); conn.close()

        if not riwayat: ctk.CTkLabel(self.history_inner_frame, text="Belum ada catatan nih~", font=("Courier", 14, "italic"), text_color=ACCENT_DARK).pack(pady=20)
        else:
            for item in riwayat:
                t_id, jenis, nom, ket, tgl, dompet = item 
                if not dompet: dompet = "💵 Tunai" 
                nom_format = f"Rp. {nom:,}".replace(",", "."); waktu = tgl.split(" ")[0] 
                
                row_frame = ctk.CTkFrame(self.history_inner_frame, fg_color="transparent"); row_frame.pack(fill="x", pady=3)
                if jenis == 'masuk': teks = f"[+] {nom_format} - {ket} ({dompet}) ({waktu})"; warna = COLOR_IN 
                else: teks = f"[-] {nom_format} - {ket} ({dompet}) ({waktu})"; warna = COLOR_OUT 
                
                ctk.CTkLabel(row_frame, text=teks, font=("Courier", 13, "bold"), text_color=warna).pack(side="left", padx=5)
                btn_edit_hist = ctk.CTkButton(row_frame, text="✏️", width=30, height=24, fg_color="transparent", hover_color="#FFC0CB", text_color=ACCENT_DARK, border_width=1, border_color=ACCENT_DARK, command=lambda i=t_id, j=jenis, n=nom, k=ket, d=dompet: self.buka_edit_transaksi(i, j, n, k, d))
                btn_edit_hist.pack(side="right", padx=5); self.add_hover_effect(btn_edit_hist)

    # ==========================================
    # POPUP ACTION & SETUP HALAMAN LAIN
    # ==========================================
    def show_popup(self, title, message, color_theme=ACCENT_PINK):
        popup = ctk.CTkToplevel(self); popup.title(title); popup.geometry("380x160"); popup.configure(fg_color=BG_COLOR)
        popup.transient(self); popup.grab_set() 
        ctk.CTkLabel(popup, text=message, font=("Courier", 13, "bold"), text_color=ACCENT_DARK, wraplength=320).pack(pady=(30, 20))
        btn = ctk.CTkButton(popup, text="OK", font=("Courier", 12, "bold"), fg_color=CARD_COLOR, border_width=1, border_color=color_theme, text_color=color_theme, width=150, corner_radius=15, command=popup.destroy)
        btn.pack(); self.add_hover_effect(btn)

    def buka_tambah_target(self):
        popup = ctk.CTkToplevel(self); popup.title("Tambah Target 🎯"); popup.geometry("400x260"); popup.configure(fg_color=BG_COLOR)
        popup.transient(self); popup.grab_set() 
        ctk.CTkLabel(popup, text="Mau nabung buat apa nih?", font=("Courier", 16, "bold"), text_color=ACCENT_DARK).pack(pady=15)
        entry_nama = ctk.CTkEntry(popup, width=250, placeholder_text="Nama Target (Cth: Beli Tas)", font=("Courier", 12), fg_color=CARD_COLOR, border_color=ACCENT_PINK, text_color=ACCENT_DARK); entry_nama.pack(pady=5)
        entry_nominal = ctk.CTkEntry(popup, width=250, placeholder_text="Nominal (Cth: 1500000)", font=("Courier", 12), fg_color=CARD_COLOR, border_color=ACCENT_PINK, text_color=ACCENT_DARK); entry_nominal.pack(pady=5)

        def simpan():
            if not entry_nama.get() or not entry_nominal.get(): return
            try: nom = int(entry_nominal.get())
            except: self.show_popup("Oops!", "Nominal harus angka!", COLOR_OUT); return
            db_file = os.path.join(self.db_path, "moneycare.db"); conn = sqlite3.connect(db_file); c = conn.cursor()
            c.execute("INSERT INTO target (nama, nominal) VALUES (?, ?)", (entry_nama.get(), nom)); conn.commit(); conn.close(); popup.destroy(); self.refresh_dashboard()

        btn = ctk.CTkButton(popup, text="SIMPAN", font=("Courier", 14, "bold"), fg_color=CARD_COLOR, border_width=2, border_color=ACCENT_PINK, text_color=ACCENT_DARK, corner_radius=15, command=simpan)
        btn.pack(pady=15); self.add_hover_effect(btn)

    def buka_edit_target(self, t_id, nama, nominal):
        popup = ctk.CTkToplevel(self); popup.title("Edit Target 🎯"); popup.geometry("400x260"); popup.configure(fg_color=BG_COLOR)
        popup.transient(self); popup.grab_set() 
        ctk.CTkLabel(popup, text="Ubah Target Tabungan", font=("Courier", 16, "bold"), text_color=ACCENT_DARK).pack(pady=15)
        entry_nama = ctk.CTkEntry(popup, width=250, font=("Courier", 12), fg_color=CARD_COLOR, border_color=ACCENT_PINK, text_color=ACCENT_DARK); entry_nama.insert(0, nama); entry_nama.pack(pady=5)
        entry_nominal = ctk.CTkEntry(popup, width=250, font=("Courier", 12), fg_color=CARD_COLOR, border_color=ACCENT_PINK, text_color=ACCENT_DARK); entry_nominal.insert(0, str(nominal)); entry_nominal.pack(pady=5)

        def simpan():
            try: baru_nom = int(entry_nominal.get())
            except: self.show_popup("Oops!", "Nominal harus angka!", COLOR_OUT); return
            db_file = os.path.join(self.db_path, "moneycare.db"); conn = sqlite3.connect(db_file); c = conn.cursor()
            c.execute("UPDATE target SET nama=?, nominal=? WHERE id=?", (entry_nama.get(), baru_nom, t_id)); conn.commit(); conn.close(); popup.destroy(); self.refresh_dashboard()

        def hapus():
            db_file = os.path.join(self.db_path, "moneycare.db"); conn = sqlite3.connect(db_file); c = conn.cursor()
            c.execute("DELETE FROM target WHERE id=?", (t_id,)); conn.commit(); conn.close(); popup.destroy(); self.refresh_dashboard()

        btn_f = ctk.CTkFrame(popup, fg_color="transparent"); btn_f.pack(pady=15)
        btn_s = ctk.CTkButton(btn_f, text="SIMPAN", width=100, corner_radius=15, fg_color="transparent", border_width=1, border_color=COLOR_IN, text_color=COLOR_IN, command=simpan)
        btn_s.pack(side="left", padx=5); self.add_hover_effect(btn_s)
        btn_h = ctk.CTkButton(btn_f, text="HAPUS", width=100, corner_radius=15, fg_color="transparent", border_width=1, border_color=COLOR_OUT, text_color=COLOR_OUT, command=hapus)
        btn_h.pack(side="left", padx=5); self.add_hover_effect(btn_h)

    def buka_edit_transaksi(self, t_id, jenis, nominal, ket, dompet):
        popup = ctk.CTkToplevel(self); popup.title("Edit Transaksi ✏️"); popup.geometry("400x340"); popup.configure(fg_color=BG_COLOR)
        popup.transient(self); popup.grab_set() 
        ctk.CTkLabel(popup, text="Perbaiki Catatan", font=("Courier", 16, "bold"), text_color=ACCENT_DARK).pack(pady=15)
        
        entry_ket = ctk.CTkEntry(popup, width=250, font=("Courier", 12), fg_color=CARD_COLOR, border_color=ACCENT_PINK, text_color=ACCENT_DARK); entry_ket.insert(0, ket); entry_ket.pack(pady=5)
        entry_nom = ctk.CTkEntry(popup, width=250, font=("Courier", 12), fg_color=CARD_COLOR, border_color=ACCENT_PINK, text_color=ACCENT_DARK); entry_nom.insert(0, str(nominal)); entry_nom.pack(pady=5)
        wallet_var = ctk.StringVar(value=dompet if dompet else "💵 Tunai")
        opt_wallet = ctk.CTkSegmentedButton(popup, values=["💵 Tunai", "💳 Saldo"], variable=wallet_var, fg_color=BG_COLOR, selected_color=ACCENT_PINK, selected_hover_color=HOVER_PINK, unselected_color=BG_COLOR, unselected_hover_color=CARD_COLOR, text_color=ACCENT_DARK)
        opt_wallet.pack(pady=10)

        def simpan():
            try: baru_nom = int(entry_nom.get())
            except: self.show_popup("Oops!", "Nominal harus angka!", COLOR_OUT); return
            db_file = os.path.join(self.db_path, "moneycare.db"); conn = sqlite3.connect(db_file); c = conn.cursor()
            c.execute("UPDATE transaksi SET nominal=?, keterangan=?, dompet=? WHERE id=?", (baru_nom, entry_ket.get(), wallet_var.get(), t_id))
            conn.commit(); conn.close(); popup.destroy(); self.refresh_dashboard(); self.refresh_recap_data()

        def hapus():
            db_file = os.path.join(self.db_path, "moneycare.db"); conn = sqlite3.connect(db_file); c = conn.cursor()
            c.execute("DELETE FROM transaksi WHERE id=?", (t_id,)); conn.commit(); conn.close(); popup.destroy(); self.refresh_dashboard(); self.refresh_recap_data()

        btn_f = ctk.CTkFrame(popup, fg_color="transparent"); btn_f.pack(pady=15)
        btn_s = ctk.CTkButton(btn_f, text="SIMPAN", width=100, corner_radius=15, fg_color="transparent", border_width=1, border_color=COLOR_IN, text_color=COLOR_IN, command=simpan)
        btn_s.pack(side="left", padx=5); self.add_hover_effect(btn_s)
        btn_h = ctk.CTkButton(btn_f, text="HAPUS", width=100, corner_radius=15, fg_color="transparent", border_width=1, border_color=COLOR_OUT, text_color=COLOR_OUT, command=hapus)
        btn_h.pack(side="left", padx=5); self.add_hover_effect(btn_h)

    # ==========================================
    # HALAMAN 1 (HOME) 
    # ==========================================
    def setup_home_page(self):
        self.btn_about = ctk.CTkButton(self.home_frame, text="ℹ️", font=("Courier", 16), width=30, height=30, corner_radius=15, fg_color=CARD_COLOR, text_color=ACCENT_DARK, border_width=1, border_color=ACCENT_PINK, command=self.buka_about_popup)
        self.btn_about.place(relx=0.95, rely=0.03, anchor="ne"); self.add_hover_effect(self.btn_about)
        self.jp_label = ctk.CTkLabel(self.home_frame, text="MoneyCare Buat Bebeee 💖", font=("Courier", 12, "bold"), text_color=ACCENT_PINK); self.jp_label.pack(pady=(30, 0))
        self.title_label = ctk.CTkLabel(self.home_frame, text="", font=("Courier", 30, "bold"), text_color=ACCENT_DARK); self.title_label.pack(pady=(0, 10)) 
        self.clock_label = ctk.CTkLabel(self.home_frame, text=" Waktu: 00:00:00 ", font=("Courier", 14, "bold"), fg_color=CARD_COLOR, text_color=ACCENT_DARK, corner_radius=15, border_width=1, border_color=ACCENT_PINK); self.clock_label.pack(pady=(0, 30))
        try:
            coin_img = ctk.CTkImage(light_image=Image.open(os.path.join(self.assets_path, "coin.png")), size=(70, 70))
            self.coin_label = ctk.CTkLabel(self.home_frame, text="", image=coin_img)
        except: self.coin_label = ctk.CTkLabel(self.home_frame, text="[ coin.png ]", fg_color=ACCENT_PINK)
        self.coin_start_y = 170; self.coin_label.place(relx=0.5, y=self.coin_start_y, anchor="n")
        ctk.CTkLabel(self.home_frame, text="", height=90).pack()
        try:
            cat_img = ctk.CTkImage(light_image=Image.open(os.path.join(self.assets_path, "cat_idle.png")), size=(180, 180))
            self.cat_label = ctk.CTkLabel(self.home_frame, text="", image=cat_img)
        except: self.cat_label = ctk.CTkLabel(self.home_frame, text="[ cat_idle.png ]", width=180, height=180, fg_color=ACCENT_PINK)
        self.cat_label.pack(pady=10)
        emblem_frame = ctk.CTkFrame(self.home_frame, fg_color="transparent"); emblem_frame.pack(pady=10)
        ctk.CTkLabel(emblem_frame, text=" 🌟 Star Saver ", font=("Courier", 12, "bold"), fg_color="#FFF8DC", text_color="#DAA520", corner_radius=15, border_width=1, border_color="#DAA520", height=30).pack(side="left", padx=5)
        ctk.CTkLabel(emblem_frame, text=" 🍓 Sweet Fund ", font=("Courier", 12, "bold"), fg_color="#FFE4E1", text_color="#CD5C5C", corner_radius=15, border_width=1, border_color="#CD5C5C", height=30).pack(side="left", padx=5)
        ctk.CTkLabel(emblem_frame, text=" 💌 Our Goals ", font=("Courier", 12, "bold"), fg_color="#E6E6FA", text_color="#9370DB", corner_radius=15, border_width=1, border_color="#9370DB", height=30).pack(side="left", padx=5)
        quotes = ["\"Sedikit demi sedikit, lama-lama jadi bukit! ✨\"", "\"Semangat nabungnya sayang! 🚀\"", "\"You can do this, Bebeee! 💕\""]
        ctk.CTkLabel(self.home_frame, text=random.choice(quotes), font=("Courier", 12, "italic"), text_color=ACCENT_DARK).pack(pady=15)
        btn_frame = ctk.CTkFrame(self.home_frame, fg_color="transparent"); btn_frame.pack(pady=5)
        self.start_button = ctk.CTkButton(btn_frame, text="MULAI CATAT ➔", font=("Courier", 16, "bold"), fg_color=ACCENT_PINK, text_color=TEXT_WHITE, border_width=2, border_color=ACCENT_DARK, corner_radius=15, width=200, height=45, command=self.show_finance_page)
        self.start_button.pack(side="left", padx=10); self.add_hover_effect(self.start_button)
        self.recap_button = ctk.CTkButton(btn_frame, text="LIHAT REKAP 📊", font=("Courier", 16, "bold"), fg_color="#D8BFD8", text_color=ACCENT_DARK, border_width=2, border_color=ACCENT_DARK, corner_radius=15, width=200, height=45, command=self.show_recap_page)
        self.recap_button.pack(side="left", padx=10); self.add_hover_effect(self.recap_button)
        self.animate_floating()

    # =========================================================
    # HALAMAN 2 (DASHBOARD) - GRID LAYOUT 
    # =========================================================
    def setup_finance_page(self):
        header_frame = ctk.CTkFrame(self.finance_frame, fg_color="transparent"); header_frame.pack(fill="x", padx=30, pady=(20, 10))
        ctk.CTkLabel(header_frame, text="Dashboard Keuangan 💰", font=("Courier", 22, "bold"), text_color=ACCENT_DARK).pack(side="left")
        btn_back1 = ctk.CTkButton(header_frame, text="⬅ KEMBALI", font=("Courier", 12, "bold"), fg_color=CARD_COLOR, text_color=ACCENT_DARK, border_width=1, border_color=ACCENT_DARK, corner_radius=15, width=80, command=self.show_home_page)
        btn_back1.pack(side="right"); self.add_hover_effect(btn_back1)

        grid_container = ctk.CTkFrame(self.finance_frame, fg_color="transparent")
        grid_container.pack(fill="both", expand=True, padx=30, pady=(5, 15))
        grid_container.columnconfigure(0, weight=1); grid_container.columnconfigure(1, weight=1) 
        grid_container.rowconfigure(0, weight=0); grid_container.rowconfigure(1, weight=1) 

        # KIRI ATAS: KARTU SALDO
        saldo_card = ctk.CTkFrame(grid_container, fg_color="#FFC0CB", border_width=2, border_color=ACCENT_PINK, corner_radius=20)
        saldo_card.grid(row=0, column=0, sticky="nsew", padx=(0, 10), pady=(0, 15))
        ctk.CTkLabel(saldo_card, text="MEMBER: BEBEEE | BANK CINTA NABIL", font=("Courier", 10, "bold"), text_color=ACCENT_DARK).pack(anchor="w", padx=20, pady=(15, 0))
        ctk.CTkLabel(saldo_card, text="TOTAL KEKAYAAN", font=("Courier", 14, "bold"), text_color=ACCENT_DARK).pack(pady=(10, 0))
        self.balance_label = ctk.CTkLabel(saldo_card, text="Rp. 0", font=("Courier", 34, "bold"), text_color=ACCENT_DARK); self.balance_label.pack(pady=(0, 5))
        self.animate_glow_color() 
        self.wallet_breakdown_label = ctk.CTkLabel(saldo_card, text="💵 Tunai: Rp. 0  |  💳 Saldo: Rp. 0", font=("Courier", 11, "bold"), text_color=ACCENT_DARK); self.wallet_breakdown_label.pack(pady=(0, 20))

        # KANAN ATAS: KARTU INPUT
        input_card = ctk.CTkFrame(grid_container, fg_color=CARD_COLOR, border_width=2, border_color=ACCENT_PINK, corner_radius=20)
        input_card.grid(row=0, column=1, sticky="nsew", padx=(10, 0), pady=(0, 15))
        self.wallet_selector = ctk.CTkSegmentedButton(input_card, values=["💵 Tunai", "💳 Saldo"], font=("Courier", 12, "bold"), fg_color=BG_COLOR, selected_color=ACCENT_PINK, selected_hover_color=HOVER_PINK, unselected_color=BG_COLOR, unselected_hover_color=CARD_COLOR, text_color=ACCENT_DARK)
        self.wallet_selector.set("💵 Tunai"); self.wallet_selector.pack(pady=(15, 0), padx=20, fill="x")

        input_inner_frame = ctk.CTkFrame(input_card, fg_color="transparent"); input_inner_frame.pack(pady=10, padx=20, fill="x")
        self.entry_nominal = ctk.CTkEntry(input_inner_frame, placeholder_text="Nominal (Cth: 50000)", font=("Courier", 12, "bold"), fg_color=BG_COLOR, text_color=ACCENT_DARK, border_color=ACCENT_PINK, height=35)
        self.entry_nominal.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.entry_ket = ctk.CTkEntry(input_inner_frame, placeholder_text="Keterangan (Cth: Beli Boba)", font=("Courier", 12, "bold"), fg_color=BG_COLOR, text_color=ACCENT_DARK, border_color=ACCENT_PINK, height=35)
        self.entry_ket.pack(side="left", fill="x", expand=True)

        btn_frame = ctk.CTkFrame(input_card, fg_color="transparent"); btn_frame.pack(pady=(0, 15), padx=20, fill="x")
        btn_nabung = ctk.CTkButton(btn_frame, text="NABUNG 📈", font=("Courier", 14, "bold"), fg_color="#98FB98", text_color=COLOR_IN, border_width=2, border_color=COLOR_IN, corner_radius=15, height=35, command=lambda: self.tambah_transaksi('masuk'))
        btn_nabung.pack(side="left", fill="x", expand=True, padx=(0, 10)); self.add_hover_effect(btn_nabung)
        btn_jajan = ctk.CTkButton(btn_frame, text="JAJAN 📉", font=("Courier", 14, "bold"), fg_color="#FFA07A", text_color=COLOR_OUT, border_width=2, border_color=COLOR_OUT, corner_radius=15, height=35, command=lambda: self.tambah_transaksi('keluar'))
        btn_jajan.pack(side="left", fill="x", expand=True); self.add_hover_effect(btn_jajan)

        # KIRI BAWAH: TARGET TABUNGAN
        target_container = ctk.CTkFrame(grid_container, fg_color="transparent"); target_container.grid(row=1, column=0, sticky="nsew", padx=(0, 10), pady=(0, 0))
        target_header = ctk.CTkFrame(target_container, fg_color="transparent"); target_header.pack(fill="x", pady=(0, 5))
        ctk.CTkLabel(target_header, text="Target Tabungan Kita 🎯", font=("Courier", 14, "bold"), text_color=ACCENT_DARK).pack(side="left")
        btn_add_target = ctk.CTkButton(target_header, text="+ TAMBAH", font=("Courier", 12, "bold"), width=70, height=24, fg_color="#FFF0F5", text_color=ACCENT_DARK, border_width=1, border_color=ACCENT_PINK, corner_radius=10, command=self.buka_tambah_target)
        btn_add_target.pack(side="right"); self.add_hover_effect(btn_add_target)

        self.target_scroll = ctk.CTkScrollableFrame(target_container, fg_color=BG_COLOR, corner_radius=15, border_width=1, border_color=ACCENT_PINK)
        self.target_scroll.pack(fill="both", expand=True) 
        self.target_inner_frame = ctk.CTkFrame(self.target_scroll, fg_color="transparent"); self.target_inner_frame.pack(fill="both", expand=True)

        # KANAN BAWAH: RIWAYAT TERAKHIR
        history_container = ctk.CTkFrame(grid_container, fg_color="transparent"); history_container.grid(row=1, column=1, sticky="nsew", padx=(10, 0), pady=(0, 0))
        hist_header = ctk.CTkFrame(history_container, fg_color="transparent"); hist_header.pack(fill="x", pady=(0, 5))
        ctk.CTkLabel(hist_header, text="Riwayat Terakhir 🎀", font=("Courier", 14, "bold"), text_color=ACCENT_DARK).pack(side="left")
        
        self.history_scroll = ctk.CTkScrollableFrame(history_container, fg_color=CARD_COLOR, border_width=1, border_color=ACCENT_PINK, corner_radius=15)
        self.history_scroll.pack(fill="both", expand=True) 
        self.history_inner_frame = ctk.CTkFrame(self.history_scroll, fg_color="transparent"); self.history_inner_frame.pack(fill="both", expand=True)

    # ==========================================
    # HALAMAN 3 (REKAP) 🌟
    # ==========================================
    def setup_recap_page(self):
        header_frame = ctk.CTkFrame(self.recap_frame, fg_color="transparent"); header_frame.pack(fill="x", padx=30, pady=(20, 10))
        ctk.CTkLabel(header_frame, text="Rekap Pengeluaran 📊", font=("Courier", 22, "bold"), text_color=ACCENT_DARK).pack(side="left")
        btn_back2 = ctk.CTkButton(header_frame, text="⬅ KEMBALI", font=("Courier", 12, "bold"), fg_color=CARD_COLOR, text_color=ACCENT_DARK, border_width=1, border_color=ACCENT_DARK, corner_radius=15, width=80, command=self.show_home_page)
        btn_back2.pack(side="right"); self.add_hover_effect(btn_back2)

        self.tab_nav_frame = ctk.CTkFrame(self.recap_frame, fg_color="transparent"); self.tab_nav_frame.pack(fill="x", padx=30, pady=(0, 15))
        self.tab_list = ["Hari Ini", "Minggu Ini", "Bulan Ini", "Tahun Ini", "Semua Waktu"]
        self.tab_btns = {}; self.tab_frames = {}; self.current_tab = "Hari Ini"
        self.tab_content_container = ctk.CTkFrame(self.recap_frame, fg_color="transparent"); self.tab_content_container.pack(fill="both", expand=True, padx=30, pady=(0, 20))

        for tab_name in self.tab_list:
            btn = ctk.CTkButton(self.tab_nav_frame, text=tab_name, font=("Courier", 12, "bold"), corner_radius=20, height=35, border_width=2, border_color=ACCENT_PINK, command=lambda t=tab_name: self.switch_tab(t))
            btn.pack(side="left", expand=True, padx=4); self.tab_btns[tab_name] = btn; self.add_tab_hover(btn, tab_name)

            tab_bg = ctk.CTkFrame(self.tab_content_container, fg_color="transparent")
            summary_card = ctk.CTkFrame(tab_bg, fg_color=CARD_COLOR, corner_radius=20, border_width=2, border_color=ACCENT_PINK); summary_card.pack(fill="x", pady=(0, 10))
            lbl_masuk = ctk.CTkLabel(summary_card, text="Pemasukan:\nRp. 0", font=("Courier", 16, "bold"), text_color=COLOR_IN); lbl_masuk.pack(side="left", expand=True, pady=15)
            lbl_keluar = ctk.CTkLabel(summary_card, text="Pengeluaran:\nRp. 0", font=("Courier", 16, "bold"), text_color=COLOR_OUT); lbl_keluar.pack(side="left", expand=True, pady=15)

            ctk.CTkLabel(tab_bg, text="Detail Transaksi", font=("Courier", 14, "bold"), text_color=ACCENT_DARK).pack(anchor="w", pady=(10, 5))
            list_scroll = ctk.CTkScrollableFrame(tab_bg, fg_color=BG_COLOR, corner_radius=20, border_width=2, border_color=ACCENT_PINK); list_scroll.pack(fill="both", expand=True, pady=(0, 10))
            self.tab_frames[tab_name] = {"main_frame": tab_bg, "lbl_masuk": lbl_masuk, "lbl_keluar": lbl_keluar, "list_scroll": list_scroll}
        self.switch_tab("Hari Ini")

    def switch_tab(self, selected_tab):
        self.current_tab = selected_tab
        for tab_name in self.tab_list:
            if tab_name == selected_tab:
                self.tab_btns[tab_name].configure(fg_color=ACCENT_PINK, text_color=TEXT_WHITE)
                self.tab_frames[tab_name]["main_frame"].pack(fill="both", expand=True)
            else:
                self.tab_btns[tab_name].configure(fg_color=BG_COLOR, text_color=ACCENT_DARK)
                self.tab_frames[tab_name]["main_frame"].pack_forget()

    def refresh_recap_data(self):
        db_file = os.path.join(self.db_path, "moneycare.db")
        conn = sqlite3.connect(db_file); c = conn.cursor()
        c.execute("SELECT jenis, nominal, keterangan, tanggal, dompet FROM transaksi ORDER BY tanggal DESC")
        semua_transaksi = c.fetchall(); conn.close()

        sekarang = datetime.now()
        hari_ini_str = sekarang.strftime("%Y-%m-%d"); bulan_ini_str = sekarang.strftime("%Y-%m"); tahun_ini_str = sekarang.strftime("%Y") 
        awal_minggu = sekarang - timedelta(days=sekarang.weekday())
        data_rekap = {"Hari Ini": {"masuk": 0, "keluar": 0, "riwayat": []}, "Minggu Ini": {"masuk": 0, "keluar": 0, "riwayat": []}, "Bulan Ini": {"masuk": 0, "keluar": 0, "riwayat": []}, "Tahun Ini": {"masuk": 0, "keluar": 0, "riwayat": []}, "Semua Waktu": {"masuk": 0, "keluar": 0, "riwayat": []}}

        for t in semua_transaksi:
            jenis, nominal, ket, tanggal_str, dompet = t
            if not dompet: dompet = "💵 Tunai" 
            try:
                tgl_obj = datetime.strptime(tanggal_str, "%Y-%m-%d %H:%M")
                tgl_hanya_hari = tgl_obj.strftime("%Y-%m-%d"); tgl_hanya_bulan = tgl_obj.strftime("%Y-%m"); tgl_hanya_tahun = tgl_obj.strftime("%Y")
                if tgl_hanya_hari == hari_ini_str: data_rekap["Hari Ini"][jenis] += nominal; data_rekap["Hari Ini"]["riwayat"].append((jenis, nominal, ket, tanggal_str, dompet))
                if tgl_obj >= awal_minggu: data_rekap["Minggu Ini"][jenis] += nominal; data_rekap["Minggu Ini"]["riwayat"].append((jenis, nominal, ket, tanggal_str, dompet))
                if tgl_hanya_bulan == bulan_ini_str: data_rekap["Bulan Ini"][jenis] += nominal; data_rekap["Bulan Ini"]["riwayat"].append((jenis, nominal, ket, tanggal_str, dompet))
                if tgl_hanya_tahun == tahun_ini_str: data_rekap["Tahun Ini"][jenis] += nominal; data_rekap["Tahun Ini"]["riwayat"].append((jenis, nominal, ket, tanggal_str, dompet))
                data_rekap["Semua Waktu"][jenis] += nominal; data_rekap["Semua Waktu"]["riwayat"].append((jenis, nominal, ket, tanggal_str, dompet))
            except: continue

        for tab_name, data in data_rekap.items():
            refs = self.tab_frames[tab_name]
            refs["lbl_masuk"].configure(text=f"Pemasukan:\nRp. {data['masuk']:,}".replace(",", "."))
            refs["lbl_keluar"].configure(text=f"Pengeluaran:\nRp. {data['keluar']:,}".replace(",", "."))
            for widget in refs["list_scroll"].winfo_children(): widget.destroy()

            if not data["riwayat"]: ctk.CTkLabel(refs["list_scroll"], text="Belum ada catatan nih~", font=("Courier", 13, "italic"), text_color=ACCENT_DARK).pack(pady=20)
            else:
                for item in data["riwayat"]:
                    jenis, nom, ket, tgl, dompet = item
                    nom_format = f"Rp. {nom:,}".replace(",", "."); waktu = tgl.split(" ")[0] 
                    row_frame = ctk.CTkFrame(refs["list_scroll"], fg_color="transparent"); row_frame.pack(fill="x", pady=3)
                    
                    if jenis == 'masuk': ctk.CTkLabel(row_frame, text=f"[+] {nom_format} ({dompet})", font=("Courier", 13, "bold"), text_color=COLOR_IN).pack(side="left", padx=5)
                    else: ctk.CTkLabel(row_frame, text=f"[-] {nom_format} ({dompet})", font=("Courier", 13, "bold"), text_color=COLOR_OUT).pack(side="left", padx=5)
                        
                    ctk.CTkLabel(row_frame, text=f"{ket} ({waktu})", font=("Courier", 12, "bold"), text_color=ACCENT_DARK).pack(side="right", padx=5)

    # --- NAVIGASI ---
    def show_finance_page(self):
        self.home_frame.pack_forget(); self.recap_frame.pack_forget(); self.finance_frame.pack(fill="both", expand=True) 
        self.refresh_dashboard() 

    def show_recap_page(self):
        self.home_frame.pack_forget(); self.finance_frame.pack_forget(); self.recap_frame.pack(fill="both", expand=True)
        self.refresh_recap_data() 

    def show_home_page(self):
        self.finance_frame.pack_forget(); self.recap_frame.pack_forget(); self.home_frame.pack(fill="both", expand=True) 

if __name__ == "__main__":
    app = MoneyCare()
    app.mainloop()