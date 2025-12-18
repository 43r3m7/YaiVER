import google.generativeai as genai
import datetime
import os
import time 
from duckduckgo_search import DDGS 
import customtkinter as ctk 
from plyer import notification 
import tkinter as tk 
from tkinter import filedialog 
import PyPDF2 
import docx 
import smtplib #Mail sunucusuna bağlanmak için
from email.mime.text import MIMEText #Mailin formatı için

# === TEMEL AYARLAR ===
GOOGLE_API_KEY = "Buraya_API_Giriniz" 

# Mail Gönderme Ayarları (Gmail İçin)
GONDEREN_MAIL = "gonderici_mail@gmail.com"
MAIL_SIFRESI = "16_haneli_mail_sifresi"
ALICI_MAIL = "alici_mail@gmail.com"

genai.configure(api_key=GOOGLE_API_KEY)

# === DOSYA YOLLARI ===
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MEMORY_FILE = os.path.join(BASE_DIR, "user_memory.txt")
SCHEDULE_FILE = os.path.join(BASE_DIR, "scheduled_reminders.txt")

REMINDER_CHECK_INTERVAL_MS = 10000 

# === 🛠️ AKILLI MODEL SEÇİCİ (HATA ÖNLEYİCİ) ===
def model_bul():
    """Kullanıcının hesabındaki çalışan modeli otomatik bulur."""
    print("--- Uygun Yapay Zeka Modeli Aranıyor... ---")
    try:
        # Mevcut modelleri listele
        modeller = []
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                modeller.append(m.name)
        
        print(f"Bulunan Modeller: {modeller}")

        # Öncelik sırasına göre en iyisini seç
        tercihler = ['models/gemini-1.5-flash', 'models/gemini-1.0-pro', 'models/gemini-pro']
        
        for tercih in tercihler:
            if tercih in modeller:
                print(f"✅ SEÇİLEN MODEL: {tercih}")
                # 'models/' kısmını atmamız gerekebilir, kütüphaneye göre değişir
                return list_modellerden_temizle(tercih)
        
        # Hiçbiri yoksa listedeki ilkini al
        if modeller:
            secilen = modeller[0]
            print(f"⚠️ Tercihler yok, varsayılan seçildi: {secilen}")
            return list_modellerden_temizle(secilen)
            
        return "gemini-pro" # Hata olursa varsayılan
        
    except Exception as e:
        print(f"⚠️ Model arama hatası: {e}. Varsayılan 'gemini-pro' deneniyor.")
        return "gemini-pro"

def list_modellerden_temizle(model_ismi):
    """ 'models/gemini-pro' formatını 'gemini-pro'ya çevirir """
    return model_ismi.replace("models/", "")

# === HAFIZA YÜKLEME ===
def hafizayi_yukle() -> str:
    if not os.path.exists(MEMORY_FILE): return ""
    try:
        with open(MEMORY_FILE, "r", encoding="utf-8") as f:
            return f.read().strip()
    except Exception as e:
        print(f"[HAFIZA HATASI]: {e}")
        return ""

# ===============================================
# === ARAÇ FONKSİYONLARI (TOOLS) ===
# ===============================================

def internet_arama(arama_sorgusu: str) -> str:
    print(f"[🌐 YaiVER İnternette: '{arama_sorgusu}']")
    try:
        results = DDGS().text(arama_sorgusu, region='tr-tr', max_results=3)
        if not results: return "Arama sonucunda net bir bilgi bulunamadı."
        text_results = f"SORGU: {arama_sorgusu}\nTARİH: {datetime.datetime.now()}\n\nBULUNANLAR:\n"
        for i, row in enumerate(results):
            text_results += f"- {row.get('title','')}: {row.get('body','')}\n"
        return text_results
    except Exception as e: return f"İnternet hatası: {e}"

def bilgiyi_kaydet(bilgi: str) -> str:
    try:
        with open(MEMORY_FILE, "a", encoding="utf-8") as f: f.write(bilgi + "\n")
        return f"Bilgi kaydedildi: '{bilgi}'"
    except Exception as e: return f"Kayıt hatası: {e}"

def hatirlatma_olustur(baslik: str, zaman_detayi: str) -> str:
    try:
        with open(SCHEDULE_FILE, "a", encoding="utf-8") as f:
            f.write(f"{baslik}|{zaman_detayi}\n")
        return f"Hatırlatma başarıyla kuruldu: '{baslik}' ({zaman_detayi})."
    except Exception as e: return f"Hata: {e}"

def hesap_makinesi(islem: str) -> str:
    try: return f"Sonuç: {eval(islem):,}" 
    except: return "Hesaplama hatası."

def dosya_incele(dosya_yolu: str) -> str:
    print(f"[📁 Okunuyor: '{dosya_yolu}']")
    dosya_yolu = dosya_yolu.strip().replace('"', '').replace("'", "")
    if not os.path.exists(dosya_yolu): return "Dosya bulunamadı."
    ext = os.path.splitext(dosya_yolu)[1].lower()
    try:
        content = ""
        if ext == ".pdf":
            reader = PyPDF2.PdfReader(dosya_yolu)
            for page in reader.pages: content += page.extract_text() or ""
        elif ext == ".docx":
            doc = docx.Document(dosya_yolu)
            content = '\n'.join([p.text for p in doc.paragraphs])
        elif ext in [".txt", ".py", ".c", ".html", ".css", ".js", ".sql", ".log"]:
            with open(dosya_yolu, 'r', encoding='utf-8', errors='ignore') as f: content = f.read()
        else: return "Dosya türü desteklenmiyor."
        return f"İçerik ({ext}):\n{content[:8000]}" 
    except Exception as e: return f"Okuma hatası: {e}"

def belge_olustur(dosya_adi: str, icerik: str) -> str:
    print(f"[📝 Belge: '{dosya_adi}']")
    try:
        masaustu = os.path.join(os.path.join(os.environ['USERPROFILE']), 'Desktop')
        if not os.path.exists(masaustu): masaustu = os.path.join(os.path.expanduser('~'), 'Desktop')
        if "." not in dosya_adi: dosya_adi += ".txt"
        tam_yol = os.path.join(masaustu, dosya_adi)
        if dosya_adi.endswith(".docx"):
            doc = docx.Document()
            for line in icerik.split('\n'): doc.add_paragraph(line)
            doc.save(tam_yol)
        else:
            with open(tam_yol, "w", encoding="utf-8") as f: f.write(icerik)
        return f"Masaüstüne kaydedildi: {tam_yol}"
    except Exception as e: return f"Hata: {e}"



# === MAIL GÖNDERME FONKSİYONU  ===
def mail_gonder(baslik, mesaj_icerigi):
    """Hatırlatma zamanı gelince mail atar."""
    try:
        msg = MIMEText(mesaj_icerigi)
        msg['Subject'] = f"🔔 YaiVER Hatırlatma: {baslik}"
        msg['From'] = GONDEREN_MAIL
        msg['To'] = ALICI_MAIL

        # Gmail sunucusuna bağlan (SSL ile güvenli - Port 465)
        with smtplib.SMTP_SSL('smtp.gmail.com', 465) as server:
            server.login(GONDEREN_MAIL, MAIL_SIFRESI)
            server.send_message(msg)
        
        print(f"📧 Mail başarıyla gönderildi: {baslik}")
        return True
    except Exception as e:
        print(f"❌ Mail Gönderme Hatası: {e}")
        return False

# ===============================================
# === ARAYÜZ (GUI) ===
# ===============================================

class ChatbotApp(ctk.CTk):
    def __init__(self, model, system_instruction):
        super().__init__()
        self.model = model
        
        initial_history = [
            {"role": "user", "parts": [system_instruction]},
            {"role": "model", "parts": ["Anlaşıldı. YaiVER olarak göreve hazırım."]}
        ]
        
        self.chat = self.model.start_chat(history=initial_history)
        self.secilen_dosya = None

        self.title("YaiVER - Akıllı Asistan")
        self.geometry("900x680")
        ctk.set_appearance_mode("Dark")
        ctk.set_default_color_theme("dark-blue")
        
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=0)

        self.chat_frame = ctk.CTkFrame(self, corner_radius=15, fg_color="#1a1a1a")
        self.chat_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        self.chat_frame.grid_columnconfigure(0, weight=1)
        self.chat_frame.grid_rowconfigure(1, weight=1)

        self.logo = ctk.CTkLabel(self.chat_frame, text="YaiVER", font=("Arial", 32, "bold"), text_color="#3b82f6")
        self.logo.grid(row=0, column=0, pady=(15, 0), sticky="n")
        
        self.slogan = ctk.CTkLabel(self.chat_frame, text="Yapay Zeka Destekli Yazılım ve Ofis Asistanı", font=("Arial", 12), text_color="gray")
        self.slogan.grid(row=0, column=0, pady=(50, 10), sticky="n")

        self.textbox = ctk.CTkTextbox(self.chat_frame, width=800, corner_radius=10, font=("Arial", 13), state="disabled", fg_color="#2b2b2b")
        self.textbox.grid(row=1, column=0, padx=15, pady=(10, 15), sticky="nsew")

        self.input_frame = ctk.CTkFrame(self, height=60, corner_radius=0, fg_color="transparent")
        self.input_frame.grid(row=1, column=0, padx=20, pady=20, sticky="ew")
        self.input_frame.grid_columnconfigure(1, weight=1)

        self.btn_file = ctk.CTkButton(self.input_frame, text="+ Dosya", width=90, height=45, font=("Arial", 12, "bold"), fg_color="#4b5563", hover_color="#374151", command=self.sec_dosya)
        self.btn_file.grid(row=0, column=0, padx=(0,10))

        self.entry = ctk.CTkEntry(self.input_frame, placeholder_text="Buraya yazın...", height=45, font=("Arial", 13))
        self.entry.grid(row=0, column=1, sticky="ew")
        self.entry.bind("<Return>", self.gonder)

        self.btn_send = ctk.CTkButton(self.input_frame, text="GÖNDER", width=100, height=45, font=("Arial", 12, "bold"), fg_color="#2563eb", hover_color="#1d4ed8", command=self.gonder)
        self.btn_send.grid(row=0, column=2, padx=(10,0))

        self.hatirlatma_kontrol()
        self.ekrana_yaz("YaiVER", "Sistem hazır. Seni dinliyorum!")

    def sec_dosya(self):
        path = filedialog.askopenfilename()
        if path:
            self.secilen_dosya = path
            self.entry.delete(0, "end")
            self.entry.insert(0, f"Şu dosyayı incele: {os.path.basename(path)}")
            self.ekrana_yaz("Sistem", f"Dosya seçildi: {path}")

    def ekrana_yaz(self, sender, msg):
        self.textbox.configure(state="normal")
        color = "#1F6AA5" if sender == "Sen" else "#2FA572" if sender == "YaiVER" else "#A5A52A"
        self.textbox.tag_config(sender, foreground=color)
        self.textbox.insert("end", f"[{datetime.datetime.now().strftime('%H:%M')}] {sender}: {msg}\n", sender)
        self.textbox.see("end")
        self.textbox.configure(state="disabled")

    def gonder(self, event=None):
        msg = self.entry.get()
        if not msg: return
        self.ekrana_yaz("Sen", msg)
        self.entry.delete(0, "end")
        self.send_with_retry(msg)

    def send_with_retry(self, msg, retry_count=0):
        self.after(100, lambda: self.cevapla(msg, retry_count))

    def cevapla(self, msg, retry_count):
        try:
            if self.secilen_dosya and "dosyayı incele" in msg:
                icerik = dosya_incele(self.secilen_dosya)
                prompt = f"Kullanıcı bir dosya yükledi. İçeriği:\n{icerik}\n\nKullanıcı sorusu: {msg}"
                self.secilen_dosya = None 
                response = self.chat.send_message(prompt)
            else:
                response = self.chat.send_message(msg)

            while response.candidates[0].content.parts and response.candidates[0].content.parts[0].function_call:
                fc = response.candidates[0].content.parts[0].function_call
                fname = fc.name
                args = dict(fc.args)
                if fname in globals():
                    self.ekrana_yaz("Sistem", f"Çalışıyor: {fname}...")
                    tool_result = globals()[fname](**args)
                else: tool_result = "Fonksiyon bulunamadı."
                response = self.chat.send_message([{"function_response": {"name": fname, "response": {"result": tool_result}}}])

            self.ekrana_yaz("YaiVER", response.text)

        except Exception as e:
            if "429" in str(e):
                self.ekrana_yaz("Sistem", "⚠️ Hız Sınırı (429). Biraz bekleniyor...")
            else: self.ekrana_yaz("Sistem", f"Hata: {e}")

    def hatirlatma_kontrol(self):
        if not os.path.exists(SCHEDULE_FILE):
            self.after(10000, self.hatirlatma_kontrol)
            return

        try:
            now = datetime.datetime.now()
            with open(SCHEDULE_FILE, "r", encoding="utf-8") as f: lines = f.readlines()
            new_lines = []
            degisiklik_var = False

            for line in lines:
                line = line.strip()
                if not line: continue
                try:
                    parts = line.split('|')
                    if len(parts) != 2: 
                        new_lines.append(line + "\n"); continue

                    baslik, zaman = parts
                    hedef = datetime.datetime.strptime(zaman, "%Y-%m-%d %H:%M")

                    if hedef <= now:
                        # MASAÜSTÜ BİLDİRİMİ
                        self.ekrana_yaz("BİLDİRİM", f"🔔 {baslik}")
                        try: notification.notify(title="YaiVER", message=baslik, timeout=10)
                        except: pass
                        
                        # MAIL GÖNDERME İŞLEMİ
                        print(f"📧 Mail gönderiliyor: {baslik}")
                        mail_sonuc = mail_gonder(baslik, f"Merhaba,\n\nYaiVER hatırlatıcınız zamanı geldi:\n\n📌 KONU: {baslik}\n⏰ ZAMAN: {zaman}\n\nİyi çalışmalar,\nYaiVER Asistan")
                        
                        if mail_sonuc: self.ekrana_yaz("Sistem", "✅ Mail gönderildi.")
                        else: self.ekrana_yaz("Sistem", "❌ Mail gönderilemedi (Şifre/Ayarları kontrol et).")

                        degisiklik_var = True 
                    else:
                        new_lines.append(line + "\n")
                except: new_lines.append(line + "\n")

            if degisiklik_var:
                with open(SCHEDULE_FILE, "w", encoding="utf-8") as f: f.writelines(new_lines)

        except: pass
        self.after(10000, self.hatirlatma_kontrol)


# === SİSTEM TALİMATI ===
yuklenen_hafiza = hafizayi_yukle()

SYSTEM_INSTRUCTION = (
    f"ŞU AN: {datetime.datetime.now()}. Sen YaiVER adında bir asistansın. "
    f"KULLANICI HAKKINDA BİLİNENLER (HAFIZA): {yuklenen_hafiza}\n\n"
    "ÖNEMLİ: Hatırlatma kurarken 'hatirlatma_olustur' fonksiyonunu kullan. "
    "Zaman formatını KESİNLİKLE 'YYYY-MM-DD HH:MM' olarak ver (Örn: 2025-12-12 14:30). "
    "İNTERNET: 'internet_arama' sonuçlarını OKU ve soruyu cevapla. "
    "KOD VE DOSYA: 'belge_olustur' ile dosyaları masaüstüne kaydet."
)


if __name__ == "__main__":
    # --- MODELİ OTOMATİK SEÇ ---
    MODEL_ISMI = model_bul()
    
    print(f"--- BAŞLATILIYOR: {MODEL_ISMI} ---")
    model = genai.GenerativeModel(MODEL_ISMI, tools=[internet_arama, bilgiyi_kaydet, hatirlatma_olustur, hesap_makinesi, dosya_incele, belge_olustur])

    app = ChatbotApp(model, SYSTEM_INSTRUCTION)
    app.mainloop()