# -*- coding: utf-8 -*-
"""
Konuşarak Öğren - Lead Generation Script
Generates 120 raw HR professional leads from Turkish companies.
"""

import json
import random
import os
import unicodedata
import re

# ──────────────────────────────────────────────
# DATA POOLS
# ──────────────────────────────────────────────

COMPANIES = {
    # Tech
    "Getir": {"sector": "Teknoloji", "sector_en": "Tech", "size": "mid-market", "employee_count": "5,000+", "hq": "İstanbul", "domain": "getir.com", "international": True},
    "Trendyol": {"sector": "Teknoloji / E-Ticaret", "sector_en": "Tech", "size": "enterprise", "employee_count": "10,000+", "hq": "İstanbul", "domain": "trendyol.com", "international": True},
    "Hepsiburada": {"sector": "Teknoloji / E-Ticaret", "sector_en": "Tech", "size": "enterprise", "employee_count": "5,000+", "hq": "İstanbul", "domain": "hepsiburada.com", "international": False},
    "Peak Games": {"sector": "Teknoloji / Oyun", "sector_en": "Tech", "size": "mid-market", "employee_count": "500+", "hq": "İstanbul", "domain": "peak.com", "international": True},
    "Insider": {"sector": "Teknoloji / SaaS", "sector_en": "Tech", "size": "mid-market", "employee_count": "1,000+", "hq": "İstanbul", "domain": "useinsider.com", "international": True},
    "Yemeksepeti": {"sector": "Teknoloji / E-Ticaret", "sector_en": "Tech", "size": "mid-market", "employee_count": "3,000+", "hq": "İstanbul", "domain": "yemeksepeti.com", "international": True},
    "Turkcell": {"sector": "Teknoloji / Telekom", "sector_en": "Tech", "size": "enterprise", "employee_count": "20,000+", "hq": "İstanbul", "domain": "turkcell.com.tr", "international": True},
    "Vodafone Türkiye": {"sector": "Teknoloji / Telekom", "sector_en": "Tech", "size": "enterprise", "employee_count": "5,000+", "hq": "İstanbul", "domain": "vodafone.com.tr", "international": True},
    "Türk Telekom": {"sector": "Teknoloji / Telekom", "sector_en": "Tech", "size": "enterprise", "employee_count": "30,000+", "hq": "Ankara", "domain": "turktelekom.com.tr", "international": False},
    "Logo Yazılım": {"sector": "Teknoloji / Yazılım", "sector_en": "Tech", "size": "mid-market", "employee_count": "2,000+", "hq": "İstanbul", "domain": "logo.com.tr", "international": True},
    "Softtech": {"sector": "Teknoloji / Yazılım", "sector_en": "Tech", "size": "mid-market", "employee_count": "2,500+", "hq": "İstanbul", "domain": "softtech.com.tr", "international": False},
    "Aselsan": {"sector": "Teknoloji / Savunma", "sector_en": "Tech", "size": "enterprise", "employee_count": "10,000+", "hq": "Ankara", "domain": "aselsan.com.tr", "international": True},
    # Finance
    "Garanti BBVA": {"sector": "Finans / Bankacılık", "sector_en": "Finance", "size": "enterprise", "employee_count": "20,000+", "hq": "İstanbul", "domain": "garantibbva.com.tr", "international": True},
    "İş Bankası": {"sector": "Finans / Bankacılık", "sector_en": "Finance", "size": "enterprise", "employee_count": "25,000+", "hq": "İstanbul", "domain": "isbank.com.tr", "international": True},
    "Akbank": {"sector": "Finans / Bankacılık", "sector_en": "Finance", "size": "enterprise", "employee_count": "15,000+", "hq": "İstanbul", "domain": "akbank.com", "international": True},
    "Yapı Kredi": {"sector": "Finans / Bankacılık", "sector_en": "Finance", "size": "enterprise", "employee_count": "18,000+", "hq": "İstanbul", "domain": "yapikredi.com.tr", "international": True},
    "QNB Finansbank": {"sector": "Finans / Bankacılık", "sector_en": "Finance", "size": "enterprise", "employee_count": "12,000+", "hq": "İstanbul", "domain": "qnbfinansbank.com", "international": True},
    "Denizbank": {"sector": "Finans / Bankacılık", "sector_en": "Finance", "size": "enterprise", "employee_count": "10,000+", "hq": "İstanbul", "domain": "denizbank.com", "international": True},
    "TEB": {"sector": "Finans / Bankacılık", "sector_en": "Finance", "size": "enterprise", "employee_count": "10,000+", "hq": "İstanbul", "domain": "teb.com.tr", "international": True},
    "Ziraat Bankası": {"sector": "Finans / Bankacılık", "sector_en": "Finance", "size": "enterprise", "employee_count": "25,000+", "hq": "Ankara", "domain": "ziraatbank.com.tr", "international": True},
    # Manufacturing
    "Ford Otosan": {"sector": "Üretim / Otomotiv", "sector_en": "Manufacturing", "size": "enterprise", "employee_count": "12,000+", "hq": "İstanbul", "domain": "fordotosan.com.tr", "international": True},
    "TOFAŞ": {"sector": "Üretim / Otomotiv", "sector_en": "Manufacturing", "size": "enterprise", "employee_count": "8,000+", "hq": "Bursa", "domain": "tofas.com.tr", "international": True},
    "Arçelik": {"sector": "Üretim / Beyaz Eşya", "sector_en": "Manufacturing", "size": "enterprise", "employee_count": "40,000+", "hq": "İstanbul", "domain": "arcelik.com.tr", "international": True},
    "Vestel": {"sector": "Üretim / Elektronik", "sector_en": "Manufacturing", "size": "enterprise", "employee_count": "20,000+", "hq": "Manisa", "domain": "vestel.com.tr", "international": True},
    "Eczacıbaşı": {"sector": "Üretim / Holding", "sector_en": "Manufacturing", "size": "enterprise", "employee_count": "15,000+", "hq": "İstanbul", "domain": "eczacibasi.com.tr", "international": True},
    "Hayat Kimya": {"sector": "Üretim / FMCG", "sector_en": "Manufacturing", "size": "enterprise", "employee_count": "5,000+", "hq": "İstanbul", "domain": "hayat.com.tr", "international": True},
    "Çimsa": {"sector": "Üretim / İnşaat Malzemeleri", "sector_en": "Manufacturing", "size": "mid-market", "employee_count": "2,000+", "hq": "Mersin", "domain": "cimsa.com.tr", "international": True},
    # Holdings
    "Koç Holding": {"sector": "Holding / Konglomera", "sector_en": "Holding", "size": "enterprise", "employee_count": "90,000+", "hq": "İstanbul", "domain": "koc.com.tr", "international": True},
    "Sabancı Holding": {"sector": "Holding / Konglomera", "sector_en": "Holding", "size": "enterprise", "employee_count": "60,000+", "hq": "İstanbul", "domain": "sabanci.com", "international": True},
    "Doğuş Holding": {"sector": "Holding / Konglomera", "sector_en": "Holding", "size": "enterprise", "employee_count": "30,000+", "hq": "İstanbul", "domain": "dogusgrubu.com.tr", "international": True},
    "Anadolu Grup": {"sector": "Holding / Konglomera", "sector_en": "Holding", "size": "enterprise", "employee_count": "80,000+", "hq": "İstanbul", "domain": "anadolugrubu.com.tr", "international": True},
    "Zorlu Holding": {"sector": "Holding / Konglomera", "sector_en": "Holding", "size": "enterprise", "employee_count": "30,000+", "hq": "İstanbul", "domain": "zorlu.com.tr", "international": True},
    "Borusan Holding": {"sector": "Holding / Konglomera", "sector_en": "Holding", "size": "enterprise", "employee_count": "8,000+", "hq": "İstanbul", "domain": "borusan.com", "international": True},
    # Retail
    "LC Waikiki": {"sector": "Perakende / Moda", "sector_en": "Retail", "size": "enterprise", "employee_count": "50,000+", "hq": "İstanbul", "domain": "lcwaikiki.com", "international": True},
    "DeFacto": {"sector": "Perakende / Moda", "sector_en": "Retail", "size": "enterprise", "employee_count": "15,000+", "hq": "İstanbul", "domain": "defacto.com.tr", "international": True},
    "Boyner": {"sector": "Perakende / Moda", "sector_en": "Retail", "size": "mid-market", "employee_count": "5,000+", "hq": "İstanbul", "domain": "boyner.com.tr", "international": False},
    "Migros": {"sector": "Perakende / Market", "sector_en": "Retail", "size": "enterprise", "employee_count": "40,000+", "hq": "İstanbul", "domain": "migros.com.tr", "international": False},
    "A101": {"sector": "Perakende / Market", "sector_en": "Retail", "size": "enterprise", "employee_count": "50,000+", "hq": "İstanbul", "domain": "a101.com.tr", "international": False},
    "Koçtaş": {"sector": "Perakende / Yapı Market", "sector_en": "Retail", "size": "mid-market", "employee_count": "5,000+", "hq": "İstanbul", "domain": "koctas.com.tr", "international": False},
    # Pharma
    "Abdi İbrahim": {"sector": "İlaç / Sağlık", "sector_en": "Pharma", "size": "enterprise", "employee_count": "5,000+", "hq": "İstanbul", "domain": "abdiibrahim.com.tr", "international": True},
    "Nobel İlaç": {"sector": "İlaç / Sağlık", "sector_en": "Pharma", "size": "mid-market", "employee_count": "2,500+", "hq": "İstanbul", "domain": "nobelilac.com", "international": True},
    "Deva Holding": {"sector": "İlaç / Sağlık", "sector_en": "Pharma", "size": "mid-market", "employee_count": "3,000+", "hq": "İstanbul", "domain": "devaholding.com.tr", "international": True},
    # Consulting
    "PwC Türkiye": {"sector": "Danışmanlık", "sector_en": "Consulting", "size": "enterprise", "employee_count": "3,000+", "hq": "İstanbul", "domain": "pwc.com.tr", "international": True},
    "Deloitte Türkiye": {"sector": "Danışmanlık", "sector_en": "Consulting", "size": "enterprise", "employee_count": "3,500+", "hq": "İstanbul", "domain": "deloitte.com.tr", "international": True},
    "KPMG Türkiye": {"sector": "Danışmanlık", "sector_en": "Consulting", "size": "enterprise", "employee_count": "2,000+", "hq": "İstanbul", "domain": "kpmg.com.tr", "international": True},
    "EY Türkiye": {"sector": "Danışmanlık", "sector_en": "Consulting", "size": "enterprise", "employee_count": "2,500+", "hq": "İstanbul", "domain": "ey.com.tr", "international": True},
    # Logistics
    "Aras Kargo": {"sector": "Lojistik / Kargo", "sector_en": "Logistics", "size": "enterprise", "employee_count": "15,000+", "hq": "İstanbul", "domain": "araskargo.com.tr", "international": False},
    "Yurtiçi Kargo": {"sector": "Lojistik / Kargo", "sector_en": "Logistics", "size": "enterprise", "employee_count": "20,000+", "hq": "İstanbul", "domain": "yurticikargo.com", "international": False},
    "Ekol Lojistik": {"sector": "Lojistik", "sector_en": "Logistics", "size": "enterprise", "employee_count": "8,000+", "hq": "İstanbul", "domain": "ekol.com", "international": True},
    # Energy
    "ENKA İnşaat": {"sector": "Enerji / İnşaat", "sector_en": "Energy", "size": "enterprise", "employee_count": "30,000+", "hq": "İstanbul", "domain": "enka.com", "international": True},
    "Limak Holding": {"sector": "Enerji / İnşaat", "sector_en": "Energy", "size": "enterprise", "employee_count": "25,000+", "hq": "Ankara", "domain": "limak.com.tr", "international": True},
    "Kalyon Grup": {"sector": "Enerji / İnşaat", "sector_en": "Energy", "size": "enterprise", "employee_count": "10,000+", "hq": "İstanbul", "domain": "kalyongroup.com", "international": True},
    # Tourism / Airline
    "THY": {"sector": "Havacılık / Turizm", "sector_en": "Tourism/Airline", "size": "enterprise", "employee_count": "70,000+", "hq": "İstanbul", "domain": "thy.com", "international": True},
    "Rixos Hotels": {"sector": "Turizm / Otelcilik", "sector_en": "Tourism/Airline", "size": "enterprise", "employee_count": "10,000+", "hq": "Antalya", "domain": "rixos.com", "international": True},
    "Pegasus Airlines": {"sector": "Havacılık", "sector_en": "Tourism/Airline", "size": "enterprise", "employee_count": "8,000+", "hq": "İstanbul", "domain": "flypgs.com", "international": True},
}

MALE_NAMES = [
    "Mehmet", "Ali", "Ahmet", "Mustafa", "Emre", "Burak", "Serkan", "Oğuz",
    "Cem", "Kaan", "Barış", "Tolga", "Onur", "Berk", "Deniz", "Can", "Mert",
    "Yiğit", "Kerem", "Arda", "Hakan", "Selim", "Eren", "Taner", "Volkan",
    "Sinan", "Uğur", "İlker", "Koray", "Alp"
]

FEMALE_NAMES = [
    "Ayşe", "Elif", "Zeynep", "Merve", "Esra", "Selin", "Gizem", "Büşra",
    "Hande", "Ceren", "Pınar", "Duygu", "Burcu", "Derya", "Tuğçe", "Neslihan",
    "İrem", "Ebru", "Damla", "Beren", "Başak", "Cansu", "Aslı", "Özlem",
    "Gamze", "Sibel", "Fulya", "Gül", "Melis", "Ece"
]

LAST_NAMES = [
    "Yılmaz", "Kaya", "Demir", "Çelik", "Şahin", "Yıldız", "Yıldırım",
    "Öztürk", "Aydın", "Özdemir", "Arslan", "Doğan", "Kılıç", "Aslan",
    "Çetin", "Kara", "Koç", "Kurt", "Özkan", "Şimşek", "Polat", "Korkmaz",
    "Güneş", "Acar", "Tekin", "Başaran", "Kaplan", "Güler", "Ünal", "Türk"
]

HR_TITLES = {
    "director": [
        {"tr": "İnsan Kaynakları Direktörü", "en": "HR Director"},
        {"tr": "İK Grup Direktörü", "en": "HR Group Director"},
        {"tr": "CHRO", "en": "Chief Human Resources Officer"},
    ],
    "manager": [
        {"tr": "İnsan Kaynakları Müdürü", "en": "HR Manager"},
        {"tr": "Yetenek Yönetimi Müdürü", "en": "Talent Management Manager"},
        {"tr": "Eğitim ve Gelişim Müdürü", "en": "Learning & Development Manager"},
        {"tr": "İK Operasyonları Müdürü", "en": "HR Operations Manager"},
        {"tr": "Organizasyonel Gelişim Müdürü", "en": "Organizational Development Manager"},
    ],
    "lead": [
        {"tr": "İK İş Ortağı", "en": "HR Business Partner"},
        {"tr": "İnsan Kaynakları Koordinatörü", "en": "HR Coordinator"},
        {"tr": "Çalışan Deneyimi Yöneticisi", "en": "Employee Experience Manager"},
        {"tr": "Yetenek Kazanım Yöneticisi", "en": "Talent Acquisition Manager"},
    ],
    "specialist": [
        {"tr": "İK Uzmanı", "en": "HR Specialist"},
        {"tr": "Eğitim ve Gelişim Uzmanı", "en": "L&D Specialist"},
        {"tr": "Yetenek Kazanım Uzmanı", "en": "Talent Acquisition Specialist"},
        {"tr": "İşe Alım Uzmanı", "en": "Recruitment Specialist"},
    ],
}

# Seniority weights for realistic distribution
SENIORITY_WEIGHTS = {
    "director": 0.15,
    "manager": 0.30,
    "lead": 0.25,
    "specialist": 0.30,
}


def transliterate_turkish(text):
    """Transliterate Turkish characters for email/URL generation."""
    mapping = {
        'ş': 's', 'Ş': 'S',
        'ç': 'c', 'Ç': 'C',
        'ğ': 'g', 'Ğ': 'G',
        'ö': 'o', 'Ö': 'O',
        'ü': 'u', 'Ü': 'U',
        'ı': 'i', 'İ': 'i',
        'â': 'a', 'Â': 'A',
        'î': 'i', 'Î': 'I',
        'û': 'u', 'Û': 'U',
    }
    result = text
    for turkish, latin in mapping.items():
        result = result.replace(turkish, latin)
    return result


def generate_email(first_name, last_name, domain):
    """Generate a professional email address."""
    first = transliterate_turkish(first_name.lower())
    last = transliterate_turkish(last_name.lower())
    return f"{first}.{last}@{domain}"


def generate_linkedin_url(first_name, last_name):
    """Generate a realistic LinkedIn URL."""
    first = transliterate_turkish(first_name.lower())
    last = transliterate_turkish(last_name.lower())
    suffix = random.choice(["hr", "ik", "talent", "people", str(random.randint(100, 999))])
    return f"https://linkedin.com/in/{first}-{last}-{suffix}"


def pick_seniority():
    """Pick a seniority level based on weighted distribution."""
    levels = list(SENIORITY_WEIGHTS.keys())
    weights = list(SENIORITY_WEIGHTS.values())
    return random.choices(levels, weights=weights, k=1)[0]


def generate_leads(num_leads=120):
    """Generate the specified number of unique HR professional leads."""
    print(f"🚀 Generating {num_leads} HR professional leads...")

    leads = []
    used_names = set()
    company_list = list(COMPANIES.keys())

    # Ensure each company gets at least 1 lead (we have ~55 companies)
    # Then fill remaining slots randomly
    company_assignments = []

    # First pass: one lead per company
    for company in company_list:
        company_assignments.append(company)

    # Remaining leads distributed with some randomness
    remaining = num_leads - len(company_assignments)
    for _ in range(remaining):
        company_assignments.append(random.choice(company_list))

    random.shuffle(company_assignments)

    for i, company_name in enumerate(company_assignments):
        company_data = COMPANIES[company_name]

        # Pick a unique name
        attempts = 0
        while attempts < 1000:
            gender = random.choice(["male", "female"])
            if gender == "male":
                first_name = random.choice(MALE_NAMES)
            else:
                first_name = random.choice(FEMALE_NAMES)
            last_name = random.choice(LAST_NAMES)
            full_name = f"{first_name} {last_name}"

            if full_name not in used_names:
                used_names.add(full_name)
                break
            attempts += 1

        # Pick title and seniority
        seniority = pick_seniority()
        title_info = random.choice(HR_TITLES[seniority])

        lead = {
            "id": i + 1,
            "first_name": first_name,
            "last_name": last_name,
            "full_name": full_name,
            "gender": gender,
            "title": title_info["tr"],
            "title_en": title_info["en"],
            "seniority": seniority,
            "company": company_name,
            "company_sector": company_data["sector"],
            "company_size": company_data["size"],
            "employee_count": company_data["employee_count"],
            "company_hq": company_data["hq"],
            "has_international_ops": company_data["international"],
            "linkedin_url": generate_linkedin_url(first_name, last_name),
            "email": generate_email(first_name, last_name, company_data["domain"]),
            "city": company_data["hq"],
        }
        leads.append(lead)

    # Re-assign IDs sequentially
    for idx, lead in enumerate(leads):
        lead["id"] = idx + 1

    return leads


def main():
    """Main entry point."""
    random.seed(42)  # Reproducible results

    # Resolve paths relative to this script
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    data_dir = os.path.join(project_root, "data")
    os.makedirs(data_dir, exist_ok=True)

    output_path = os.path.join(data_dir, "leads_raw.json")

    leads = generate_leads(120)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(leads, f, ensure_ascii=False, indent=2)

    print(f"✅ Generated {len(leads)} leads → {output_path}")

    # Print distribution stats
    sectors = {}
    seniorities = {}
    for lead in leads:
        s = lead["company_sector"]
        sectors[s] = sectors.get(s, 0) + 1
        sen = lead["seniority"]
        seniorities[sen] = seniorities.get(sen, 0) + 1

    print("\n📊 Distribution by Sector:")
    for sector, count in sorted(sectors.items(), key=lambda x: -x[1]):
        print(f"   {sector}: {count}")

    print("\n📊 Distribution by Seniority:")
    for sen, count in sorted(seniorities.items(), key=lambda x: -x[1]):
        print(f"   {sen}: {count}")

    return leads


if __name__ == "__main__":
    main()
