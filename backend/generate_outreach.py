# -*- coding: utf-8 -*-
"""
Konuşarak Öğren - Outreach Generation Script
Generates personalized LinkedIn DMs, cold emails, and follow-up sequences for HR leads.
"""

import json
import os
import random

# ──────────────────────────────────────────────
# TEMPLATE VARIANTS (10+ variants per message type)
# ──────────────────────────────────────────────

# 1. LinkedIn DM Templates (Conversational, under 300 chars, no generic greetings)
LINKEDIN_DM_TEMPLATES = [
    "Merhaba {first_name} {honorific}, {company}'deki ekiplerin global pazarda daha rahat konuşabilmesi için Native eğitmenlerle konuşma odaklı İngilizce programımızı paylaşmak isterim. Kısa bir bilgi geçebilir miyim?",
    "Merhaba {first_name} {honorific}, {company} çalışanlarının İngilizce konuşma özgüvenini artırmak üzere geliştirdiğimiz, n8n/yapay zeka entegrasyonlu ölçülebilir dil eğitimimiz hakkında 5 dk konuşabilir miyiz?",
    "{first_name} {honorific} merhaba, {company}'nin uluslararası ekiplerindeki dil bariyerlerini aşmak ve çalışanların akıcı İngilizce konuşmasını sağlamak için kurumsal programımız ilginizi çeker mi?",
    "Merhaba {first_name} {honorific}, {company} bünyesindeki L&D süreçlerinize değer katacak, çalışanların İngilizceyi 'anlama' bariyerini aşıp 'konuşmaya' odaklandığı modelimizi duymuş muydunuz?",
    "Merhaba {first_name} {honorific}, {company}'nin {sector} sektöründeki başarısını destekleyecek, ekiplere özel 1-on-1 konuşma pratiği programımızın kurumsal detaylarını paylaşabilir miyim?",
    "Merhaba {first_name} {honorific}, globalleşen dünyada {company} çalışanlarının İngilizce sunum ve toplantı becerilerini native eğitmenlerle geliştirmesi üzerine kısa bir PDF paylaşmak isterim.",
    "{first_name} {honorific} merhaba, {company}'deki teknik ve operasyonel ekiplerin İngilizce konuşma özgüvenini artırarak ROI'yi nasıl ölçebileceğinizi 3 dakikalık bir demo ile anlatabilir miyim?",
    "Merhaba {first_name} {honorific}, {company} için hazırladığımız ve çalışanların İngilizce konuşma akıcılığını 2 katına çıkaran kurumsal paketimizin detaylarını paylaşmak isterim. Zamanınız var mı?",
    "Merhaba {first_name} {honorific}, {company} İK ekibinin eğitim planlamalarını kolaylaştıracak, canlı yönetim panelli ve CEFR uyumlu konuşma odaklı kurumsal İngilizce programımız hakkında ne düşünürsünüz?",
    "{first_name} {honorific} merhaba, {company}'de dil eğitimine katılım oranlarını %80'in üzerine çıkaran esnek randevu sistemli kurumsal speaking çözümümüzü incelemek ister misiniz?",
    "Merhaba {first_name} {honorific}, {company}'nin global operasyonlarındaki iletişimi hızlandırmak adına native eğitmenlerle birebir konuşma seanslarımızın kurumsal avantajlarını paylaşmak isterim.",
    "Merhaba {first_name} {honorific}, {company} çalışanlarının İngilizce sunumlarda ve yabancı iş ortaklarıyla görüşmelerde özgüvenle konuşmasını sağlayacak kurumsal metodolojimizi aktarabilir miyim?"
]

# 2. Cold Email Templates (Subject + Body)
COLD_EMAIL_TEMPLATES = [
    {
        "subject": "{company} Çalışanları için Konuşma Odaklı İngilizce Eğitimi",
        "body": "Sayın {full_name},\n\n{company} bünyesinde çalışanlarınızın İngilizceyi anladığı halde akıcı konuşma konusunda çekinceler yaşadığını gözlemliyor musunuz? Geleneksel dil eğitimleri ne yazık ki pratik odaklı olmadığı için çalışanların bu bariyeri aşması zaman alıyor.\n\nKonuşarak Öğren olarak, Türkiye'nin önde gelen markalarından EY ve LC Waikiki gibi 1000'den fazla şirkete, native eğitmenlerle birebir konuşma odaklı esnek programlar sunuyoruz. Ekiplerinizin özellikle '{pain_point}' gibi kritik ihtiyaçlarında konuşma özgüvenini artırıyoruz.\n\n{company} için hazırladığımız özel kurumsal yönetim paneli sayesinde çalışanlarınızın gelişimlerini, katılım durumlarını ve CEFR uyumlu raporlarını anlık olarak takip edebiliyorsunuz. \n\nYakın zamanda gerçekleştirmeyi planladığınız dil eğitimi bütçelendirmeleri için bu modeli değerlendirmek adına önümüzdeki hafta 10 dakikalık bir online toplantı organize edebilir miyiz?\n\nSaygılarımla,\nKonuşarak Öğren Kurumsal Ekibi"
    },
    {
        "subject": "{company} İK Departmanına Özel: Ölçülebilir İngilizce Konuşma Programı",
        "body": "Sayın {full_name},\n\nŞirket içi dil eğitimlerinde en büyük İK sorunlarından biri katılım oranının düşmesi ve eğitim yatırımının (ROI) net olarak ölçülememesidir. {company} gibi vizyoner kurumlarda bu sürecin ne kadar değerli olduğunu biliyoruz.\n\nKonuşarak Öğren olarak geliştirdiğimiz kurumsal panel ve birebir native eğitmen modelimizle bu problemi çözüyoruz. Ekipleriniz, '{pain_point}' doğrultusunda tamamen kendi takvimlerine göre seans oluşturup konuşma pratikleri yapabiliyor.\n\nHali hazırda Türkiye'nin dev şirketleriyle çalışıyor ve çalışanların İngilizce konuşma akıcılığını artırıyoruz. Bu süreçte İK departmanına her ay düzenli gelişim ve performans raporu sunarak sürecin verimliliğini kanıtlıyoruz.\n\nSüreçlerimizi ve kurumsal yönetim panelimizi size canlı bir demo ile 5 dakikada göstermek isteriz. Salı veya Perşembe günü uygun bir saatiniz var mıdır?\n\nSaygılarımla,\nKonuşarak Öğren Kurumsal Gelişim Ekibi"
    },
    {
        "subject": "{company} Ekiplerinin İngilizce İletişimini Güçlendirmek Üzere",
        "body": "Sayın {full_name},\n\n{company}'nin {sector} alanındaki operasyonlarında, çalışanların global ortaklar veya yabancı müşterilerle yürüttüğü süreçler giderek önem kazanıyor. Ancak ekiplerin dil seviyesi yeterli olsa bile akıcı konuşma pratiği eksikliği iş süreçlerini yavaşlatabiliyor.\n\nKonuşarak Öğren olarak sunduğumuz 1-on-1 konuşma seansları, çalışanların '{pain_point}' durumunda yaşadığı özgüven eksikliğini ortadan kaldırıyor. Tamamen kişiye özel hazırlanan müfredat ile genel İngilizce yerine doğrudan iş odaklı (toplantı yönetimi, e-posta yazışması, sunum yapma) pratikler yaptırıyoruz.\n\nKurumsal yönetim panelimiz, İK ekiplerimize çalışanların katılım oranlarını ve gelişim seyrini saniyeler içinde raporlama kolaylığı sunuyor. EY ve LC Waikiki gibi şirketlerin İK ekipleriyle yürüttüğümüz bu başarı modelini size de sunmak isteriz.\n\nKonuyu kısaca detaylandırmak ve örnek bir çalışan deneyimi hesabı tanımlamak için müsait olduğunuz bir zaman dilimi var mıdır?\n\nSaygılarımla,\nKonuşarak Öğren Kurumsal Çözümler Direktörlüğü"
    },
    {
        "subject": "{company} için Yeni Nesil Speaking Çözümü (Konuşarak Öğren)",
        "body": "Sayın {full_name},\n\n{company} gibi hızla büyüyen şirketlerde insan kaynakları ekiplerinin en çok zorlandığı konulardan biri, her seviyedeki çalışana uygun dil eğitimini adil ve verimli bir şekilde ulaştırmaktır. Klasik sınıflarda zaman ve seviye uyumsuzluğu katılımı düşürür.\n\nBiz bu sorunu birebir online derslerle çözüyoruz. Çalışanlarınız haftalık programlarını kendileri belirler, ABD/İngiltere lokasyonlu native eğitmenlerimizle konuşarak pratik yaparlar. Özellikle '{pain_point}' gibi zorlukları aşmaları için işlerine entegre içerikler sunarız.\n\nKurumsal İK panelimiz sayesinde hiçbir dersin takibini manuel yapmak zorunda kalmazsınız. Katılım, harcanan kredi ve gelişim raporları tek bir tuşla önünüze gelir.\n\nBu modeli {company} L&D ajandanıza eklemek için kısa bir tanışma görüşmesi gerçekleştirebilir miyiz?\n\nSaygılarımla,\nKonuşarak Öğren Kurumsal İş Birlikleri Departmanı"
    },
    {
        "subject": "{company} & Konuşarak Öğren: Kurumsal Dil Eğitimi İş Birliği Teklifi",
        "body": "Sayın {full_name},\n\n{company} İK ekibi olarak çalışan memnuniyetini ve yetenek gelişimini ön planda tuttuğunuzu biliyoruz. Küreselleşen iş dünyasında çalışanların İngilizce konuşabilme yetkinliği, operasyon kalitesini doğrudan etkilemektedir.\n\nKonuşarak Öğren olarak, ekiplerinizin '{pain_point}' konusundaki zorluklarını biliyor ve buna odaklanıyoruz. Birebir native eğitmenlerimizle gerçekleştirdiğimiz canlı konuşma pratikleri ile ezberden uzak, tamamen iş hayatına yönelik akıcılık sağlıyoruz.\n\nEğitime katılan çalışanların performanslarını anlık olarak ölçen ve size raporlayan gelişmiş bir panele sahibiz. Bu sayede eğitim bütçenizin nereye harcandığını ve ne kadar gelişim sağlandığını şeffaf bir şekilde görebiliyorsunuz.\n\nDetayları aktarmak ve şirketiniz için ücretsiz bir pilot uygulama başlatmak adına uygun bir gününüzü paylaşabilir misiniz?\n\nSaygılarımla,\nKonuşarak Öğren Kurumsal Ortaklıklar Ekibi"
    },
    {
        "subject": "{company} Çalışanlarına Özel Birebir İngilizce Pratik Programı",
        "body": "Sayın {full_name},\n\nŞirketiniz {company}'nin uluslararası iş yapış süreçlerini incelediğimizde, ekiplerinizin İngilizce konuşma ve ikna becerilerinin iş sonuçlarına yansımasını önemsediğinizi tahmin ediyoruz. Ancak genel sınıf eğitimleri bu pratik ihtiyacını karşılamakta yetersiz kalıyor.\n\nKonuşarak Öğren, çalışanlarınıza tamamen kendi müsaitliklerine göre ayarlanabilen, 10, 20 veya 30 dakikalık esnek speaking seansları sunar. Ekipleriniz gün ortasında veya mesai sonrasında native eğitmenlerimizle '{pain_point}' üzerine birebir konuşma pratiği yapar.\n\nBütçe ve katılım yönetimini tamamen İK'ya devreden kurumsal panelimiz, eğitim operasyonunuzu sıfıra indirir.\n\nÖnümüzdeki hafta içinde kurumsal referanslarımızı ve modelimizin detaylarını konuşabileceğimiz kısa bir görüşme rica edebilir miyiz?\n\nSaygılarımla,\nKonuşarak Öğren Müşteri Başarısı Ekibi"
    },
    {
        "subject": "{company} L&D Gündemi: İngilizceyi Konuşarak Öğrenme Çözümü",
        "body": "Sayın {full_name},\n\n{company} bünyesindeki Eğitim ve Gelişim (L&D) süreçlerinizde İngilizce gelişimini nasıl takip ediyorsunuz? Birçok İK yöneticisi, dil eğitimine bütçe ayırmasına rağmen çalışanların konuşma aşamasında yeterli gelişimi gösterememesinden şikayetçi.\n\nBiz bu döngüyü kırmak için yola çıktık. Konuşarak Öğren, ezbere dayalı gramer eğitimleri yerine doğrudan konuşma odaklıdır. Çalışanlarınızın '{pain_point}' konularındaki özgüvenini artırırken, gelişim süreçlerini CEFR standartlarında düzenli olarak ölçüyoruz.\n\nİK ekibiniz için hazırladığımız özel yönetim paneliyle tüm operasyonu otomatize ediyoruz.\n\nBu yenilikçi eğitim modelini ve kurumsal referanslarımızı paylaşabileceğimiz 10 dakikalık bir toplantı planlayabilir miyiz?\n\nSaygılarımla,\nKonuşarak Öğren İş Geliştirme Yöneticisi"
    },
    {
        "subject": "{company} Çalışanlarının İngilizce Konuşma Özgüveni İçin Yeni Yaklaşım",
        "body": "Sayın {full_name},\n\nDil eğitimlerinde en büyük engellerden biri çalışanların dersleri aksatmasıdır. {company} gibi dinamik kurumlarda yoğun iş temposu sebebiyle sabit saatli dersler sürdürülebilir olmuyor.\n\nKonuşarak Öğren olarak sunduğumuz 1-on-1 mobil uyumlu platform sayesinde çalışanlarınız derslerini diledikleri yerde ve saatte gerçekleştirebiliyorlar. Eğitmenlerimizle '{pain_point}' konularında yapacakları konuşma pratikleri, onların günlük iş hayatındaki iletişim kalitesini artırıyor.\n\nÜstelik İK ekibiniz için tasarladığımız kurumsal kontrol paneli ile katılım ve bütçe yönetimini tek ekrandan takip edebilirsiniz.\n\nİK hedeflerinize nasıl katkı sağlayabileceğimizi konuşmak için kısa bir online randevu oluşturabilir miyiz?\n\nSaygılarımla,\nKonuşarak Öğren Kurumsal Satış Ekibi"
    },
    {
        "subject": "{company} için Ölçülebilir ve Esnek Speaking Platformu",
        "body": "Sayın {full_name},\n\nİK ekipleri için eğitim bütçelerinin etkinliğini kanıtlamak her zaman bir challenge'dır. Özellikle dil eğitimlerinde harcanan bütçenin karşılığını görmek oldukça zordur.\n\nKonuşarak Öğren'in kurumsal çözümüyle tanışın. Biz, çalışanlarınıza ana dili İngilizce olan eğitmenlerle birebir canlı dersler sunarken, size de her çalışanın anlık gelişimini, katıldığı ders sayısını ve CEFR seviye değişimini gösteren detaylı bir İK paneli sağlıyoruz. Bu sistem sayesinde '{pain_point}' konusunu ekipleriniz için bir sorun olmaktan çıkarıyoruz.\n\nDetayları konuşmak ve {company} çalışanlarına özel tanımlayacağımız demo hesaplarını görüşmek üzere Salı günü kısa bir arama organize edebilir miyiz?\n\nSaygılarımla,\nKonuşarak Öğren Kurumsal Müşteri İlişkileri"
    },
    {
        "subject": "{company} Ekiplerine Özel Native İngilizce Konuşma Programı",
        "body": "Sayın {full_name},\n\nİngilizce artık bir lüks değil, {company} gibi vizyoner kurumlar için temel bir operasyonel gereksinim. Ancak çalışanların dili aktif kullanabilmesi için sürekli pratik yapması gerekiyor.\n\nKonuşarak Öğren kurumsal speaking platformu, çalışanlarınızı dünyanın dört bir yanından native eğitmenlerle buluşturur. '{pain_point}' gibi kritik ihtiyaçlarınızı analiz edip, doğrudan bu alanlara yönelik pratik seansları tasarlıyoruz.\n\nİK departmanınızın iş yükünü azaltan akıllı panelimiz ve kurumsal yönetim modüllerimiz hakkında bilgi vermek isteriz.\n\nBu hafta için 5 dakikalık kısa bir telefon görüşmesi gerçekleştirebilir miyiz?\n\nSaygılarımla,\nKonuşarak Öğren Kurumsal Büyüme Ekibi"
    }
]

# 3. Follow-up Sequence Templates
# Day 3: LinkedIn Follow-up (Conversational, value-add)
FOLLOWUP_3_TEMPLATES = [
    "Tekrar merhaba {first_name} {honorific}, yoğunluğunuz arasında gözden kaçmış olabilir diye düşündüm. {company} çalışanlarının İngilizce konuşma pratiklerini 1-on-1 modelimizle nasıl çözdüğümüzü gösteren 2 sayfalık kurumsal sunumumuzu iletmemi ister misiniz?",
    "{first_name} {honorific} merhaba, {company} ekiplerinin İngilizce akıcılığını artırırken İK ekibinin raporlama yükünü sıfırlayan kurumsal yönetim panelimizin ekran görüntülerini paylaşmak isterim. İlginizi çeker mi?",
    "Selamlar {first_name} {honorific}, {company}'deki ekiplerin İngilizce konuşma özgüvenini artırmak için native eğitmenlerle sunduğumuz modelin kurumsal fiyat listesini iletmemi ister misiniz? İyi çalışmalar dilerim.",
    "Merhaba {first_name} {honorific}, {company} için hazırladığımız konuşma odaklı dil programı referanslarımızı (EY, LC Waikiki vb.) içeren kısa başarı hikayemizi paylaşmak isterim. İncelemek ister misiniz?",
    "Tekrar selamlar {first_name} {honorific}, {company} L&D ajandanızda bu dönem İngilizce konuşma pratikleri gündemdeyse, çalışanlarınız için tanımlayabileceğimiz 3 adet ücretsiz deneme kodunu iletebilirim.",
    "Merhaba {first_name} {honorific}, {company} çalışanlarının özellikle '{pain_point}' gibi durumları aşabilmesi adına native eğitmenlerle hazırladığımız konuşma müfredatı taslağını paylaşmak isterim.",
    "Merhaba {first_name} {honorific}, {company} kurumsal İngilizce bütçenizi %40 daha verimli kullanmanızı sağlayacak esnek paket yapımız hakkında kısa bir bilgi geçebilir miyim?",
    "{first_name} {honorific} merhaba, İK departmanınızın üzerindeki eğitim takip yükünü tamamen alan kurumsal İK yönetim ekranımızı canlı olarak göstermek isterim. 5 dakikanız olur mu?",
    "Tekrar merhaba {first_name} {honorific}, {company}'nin {sector} sektöründeki global hedefleri doğrultusunda hazırladığımız kurumsal konuşma paketlerinin detayları için kısa bir görüşme yapabilir miyiz?",
    "Selamlar {first_name} {honorific}, {company} ekiplerine özel speaking eğitim modeli ve ücretsiz pilot çalışma detaylarımızı içeren dokümanı iletmemi ister misiniz?"
]

# Day 7: Email Follow-up (Share a resource/insight)
FOLLOWUP_7_TEMPLATES = [
    {
        "subject": "{company} için İngilizce Eğitiminde Katılımı Artırma Yöntemleri",
        "body": "Sayın {full_name},\n\nBirkaç gün önce {company} çalışanlarının İngilizce konuşma pratiklerini native eğitmenlerle çözmeye yönelik kurumsal modelimizi paylaşmıştım.\n\nİK ekipleriyle yaptığımız görüşmelerde en çok duyduğumuz konu: 'Eğitim satın alıyoruz ama çalışanlar katılım göstermiyor.' Bu soruna yönelik hazırladığımız 'Kurumsal Dil Eğitimlerinde Katılımı %80'in Üzerine Çıkarma Yolları' başlıklı mini rehberimizi sizinle paylaşmak istedim. \n\nRehberde özetle esnek randevu sisteminin ve 10-20 dakikalık mikro öğrenme seanslarının öneminden bahsediyoruz. Konuşarak Öğren platformumuzda bu modeli uygulayarak katılım oranlarını sektör ortalamasının çok üzerine çıkardık.\n\nModelimizi {company} bünyesinde test etmek isterseniz, İK ekibinize özel 3 adet ücretsiz deneme hesabı tanımlayabiliriz. Ne dersiniz?\n\nSaygılarımla,\nKonuşarak Öğren Kurumsal Ekibi"
    },
    {
        "subject": "{company} İK: İngilizce Eğitim Bütçesini Verimli Yönetmek",
        "body": "Sayın {full_name},\n\nŞirketlerde dil eğitimi bütçelerinin verimli kullanılması ve bu yatırımın karşılığının (ROI) İK tarafından üst yönetime raporlanması her zaman zorlu bir süreçtir. \n\nKonuşarak Öğren olarak, İK ekiplerinin bu yükünü tamamen ortadan kaldıran yönetim panelimizi geliştirdik. Panelimiz üzerinden:\n- Hangi çalışanınızın kaç dakika pratik yaptığını,\n- Seviye gelişim grafiklerini (CEFR standartlarında),\n- Devamsızlık ve katılım durumlarını anlık olarak izleyebiliyorsunuz.\n\nReferanslarımız olan EY ve LC Waikiki gibi şirketlerin bu süreci nasıl otomatize ettiğini gösteren 2 dakikalık video tanıtımımızı sizinle paylaşmak isteriz.\n\nÖnümüzdeki hafta içi kısa bir telefon görüşmesinde bu modeli size aktarabilir miyiz?\n\nSaygılarımla,\nKonuşarak Öğren Kurumsal Gelişim Ekibi"
    },
    {
        "subject": "{company} Çalışanları için Ücretsiz Speaking Deneme Hesabı",
        "body": "Sayın {full_name},\n\n{company} bünyesinde dil eğitimi arayışınız veya mevcut programları iyileştirme planınız varsa, Konuşarak Öğren'in birebir canlı speaking deneyimini bizzat test etmeniz için size özel ücretsiz deneme hesapları hazırladık.\n\nBu hesaplar sayesinde native eğitmenlerimizle yapılacak seansı ve İK kontrol panelimizi uçtan uca deneyimleyebilirsiniz. Ekiplerinizin özellikle '{pain_point}' gibi pratik gerektiren alanlarda nasıl hızlı ilerleme kaydettiğini kendiniz görebilirsiniz.\n\nDeneme hesaplarını aktif hale getirmemiz için şirketinizden kimlerin katılım sağlayacağını bize iletmeniz yeterlidir.\n\nİyi haftalar dilerim,\nKonuşarak Öğren Müşteri Başarısı Ekibi"
    },
    {
        "subject": "{company} L&D: Geleneksel Dil Eğitimleri Neden Başarısız Oluyor?",
        "body": "Sayın {full_name},\n\nKurumsal dil eğitimlerinde sınıf ortamları genellikle çalışanların pratik yapmasına fırsat tanımıyor. 15 kişilik bir sınıfta 1 saatlik derste her çalışana ortalama sadece 4 dakika konuşma süresi düşüyor. \n\nKonuşarak Öğren olarak biz bu yapıyı tamamen değiştiriyoruz. Çalışanlarınız 1-on-1 olarak native eğitmenle baş başa kalıyor ve ders süresinin %100'ünde aktif konuşuyor. Ekiplerinizin '{pain_point}' gibi operasyonel ihtiyaçlarına doğrudan bu pratik seanslarıyla çözüm üretiyoruz.\n\nBu süreçte İK'nın takip yükünü de sıfırlıyoruz.\n\nKonuyu detaylandırmak adına Perşembe günü 10:00 veya 14:00 saatlerinde kısa bir online görüşme yapabilir miyiz?\n\nSaygılarımla,\nKonuşarak Öğren Kurumsal Ortaklıklar Ekibi"
    },
    {
        "subject": "{company} İK: Çalışanların Dil Seviyelerini Nasıl Ölçüyorsunuz?",
        "body": "Sayın {full_name},\n\n{company} bünyesinde çalışanların İngilizce seviyelerini işe alım süreçlerinde veya terfilerde nasıl ölçümlüyorsunuz? Yazılı sınavlar genellikle konuşma becerisini yansıtmaz.\n\nKonuşarak Öğren kurumsal panelimizde yer alan CEFR uyumlu konuşma analiz modülü sayesinde, çalışanlarınızın speaking seviyelerini native eğitmenlerimizin canlı değerlendirmeleri ile anlık olarak görebilirsiniz. \n\nÖzellikle '{pain_point}' alanındaki gelişimlerini sayısal verilerle takip etmek İK kararlarınızı oldukça kolaylaştıracaktır.\n\nBu analiz modülümüzün detaylarını içeren sunumumuzu sizinle paylaşmak ve kısa bir görüşme planlamak isteriz. Uygun zamanınızı iletebilir misiniz?\n\nSaygılarımla,\nKonuşarak Öğren Kurumsal Çözümler Ekibi"
    }
]

# Day 14: Final Touch (Soft close, reference industry trend / competitors)
FOLLOWUP_14_TEMPLATES = [
    {
        "subject": "{company} L&D Süreçleri / Son Bir Dokunuş",
        "body": "Sayın {full_name},\n\n{company} çalışanları için kurumsal speaking programımızla ilgili size daha önce ulaşmıştım. İK ajandanızın oldukça yoğun olduğunu tahmin ediyorum.\n\nSon dönemde {sector} sektöründe EY ve benzeri birçok öncü firma, klasik dil kursları yerine ölçülebilir, esnek ve konuşma odaklı online modelleri tercih etmeye başladı. Ekiplerin İngilizce konuşma konusundaki çekincelerini aşmaları, global iş ortaklarıyla yürütülen '{pain_point}' süreçlerinde doğrudan olumlu sonuçlar veriyor.\n\nBu konuda şu an için bir arayışınız yoksa, sürecinizi daha fazla bölmemek adına bu konuşmayı sonlandırıyorum. İlerleyen dönemlerde L&D planlamalarınızda İngilizce speaking pratiği yer alırsa bize her zaman ulaşabilirsiniz.\n\nSize ve {company} ekibine başarılı bir yıl dilerim.\n\nSaygılarımla,\nKonuşarak Öğren Kurumsal Satış Ekibi"
    },
    {
        "subject": "{company} Kurumsal İngilizce Gündemi (Kapanış)",
        "body": "Sayın {full_name},\n\n{company} için native eğitmenlerle esnek ve ölçülebilir İngilizce speaking çözümlerimizi aktarmak adına birkaç kez iletişime geçmeye çalışmıştım. Dönüş alamadığım için şu aşamada dil eğitimi konusunun ajandanızda öncelikli olmadığını varsayıyorum.\n\nİleride çalışanlarınızın İngilizce konuşma akıcılığını ve özgüvenini artırmak, özellikle '{pain_point}' konusunu çözmek istediğinizde Konuşarak Öğren kurumsal panelimizle hizmetinizde olacağız.\n\nİrtibatta kalmak dileğiyle, çalışmalarınızda kolaylıklar dilerim.\n\nSaygılarımla,\nKonuşarak Öğren Kurumsal Ekip"
    },
    {
        "subject": "{company} L&D Planlamaları & İngilizce Speaking Programı",
        "body": "Sayın {full_name},\n\nBiliyorum İK ve Eğitim Gelişim ekipleri olarak çok yoğunsunuz. {company} çalışanlarının dil gelişimi için sunduğumuz birebir native konuşma pratikleri ile ilgili size son kez yazmak istedim.\n\nSektör genelinde çalışanların İngilizce konuşma özgüvenini artırmak, iş performansını ve çalışan memnuniyetini doğrudan yükseltiyor. Biz de bu doğrultuda İK'ya sıfır operasyonel yük getiren bir sistem kurduk.\n\nŞu an kurumsal dil eğitimi gündeminizde değilse bu iletişimi burada sonlandırıyorum. İleride ihtiyaç duymanız halinde web sitemiz üzerinden veya doğrudan bu e-postaya yanıt vererek bize ulaşabilirsiniz.\n\nHarika bir çalışma dönemi dilerim.\n\nSaygılarımla,\nKonuşarak Öğren Kurumsal İş Birlikleri Ekibi"
    }
]


def select_template(template_list, lead_id):
    """Select a template deterministically based on lead ID."""
    idx = (lead_id - 1) % len(template_list)
    return template_list[idx]


def main():
    """Main entry point to read enriched leads and generate final outreach."""
    print("🚀 Running Outreach Message Generation...")

    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    data_dir = os.path.join(project_root, "data")

    input_path = os.path.join(data_dir, "leads_enriched.json")
    output_path = os.path.join(data_dir, "leads_final.json")
    data_js_path = os.path.join(project_root, "data.js")

    if not os.path.exists(input_path):
        print(f"❌ Enriched leads file not found at {input_path}! Please run enrich_leads.py first.")
        return

    with open(input_path, "r", encoding="utf-8") as f:
        leads = json.load(f)

    final_leads = []

    for lead in leads:
        lead_id = lead["id"]
        first_name = lead["first_name"]
        full_name = lead["full_name"]
        company = lead["company"]
        sector = lead["company_sector"]
        gender = lead["gender"]
        pain_point = lead["pain_points"][0] if lead["pain_points"] else "dil bariyeri"

        # Honorific
        honorific = "Bey" if gender == "male" else "Hanım"

        # 1. LinkedIn DM
        linkedin_template = select_template(LINKEDIN_DM_TEMPLATES, lead_id)
        linkedin_dm = linkedin_template.format(
            first_name=first_name,
            honorific=honorific,
            company=company,
            sector=sector
        )

        # 2. Cold Email
        email_template = select_template(COLD_EMAIL_TEMPLATES, lead_id)
        email_subject = email_template["subject"].format(company=company)
        email_body = email_template["body"].format(
            full_name=full_name,
            company=company,
            sector=sector,
            pain_point=pain_point
        )

        # 3. Follow-up Sequence
        # Day 3 LinkedIn Follow-up
        f3_template = select_template(FOLLOWUP_3_TEMPLATES, lead_id)
        f3_message = f3_template.format(
            first_name=first_name,
            honorific=honorific,
            company=company,
            sector=sector,
            pain_point=pain_point
        )

        # Day 7 Email Follow-up
        f7_template = select_template(FOLLOWUP_7_TEMPLATES, lead_id)
        f7_subject = f7_template["subject"].format(company=company)
        f7_body = f7_template["body"].format(
            full_name=full_name,
            company=company,
            pain_point=pain_point
        )
        f7_message = f"Konu: {f7_subject}\n\n{f7_body}"

        # Day 14 Email Follow-up (Final Close)
        f14_template = select_template(FOLLOWUP_14_TEMPLATES, lead_id)
        f14_subject = f14_template["subject"].format(company=company)
        f14_body = f14_template["body"].format(
            full_name=full_name,
            company=company,
            sector=sector,
            pain_point=pain_point
        )
        f14_message = f"Konu: {f14_subject}\n\n{f14_body}"

        # Combine outreach
        outreach = {
            "linkedin_dm": linkedin_dm,
            "cold_email": {
                "subject": email_subject,
                "body": email_body
            },
            "followup_sequence": [
                {
                    "day": 3,
                    "channel": "linkedin",
                    "message": f3_message
                },
                {
                    "day": 7,
                    "channel": "email",
                    "message": f7_message
                },
                {
                    "day": 14,
                    "channel": "email",
                    "message": f14_message
                }
            ]
        }

        # Build final lead object
        final_lead = {**lead}
        final_lead["outreach"] = outreach
        final_leads.append(final_lead)

    # Save final JSON data
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(final_leads, f, ensure_ascii=False, indent=2)

    # Save data.js
    with open(data_js_path, "w", encoding="utf-8") as f:
        f.write("/* ============================================\n")
        f.write("   KONUŞARAK ÖĞREN — LEADS DATA STORE\n")
        f.write("   Generated automatically by generate_outreach.py\n")
        f.write("   ============================================ */\n\n")
        f.write("const LEADS_DATA = ")
        json.dump(final_leads, f, ensure_ascii=False, indent=2)
        f.write(";\n")

    print(f"✅ Generated final outreach for {len(final_leads)} leads.")
    print(f"✅ Final Leads JSON → {output_path}")
    print(f"✅ data.js written to root → {data_js_path}")


if __name__ == "__main__":
    main()
