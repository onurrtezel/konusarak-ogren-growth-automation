# -*- coding: utf-8 -*-
"""
Konuşarak Öğren - Lead Enrichment Script
Reads raw leads and enriches with pain points, scores, and insights.
"""

import json
import random
import os

# ──────────────────────────────────────────────
# PAIN POINT POOLS BY SECTOR
# ──────────────────────────────────────────────

PAIN_POINTS = {
    "Tech": [
        "Teknik dokümantasyon ve code review'larda İngilizce ihtiyacı",
        "Uluslararası müşterilerle ürün demo'ları ve sunum becerileri",
        "Global teknik ekiplerle daily standup ve sprint toplantıları",
        "Yabancı iş ortaklarıyla API entegrasyon görüşmeleri",
        "İngilizce teknik mülakat yapabilme kapasitesi",
        "Remote çalışan global ekiplerle async iletişim zorlukları",
        "Uluslararası konferanslarda sunum ve networking",
        "Yabancı yatırımcılara pitch ve fundraising sunumları",
    ],
    "Finance": [
        "Yabancı yatırımcılarla finansal raporlama ve sunum",
        "Uluslararası bankacılık standartlarına uyum eğitimleri",
        "IFRS ve global muhasebe terminolojisi bilgisi",
        "Yabancı düzenleyici kurumlarla iletişim",
        "Cross-border işlemlerde müşteri görüşmeleri",
        "Fintech partnerlerle İngilizce teknik toplantılar",
        "Global risk yönetimi raporlarının hazırlanması",
        "Uluslararası denetim süreçlerinde iletişim",
    ],
    "Manufacturing": [
        "Yabancı tedarikçilerle teknik müzakere ve sözleşme",
        "İhracat pazarlarında müşteri iletişimi ve satış",
        "Uluslararası kalite standartları (ISO) denetimlerinde iletişim",
        "Yabancı mühendislerle ortak Ar-Ge projeleri",
        "Fabrika ziyaretlerinde yabancı heyetlere sunum",
        "Global tedarik zinciri yönetimi toplantıları",
        "İhracat dokümantasyonu ve gümrük süreçleri",
        "JV (Joint Venture) partner toplantılarında iletişim",
    ],
    "Holding": [
        "Global ekiplerle iletişimde dil bariyeri",
        "Üst düzey yöneticilerin İngilizce sunum becerileri",
        "Uluslararası yatırım komitesi toplantıları",
        "Yabancı iştiraklerin yönetim kurulu toplantıları",
        "Cross-functional global proje koordinasyonu",
        "Uluslararası iş geliştirme ve M&A süreçleri",
        "Global talent management ve succession planning",
        "Yabancı CEO ve C-level ile strategic review toplantıları",
    ],
    "Consulting": [
        "Müşteri sunumlarında profesyonel İngilizce kullanımı",
        "Global metodoloji ve framework'lerin uygulanması",
        "Uluslararası proje ekipleriyle koordinasyon",
        "İngilizce proposal ve RFP yazımı",
        "Global bilgi paylaşım platformlarına katkı",
        "Yabancı uzmanlarla bilgi transferi seansları",
        "Uluslararası müşteri porföyü yönetimi",
        "Cross-border proje deliverable'larının hazırlanması",
    ],
    "Retail": [
        "Franchise ve uluslararası marka yönetimi iletişimi",
        "Tedarik zinciri iletişimi ve yabancı supplier görüşmeleri",
        "Uluslararası mağaza açılışlarında koordinasyon",
        "Global trend analizi ve buyer toplantıları",
        "E-ticaret platformlarında uluslararası operasyonlar",
        "Yabancı moda markalarıyla lisans görüşmeleri",
        "Uluslararası perakende fuarlarında networking",
        "Cross-border e-ticaret müşteri hizmetleri",
    ],
    "Pharma": [
        "Uluslararası klinik araştırma koordinasyonu",
        "FDA/EMA gibi düzenleyici kurumlarla yazışma",
        "Global ilaç şirketleriyle lisanslama görüşmeleri",
        "Bilimsel yayın ve kongre sunumları",
        "Uluslararası tedarik ve hammadde müzakereleri",
        "Farmakovijilans raporlaması ve global iletişim",
        "Klinik araştırma verilerinin İngilizce raporlanması",
        "Global AR-GE ortaklık ve teknoloji transferi toplantıları",
    ],
    "Logistics": [
        "Uluslararası kargo ve lojistik ortaklarla koordinasyon",
        "Cross-border gümrük ve ticaret dokümantasyonu",
        "Global lojistik platformlarında teknik iletişim",
        "Yabancı müşterilere operasyonel güncelleme sunumları",
        "Uluslararası depo ve dağıtım ağı yönetimi",
        "Last-mile delivery partnerlerle İngilizce toplantılar",
    ],
    "Energy": [
        "Uluslararası enerji projelerinde müşteri iletişimi",
        "Yabancı mühendislik firmalarıyla teknik koordinasyon",
        "Global ihale süreçlerinde İngilizce dokümantasyon",
        "Enerji sektörü uluslararası konferanslarında sunum",
        "Cross-border proje finansmanı görüşmeleri",
        "Uluslararası EPC sözleşme müzakereleri",
    ],
    "Tourism/Airline": [
        "Uluslararası misafir deneyimi ve hizmet standartları",
        "Global havacılık otoriteleriyle iletişim",
        "Yabancı tur operatörleriyle anlaşma müzakereleri",
        "Uluslararası otelcilik zinciri standartlarına uyum",
        "Çok dilli müşteri hizmetleri yönetimi",
        "Uluslararası uçuş operasyonları koordinasyonu",
    ],
}

# Generic pain points as fallback
GENERIC_PAIN_POINTS = [
    "Çalışanların İngilizce konuşma özgüveni düşük",
    "Mevcut dil eğitimleri konuşma pratiğine odaklanmıyor",
    "İngilizce eğitim ROI'sini ölçmek zor",
    "Her seviyeye aynı eğitim programı uygulanıyor",
    "Çalışanlar İngilizce anlıyor ama konuşamıyor",
    "Online eğitimlere katılım ve motivasyon düşük",
    "Eğitim sonrası İngilizce gelişimi takip edilemiyor",
]

# Sector bonus for scoring
SECTOR_BONUS = {
    "Consulting": 15,
    "Tech": 12,
    "Finance": 10,
    "Manufacturing": 8,
    "Holding": 12,
    "Pharma": 10,
    "Tourism/Airline": 8,
    "Energy": 7,
    "Logistics": 6,
    "Retail": 5,
}

SENIORITY_SCORE = {
    "director": 30,
    "manager": 20,
    "lead": 15,
    "specialist": 10,
}

SIZE_SCORE = {
    "enterprise": 25,
    "mid-market": 15,
    "smb": 10,
    "startup": 5,
}

# ──────────────────────────────────────────────
# OUTREACH ANGLE TEMPLATES
# ──────────────────────────────────────────────

OUTREACH_ANGLES = {
    "Tech": [
        "{company}'deki yazılım ekiplerinin global müşterilerle daha etkili İngilizce iletişim kurmasını sağlayacak konuşma odaklı program önerisi",
        "{company} teknik ekibinin uluslararası projelerde iletişim becerilerini güçlendirmek için kişiselleştirilmiş İngilizce konuşma pratiği",
        "{company}'nin global büyüme hedeflerini destekleyecek, teknik ekiplere özel İngilizce speaking programı",
    ],
    "Finance": [
        "{company}'deki finans profesyonellerinin uluslararası yatırımcı ve müşterilerle güçlü iletişim kurmasını sağlayacak program",
        "{company} çalışanlarının bankacılık İngilizcesini konuşma pratiğiyle güçlendireceği kişiselleştirilmiş eğitim önerisi",
        "{company}'nin uluslararası standartlara uyum sürecinde çalışan İngilizce yetkinliğini artıracak program",
    ],
    "Manufacturing": [
        "{company}'nin ihracat ekibinin yabancı müşteri ve tedarikçilerle daha profesyonel İngilizce iletişim kurmasını sağlayacak program",
        "{company} mühendislerinin uluslararası projelerde teknik İngilizce konuşma becerilerini geliştirmek için özel program",
    ],
    "Holding": [
        "{company} bünyesindeki üst düzey yöneticilerin uluslararası toplantılarda etkili İngilizce sunum yapabilmesi için executive program",
        "{company}'nin global operasyonlarında ekipler arası İngilizce iletişimi güçlendirmek için kurumsal konuşma programı",
    ],
    "Consulting": [
        "{company} danışmanlarının uluslararası müşteri sunumlarında profesyonel İngilizce kullanabilmesi için konuşma pratiği programı",
        "{company}'deki ekiplerin global proje koordinasyonunda İngilizce iletişim becerilerini üst seviyeye taşıyacak program",
    ],
    "Retail": [
        "{company}'nin uluslararası mağaza operasyonlarında ekiplerin İngilizce iletişim kapasitesini artıracak program",
        "{company}'nin global tedarik zinciri ve buyer toplantılarında etkili İngilizce kullanımı için konuşma programı",
    ],
    "Pharma": [
        "{company}'deki bilim insanlarının uluslararası kongre ve araştırma işbirliklerinde İngilizce sunum becerilerini geliştirmek için program",
        "{company}'nin global ilaç şirketleriyle iletişimde İngilizce yetkinliğini artıracak konuşma programı",
    ],
    "Logistics": [
        "{company}'nin uluslararası lojistik operasyonlarında ekiplerin İngilizce iletişimini güçlendirecek program",
    ],
    "Energy": [
        "{company}'nin uluslararası enerji projelerinde mühendis ve yöneticilerin İngilizce iletişim becerilerini geliştirmek için program",
    ],
    "Tourism/Airline": [
        "{company}'deki ekiplerin uluslararası misafir deneyiminde İngilizce iletişim kalitesini artıracak konuşma programı",
    ],
}

GENERIC_OUTREACH_ANGLES = [
    "{company} çalışanlarının İngilizce konuşma becerilerini birebir native eğitmenlerle güçlendirecek kurumsal program önerisi",
    "{company}'nin eğitim ve gelişim hedeflerini destekleyecek, ölçülebilir sonuçlar sunan İngilizce konuşma pratiği programı",
    "{company} için çalışanların İngilizce iletişim özgüvenini artıracak kişiselleştirilmiş eğitim programı",
]

# Pipeline stage distribution
PIPELINE_STAGES = [
    ("new", 0.70),
    ("contacted", 0.15),
    ("replied", 0.08),
    ("meeting", 0.05),
    ("won", 0.02),
]


def get_sector_key(company_sector_raw):
    """Map raw sector string to sector key for lookup."""
    sector_lower = company_sector_raw.lower()
    if "teknoloji" in sector_lower or "telekom" in sector_lower or "yazılım" in sector_lower or "savunma" in sector_lower or "oyun" in sector_lower or "saas" in sector_lower:
        return "Tech"
    elif "finans" in sector_lower or "banka" in sector_lower:
        return "Finance"
    elif "üretim" in sector_lower or "otomotiv" in sector_lower or "beyaz" in sector_lower or "elektronik" in sector_lower or "fmcg" in sector_lower or "inşaat malzeme" in sector_lower:
        return "Manufacturing"
    elif "holding" in sector_lower or "konglomera" in sector_lower:
        return "Holding"
    elif "danışmanlık" in sector_lower:
        return "Consulting"
    elif "perakende" in sector_lower or "moda" in sector_lower or "market" in sector_lower or "yapı market" in sector_lower:
        return "Retail"
    elif "ilaç" in sector_lower or "sağlık" in sector_lower:
        return "Pharma"
    elif "lojistik" in sector_lower or "kargo" in sector_lower:
        return "Logistics"
    elif "enerji" in sector_lower:
        return "Energy"
    elif "havacılık" in sector_lower or "turizm" in sector_lower or "otelcilik" in sector_lower:
        return "Tourism/Airline"
    return None


def get_pain_points(sector_key, has_international, num=3):
    """Get relevant pain points for a lead."""
    pool = PAIN_POINTS.get(sector_key, []) + GENERIC_PAIN_POINTS
    if has_international:
        # Prioritize international-related pain points
        intl_points = [p for p in pool if any(w in p.lower() for w in ["uluslararası", "global", "yabancı", "cross-border", "international"])]
        other_points = [p for p in pool if p not in intl_points]
        selected = []
        if intl_points:
            selected.append(random.choice(intl_points))
        remaining = [p for p in (intl_points + other_points) if p not in selected]
        selected.extend(random.sample(remaining, min(num - len(selected), len(remaining))))
        return selected[:num]
    return random.sample(pool, min(num, len(pool)))


def calculate_english_need_score(lead, sector_key):
    """Calculate English need score (1-10)."""
    score = 3  # Base
    if lead.get("has_international_ops"):
        score += 3
    if sector_key in ("Tech", "Consulting", "Finance"):
        score += 2
    elif sector_key in ("Manufacturing", "Pharma", "Tourism/Airline"):
        score += 1
    if lead.get("company_size") == "enterprise":
        score += 2
    elif lead.get("company_size") == "mid-market":
        score += 1
    return min(score, 10)


def get_english_need_reason(lead, sector_key, score):
    """Generate a reason for the English need score."""
    reasons = []
    if lead.get("has_international_ops"):
        reasons.append("uluslararası operasyonlara sahip")
    if sector_key in ("Tech", "Consulting"):
        reasons.append(f"{sector_key.lower()} sektörü İngilizce yoğun")
    elif sector_key == "Finance":
        reasons.append("finans sektörü uluslararası standartlar gerektiriyor")
    if lead.get("company_size") == "enterprise":
        reasons.append("büyük ölçekli kurumsal yapı")
    elif lead.get("company_size") == "mid-market":
        reasons.append("büyüme aşamasındaki şirket")

    company = lead.get("company", "")
    if reasons:
        return f"{company}: {', '.join(reasons)} → İngilizce ihtiyaç skoru {score}/10"
    return f"{company} için İngilizce iletişim kapasitesi geliştirme potansiyeli mevcut"


def calculate_lead_score(lead, sector_key, english_need_score):
    """Calculate composite lead score (1-100)."""
    score = 0
    score += SENIORITY_SCORE.get(lead.get("seniority", ""), 10)
    score += SIZE_SCORE.get(lead.get("company_size", ""), 5)
    score += english_need_score * 3
    score += SECTOR_BONUS.get(sector_key, 5)
    score += random.randint(-5, 5)  # Jitter
    return max(1, min(100, score))


def get_outreach_angle(lead, sector_key):
    """Get a personalized outreach angle."""
    company = lead.get("company", "")
    pool = OUTREACH_ANGLES.get(sector_key, GENERIC_OUTREACH_ANGLES)
    if not pool:
        pool = GENERIC_OUTREACH_ANGLES
    template = random.choice(pool)
    return template.format(company=company)


def get_tags(lead, sector_key, lead_score, english_need_score):
    """Generate tags for the lead."""
    tags = []
    if lead.get("company_size") == "enterprise":
        tags.append("enterprise")
    elif lead.get("company_size") == "mid-market":
        tags.append("mid-market")
    if lead_score >= 70:
        tags.append("high-priority")
    elif lead_score >= 50:
        tags.append("medium-priority")
    else:
        tags.append("low-priority")
    if lead.get("has_international_ops"):
        tags.append("international")
    sector_tag = sector_key.lower().replace("/", "-")
    tags.append(f"{sector_tag}-sector")
    if lead.get("seniority") == "director":
        tags.append("c-level")
    if english_need_score >= 8:
        tags.append("high-english-need")
    return tags


def assign_pipeline_stage():
    """Randomly assign a pipeline stage based on distribution."""
    stages = [s[0] for s in PIPELINE_STAGES]
    weights = [s[1] for s in PIPELINE_STAGES]
    return random.choices(stages, weights=weights, k=1)[0]


def enrich_lead(lead):
    """Enrich a single lead with all additional data."""
    sector_key = get_sector_key(lead.get("company_sector", ""))
    if not sector_key:
        sector_key = "Tech"  # fallback

    # Pain points
    pain_points = get_pain_points(sector_key, lead.get("has_international_ops", False))

    # English need score
    english_need_score = calculate_english_need_score(lead, sector_key)
    english_need_reason = get_english_need_reason(lead, sector_key, english_need_score)

    # Lead score
    lead_score = calculate_lead_score(lead, sector_key, english_need_score)

    # Outreach angle
    outreach_angle = get_outreach_angle(lead, sector_key)

    # Tags
    tags = get_tags(lead, sector_key, lead_score, english_need_score)

    # Pipeline stage
    pipeline_stage = assign_pipeline_stage()

    # Merge enrichment data
    enriched = {**lead}
    enriched["pain_points"] = pain_points
    enriched["english_need_score"] = english_need_score
    enriched["english_need_reason"] = english_need_reason
    enriched["lead_score"] = lead_score
    enriched["outreach_angle"] = outreach_angle
    enriched["tags"] = tags
    enriched["pipeline_stage"] = pipeline_stage
    enriched["sector_key"] = sector_key

    return enriched


def main():
    """Main entry point."""
    random.seed(42)

    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    data_dir = os.path.join(project_root, "data")

    input_path = os.path.join(data_dir, "leads_raw.json")
    output_path = os.path.join(data_dir, "leads_enriched.json")

    print(f"📖 Reading raw leads from {input_path}...")
    with open(input_path, "r", encoding="utf-8") as f:
        leads = json.load(f)

    print(f"🔬 Enriching {len(leads)} leads...")
    enriched_leads = []
    for lead in leads:
        enriched = enrich_lead(lead)
        enriched_leads.append(enriched)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(enriched_leads, f, ensure_ascii=False, indent=2)

    print(f"✅ Enriched {len(enriched_leads)} leads → {output_path}")

    # Stats
    scores = [l["lead_score"] for l in enriched_leads]
    english_scores = [l["english_need_score"] for l in enriched_leads]
    stages = {}
    for l in enriched_leads:
        s = l["pipeline_stage"]
        stages[s] = stages.get(s, 0) + 1

    print(f"\n📊 Lead Score: avg={sum(scores)/len(scores):.1f}, min={min(scores)}, max={max(scores)}")
    print(f"📊 English Need Score: avg={sum(english_scores)/len(english_scores):.1f}")
    print("\n📊 Pipeline Stage Distribution:")
    for stage, count in sorted(stages.items(), key=lambda x: -x[1]):
        print(f"   {stage}: {count} ({count/len(enriched_leads)*100:.0f}%)")

    high_priority = sum(1 for l in enriched_leads if l["lead_score"] >= 70)
    print(f"\n🎯 High-priority leads (score ≥ 70): {high_priority}")

    return enriched_leads


if __name__ == "__main__":
    main()
