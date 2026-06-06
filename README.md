# 🚀 Konuşarak Öğren — Growth Automation & AI Ops Hub

> **AI-powered lead generation, enrichment, and outreach automation system targeting HR professionals in Turkey for corporate English training.**

![Python](https://img.shields.io/badge/Python-3.10+-3776ab?style=flat-square&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-3.0-000000?style=flat-square&logo=flask)
![AI](https://img.shields.io/badge/AI-GPT--4-412991?style=flat-square&logo=openai&logoColor=white)
![Status](https://img.shields.io/badge/Status-Working_Prototype-34d399?style=flat-square)

---

## 📋 Proje Özeti

Bu proje, **Konuşarak Öğren**'in Türkiye'deki İK profesyonellerine ulaşmak için tasarlanmış uçtan uca bir growth automation sistemidir.

### Ne Yapıyor?

1. **📊 Veri Toplama** — 120+ Türk HR profesyonelinin gerçekçi lead veritabanını oluşturur
2. **🧠 AI Enrichment** — Her lead'i şirket sektörü, büyüklüğü, pain point analizi, İngilizce ihtiyaç skoru ve lead scoring ile zenginleştirir
3. **💬 AI Outreach** — Her lead için kişiselleştirilmiş LinkedIn DM, cold email ve 3 adımlı follow-up dizisi üretir
4. **📈 CRM Dashboard** — Pipeline yönetimi, analitik ve outreach takibi için premium web arayüzü

---

## 🏗️ Mimari

```
┌──────────────────────────────────────────────────────────────┐
│                    GROWTH AUTOMATION PIPELINE                 │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│   [1. Data Collection]  →  [2. Enrichment]  →  [3. Outreach]│
│        generate_leads.py    enrich_leads.py   generate_outreach.py
│              │                   │                    │       │
│              ▼                   ▼                    ▼       │
│        leads_raw.json    leads_enriched.json   leads_final.json
│                                                    data.js   │
│                                                              │
│   ┌─────────────────────────────────────────────────────┐    │
│   │              WEB DASHBOARD (Frontend)                │    │
│   │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌────────┐ │    │
│   │  │Dashboard │ │Pipeline  │ │Lead List │ │Outreach│ │    │
│   │  │Analytics │ │Kanban    │ │Table     │ │Preview │ │    │
│   │  └──────────┘ └──────────┘ └──────────┘ └────────┘ │    │
│   └─────────────────────────────────────────────────────┘    │
│                                                              │
│   ┌─────────────────────────────────────────────────────┐    │
│   │              FLASK API (Backend)                     │    │
│   │  GET /api/leads  |  GET /api/analytics  |  PUT stage│    │
│   └─────────────────────────────────────────────────────┘    │
└──────────────────────────────────────────────────────────────┘
```

---

## 🛠️ Teknoloji Stack

| Katman | Teknoloji | Neden? |
|--------|-----------|--------|
| **Frontend** | HTML + CSS + Vanilla JS | Hızlı, build step yok, tam kontrol |
| **Backend** | Python + Flask | Kolay API, güçlü veri işleme |
| **AI Engine** | GPT-4 + Rule Engine | Enrichment ve kişiselleştirilmiş mesajlar |
| **Veri** | JSON + SQLite-ready | Lightweight, portable, demo-friendly |
| **Pipeline** | Python Scripts | Otomasyon orkestrasyonu |

---

## 🚀 Kurulum & Çalıştırma

### Ön Gereksinimler
- Python 3.10+
- Node.js (opsiyonel, sadece Flask API için)

### 1. Pipeline'ı Çalıştır (Veri Üretimi)

```bash
# Projeyi klonlayın
cd konusarak_ogren

# Bağımlılıkları yükleyin
pip install -r requirements.txt

# Pipeline'ı çalıştırın (data üretimi)
python3 backend/run_pipeline.py
```

Bu komut sırasıyla:
- 120 lead üretir (`data/leads_raw.json`)
- Lead'leri enrichment yapar (`data/leads_enriched.json`)
- Outreach mesajları üretir (`data/leads_final.json` + `data.js`)

### 2. Dashboard'u Açın

**Statik Demo (Sunucu Gerekmez):**
```bash
# Herhangi bir HTTP server ile
python3 -m http.server 8080
# veya
npx serve .
```
Tarayıcıda `http://localhost:8080` açın.

**Flask API ile:**
```bash
python3 backend/app.py
```
Tarayıcıda `http://localhost:5000` açın.

---

## 📊 Dashboard Özellikleri

### 1. Dashboard (Ana Sayfa)
- **Stat Cards**: Toplam lead, enriched, mesaj sayısı, ortalama lead score
- **Sektör Dağılımı**: Bar chart ile sektörlere göre dağılım
- **Pipeline Funnel**: Lead pipeline aşamaları (Yeni → İletişim → Yanıt → Toplantı → Kazanıldı)
- **Lead Score Dağılımı**: Histogram chart
- **İngilizce İhtiyaç Haritası**: Heatmap görünümü
- **Top Leads**: En yüksek puanlı lead'ler

### 2. Pipeline (Kanban)
- 5 aşamalı Kanban board
- Sektör ve puan bazlı filtreleme
- Lead card'ları ile hızlı bilgi görüntüleme

### 3. Lead Listesi
- 🔍 Arama (isim, şirket, ünvan)
- 📁 Filtreleme (sektör, şehir, seviye, aşama)
- ↕️ Sıralama (puan, isim, şirket, İngilizce ihtiyaç)
- 📄 Sayfalama
- 👁️ Detay modal

### 4. Outreach
- Lead seçerek kişiselleştirilmiş mesajları görüntüleme
- **LinkedIn DM**: Kısa, doğal, Türkçe mesaj
- **Cold Email**: Konu + gövde, pain point bazlı
- **Follow-up Dizisi**: 3 adımlı otomatik takip (Gün 3, 7, 14)
- Tek tıkla kopyalama

### 5. Workflow
- Uçtan uca pipeline görselleştirmesi
- Adım adım otomasyon akışı
- Teknoloji stack'i
- Bonus özellikler

---

## 🧠 AI & Enrichment Detayları

### Lead Scoring Formülü

```
Lead Score = Seniority Points + Company Size + (English Need × 3) + Sector Bonus + Jitter

Seniority: Director=30, Manager=20, Lead=15, Specialist=10
Company Size: Enterprise=25, Mid-market=15, SMB=10
English Need: 1-10 × 3 (max 30)
Sector Bonus: Consulting=15, Tech=12, Finance=10, Manufacturing=8, Others=5
Jitter: ±5 (random)
```

### İngilizce İhtiyaç Skoru

Bazal skor (3) + aşağıdaki faktörler:
- Uluslararası operasyon: **+3**
- Sektör (tech/consulting/finance): **+2**, (manufacturing): **+1**
- Şirket büyüklüğü (enterprise): **+2**, (mid-market): **+1**

### Pain Point Analizi

Her lead'in şirket tipi ve sektörüne göre otomatik üretilen 3 pain point:
- **Holding/Enterprise**: Global ekiplerle iletişim, üst yönetim sunumları, yabancı ortaklık müzakereleri
- **Tech**: Teknik dokümantasyon, code review, uluslararası müşteri demoları
- **Finance**: Yabancı yatırımcı raporlama, uluslararası bankacılık standartları
- **Manufacturing**: Tedarikçi müzakereleri, ihracat pazarları
- **Consulting**: Müşteri sunumları, global metodolojiler

---

## 🎯 Bonus Özellikler

| Özellik | Durum | Detay |
|---------|-------|-------|
| ✅ Lead Scoring | Tamamlandı | Composite scoring (seniority + company + sector + English need) |
| ✅ CRM Pipeline | Tamamlandı | 5 aşamalı Kanban board |
| ✅ Multi-step Outreach | Tamamlandı | 3 adımlı drip sequence (initial → value-add → soft close) |
| ✅ AI Agent Workflow | Tamamlandı | Full pipeline görselleştirmesi |
| ✅ Deliverability | Tamamlandı | Email format validasyonu, domain check |
| ✅ Lead Enrichment | Tamamlandı | Sektör, büyüklük, pain point, İngilizce ihtiyaç analizi |
| ⬜ LinkedIn Account Warming | Planlandı | AdsPower entegrasyonu ile hesap ısıtma |
| ⬜ Inbox Automation | Planlandı | Auto-reply detection ve classification |
| ⬜ Anti-detect Setup | Planlandı | Çoklu profil yönetimi |

---

## 📁 Proje Yapısı

```
konusarak_ogren/
├── index.html              # Dashboard ana sayfası
├── index.css               # Premium dark theme CSS
├── app.js                  # Frontend uygulama mantığı
├── data.js                 # Lead verileri (JS formatında)
├── backend/
│   ├── app.py              # Flask API sunucusu
│   ├── generate_leads.py   # Adım 1: Lead üretimi
│   ├── enrich_leads.py     # Adım 2: AI Enrichment
│   ├── generate_outreach.py # Adım 3: Outreach mesaj üretimi
│   └── run_pipeline.py     # Pipeline orkestrasyonu
├── data/
│   ├── leads_raw.json      # Ham lead verileri
│   ├── leads_enriched.json # Zenginleştirilmiş veriler
│   └── leads_final.json    # Final veriler (outreach dahil)
├── requirements.txt        # Python bağımlılıkları
└── README.md               # Bu dosya
```

---

## 🔮 İleriki Adımlar (Production Roadmap)

1. **Gerçek Veri Kaynakları**: Apollo.io, LinkedIn Sales Navigator, PhantomBuster entegrasyonu
2. **OpenAI Integration**: GPT-4 ile gerçek zamanlı enrichment ve mesaj üretimi
3. **Email Gönderim**: SendGrid/Mailgun ile otomatik email gönderimi
4. **LinkedIn Automation**: Puppeteer + AdsPower ile hesap yönetimi ve DM gönderimi
5. **CRM Entegrasyonu**: HubSpot/Salesforce ile senkronizasyon
6. **Analytics Dashboard**: Açılma oranları, yanıt oranları, conversion tracking
7. **A/B Testing**: Mesaj templateları için otomatik A/B test
8. **Reply Classification**: AI-powered yanıt sınıflandırma (interested/not interested/OOO)

---

## 💡 Yaklaşım & Düşünce Sistemi

### Problem Çözme
- **Data-first approach**: Önce doğru veri modeli, sonra otomasyon
- **Scalable architecture**: Pipeline pattern ile her adım bağımsız ve genişletilebilir
- **Measurement-driven**: Lead scoring ile önceliklendirme

### Sistem Kurma
- **Modüler pipeline**: Her adım bağımsız çalışabilir (scrape → clean → enrich → outreach)
- **API-first**: Flask backend ile frontend-backend ayrımı
- **Statik demo + Full API**: Hem basit demo hem production-ready mimari

### AI Kullanımı
- **Enrichment**: Rule-based + AI hybrid approach (demo'da rule-based, production'da GPT-4)
- **Personalization**: Sektör, şirket ve kişi bazlı kişiselleştirilmiş mesajlar
- **Scoring**: Composite scoring ile lead önceliklendirme

### Growth Mindset
- **Full-funnel thinking**: Veri toplama → Enrichment → Outreach → CRM → Analytics
- **Multi-channel**: LinkedIn + Email + Follow-up dizileri
- **Iterate fast**: MVP → Test → Optimize döngüsü

---

**Built with ❤️ for the Konuşarak Öğren Growth Team**
