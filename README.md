# 🤖 YaiVER - Yapay Zeka Destekli Akıllı Asistan

![Python](https://img.shields.io/badge/Python-3.11-blue?style=for-the-badge&logo=python)
![GUI](https://img.shields.io/badge/Interface-CustomTkinter-green?style=for-the-badge)
![AI](https://img.shields.io/badge/Powered%20By-Google%20Gemini-orange?style=for-the-badge)
![Mail](https://img.shields.io/badge/Notification-SMTP%20Email-red?style=for-the-badge)

**YaiVER**, Python ve Google Gemini API kullanılarak geliştirilmiş, masaüstünüzde çalışan kapsamlı bir kişisel asistandır. Dosya okuma, belge oluşturma, kod yazma, anlık internet araştırması ve akıllı planlama yetenekleriyle günlük iş akışınızı hızlandırmayı hedefler.

---

## 📸 Proje Görselleri

### 🖥️ Modern Arayüz
Kullanıcı dostu, karanlık mod destekli arayüz ile yapay zeka ile sohbet edin.

![YaiVER Arayüzü](images/arayuz.png)

### 📧 E-Posta Bildirim Sistemi
Hatırlatmalarınız sadece masaüstüne değil, anında cebinize E-Posta olarak gelir.

![Mail Bildirimi](images/mail.png)

---

## ✨ Temel Özellikler

Bu proje, tek bir arayüz üzerinden 7 farklı temel yeteneği birleştirir:

### 🧠 1. Kalıcı Hafıza & Kişilik
* Sizi tanır, adınızı, okulunuzu ve tercihlerinizi öğrenir.
* Uygulamayı kapatıp açsanız bile `user_memory.txt` sayesinde sizi hatırlar.

### 📧 2. E-Posta Entegrasyonu (YENİ)
* Hatırlatma kurduğunuzda, zamanı geldiğinde size otomatik olarak **E-Posta gönderir.**
* Konuyu ve zamanı detaylıca bildirir.

### 📝 3. Belge & Kod Üretimi
* **Ofis Modu:** Resmi dilekçe, rapor veya mektup yazıp **Word (.docx)** olarak masaüstüne kaydeder.
* **Yazılım Modu:** Python, C#, HTML, SQL gibi dillerde kod yazar ve dosyayı oluşturur.

### 📂 4. Gelişmiş Dosya Analizi
* Bilgisayarınızdaki **PDF**, **Word** ve **Metin** dosyalarını okur.
* Dosya içeriğini analiz eder, özetler ve dosya hakkındaki sorularınızı yanıtlar.

### 🌐 5. Canlı İnternet Erişimi
* **DuckDuckGo** altyapısını kullanarak güncel olayları (Hava durumu, Dolar kuru, Haberler) anlık olarak araştırır ve raporlar.

### ⏰ 6. Akıllı Planlama
* İleri tarihli görevleri kaydeder.
* Zamanı geldiğinde hem **Windows Masaüstü Bildirimi** hem de **Mail** gönderir.

### 🔢 7. Otomatik Model Seçimi
* Kod, hesabınızdaki en uygun yapay zeka modelini (Flash/Pro) otomatik algılar ve hataların önüne geçer.

---

## 🛠️ Kullanılan Teknolojiler

Proje geliştirilirken aşağıdaki kütüphanelerden yararlanılmıştır:

| Kütüphane | Kullanım Amacı |
| :--- | :--- |
| **`google-generativeai`** | LLM (Gemini) Entegrasyonu |
| **`customtkinter`** | Modern Karanlık Mod Arayüz (GUI) |
| **`smtplib`** | E-Posta Gönderme Protokolü |
| **`duckduckgo-search`** | İnternet Veri Erişimi ve Araştırma |
| **`python-docx`** | Word Dosyası İşlemleri |
| **`PyPDF2`** | PDF Okuma İşlemleri |
| **`plyer`** | Masaüstü Bildirim Sistemi |

---

## 🚀 Kurulum ve Çalıştırma

Projeyi kendi bilgisayarınızda çalıştırmak için adımları takip edin.

### 1. Gereksinimleri Yükleyin
Terminal veya Komut İstemi'nde (CMD) şu komutu çalıştırın:

```bash
pip install google-generativeai customtkinter plyer duckduckgo-search python-docx PyPDF2