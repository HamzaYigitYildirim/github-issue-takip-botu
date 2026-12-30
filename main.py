import os
import requests
import pandas as pd
import matplotlib.pyplot as plt
from google import genai
from datetime import datetime

# ==========================================
# AYARLAR (Kendi bilgilerini tırnak içine yaz)
# ==========================================
TELEGRAM_TOKEN = "BURAYA_TELEGRAM_TOKEN_YAZIN"
CHAT_ID = "BURAYA_CHAT_ID_YAZIN"
GEMINI_API_KEY = "BURAYA_GEMINI_API_KEY_YAZIN"

# Takip edilecek GitHub deposu (Örnek: facebook/react veya python/cpython)
REPO_SAHIBI = "facebook"
REPO_ADI = "react"

# ==========================================
# ADIM 1: CANLI VERİ ÇEKME (GitHub REST API)
# ==========================================
def veri_cek():
    print(f"[1/4] {REPO_SAHIBI}/{REPO_ADI} deposundan son 30 issue çekiliyor...")
    url = f"https://api.github.com/repos/{REPO_SAHIBI}/{REPO_ADI}/issues"
    params = {"state": "open", "per_page": 30}
    headers = {"Accept": "application/vnd.github.v3+json"}
    
    try:
        response = requests.get(url, params=params, headers=headers, timeout=15)
        response.raise_for_status()
        veriler = response.json()
        print(f"Başarılı! {len(veriler)} adet kayıt çekildi.")
        return veriler
    except requests.exceptions.RequestException as e:
        print(f"Hata oluştu: {e}")
        return []

# ==========================================
# ADIM 2: PANDAS İLE İŞLEME VE GRAFİK ÇİZME
# ==========================================
def veri_isle_ve_grafik_ciz(veriler):
    print("[2/4] Veriler Pandas ile işleniyor ve grafik çiziliyor...")
    kayitlar = []
    
    for issue in veriler:
        # Pull request'leri hariç tut, sadece gerçek issue'ları al
        if "pull_request" in issue:
            continue
        etiketler = [label["name"] for label in issue.get("labels", [])]
        if not etiketler:
            etiketler = ["Etiketsiz"]
        
        kayitlar.append({
            "Numara": issue["number"],
            "Baslik": issue["title"],
            "Etiketler": etiketler,
            "Tarih": issue["created_at"][:10]
        })
    
    df = pd.DataFrame(kayitlar)
    
    # Etiketleri tek tek ayırıp say (groupby benzeri analiz)
    tum_etiketler = df.explode("Etiketler")
    etiket_sayilari = tum_etiketler["Etiketler"].value_counts().head(8)
    
    # Grafik oluşturma
    plt.figure(figsize=(10, 6))
    renkler = ["#2b5c8f", "#3a7ca5", "#6baed6", "#9ecae1", "#c6dbef", "#5a9bd5", "#4472c4", "#2f5597"]
    etiket_sayilari.plot(kind="bar", color=renkler[:len(etiket_sayilari)], edgecolor="black")
    
    plt.title(f"{REPO_SAHIBI}/{REPO_ADI} - En Çok Açılan Issue Etiketleri (Son Kayıtlar)", fontsize=13, fontweight="bold")
    plt.xlabel("Issue Etiketleri (Labels)", fontsize=11)
    plt.ylabel("Issue Sayısı", fontsize=11)
    plt.xticks(rotation=35, ha="right")
    plt.grid(axis="y", linestyle="--", alpha=0.6)
    
    # Hocanın istediği FİLİGRAN (Watermark)
    plt.text(
        0.5, 0.5, "Hamza Yiğit Yıldırım - GitHub Analiz",
        fontsize=18, color="gray", alpha=0.25,
        ha="center", va="center", rotation=25,
        transform=plt.gca().transAxes
    )
    
    plt.tight_layout()
    grafik_adi = "github_issue_grafigi.png"
    plt.savefig(grafik_adi, dpi=150)
    plt.close()
    
    print(f"Grafik kaydedildi: {grafik_adi}")
    return df, etiket_sayilari, grafik_adi

# ==========================================
# ADIM 3: LLM İLE ANALİZ (Gemini API)
# ==========================================
def yapay_zeka_analizi(df, etiket_sayilari):
    print("[3/4] Gemini AI ile analiz yapılıyor...")
    client = genai.Client(api_key=GEMINI_API_KEY)
    
    baslik_listesi = "\n".join([f"- {b}" for b in df["Baslik"].head(15)])
    etiket_ozeti = etiket_sayilari.to_string()
    
    prompt = f"""
    Sen kıdemli bir yazılım proje yöneticisisin.
    Aşağıda {REPO_SAHIBI}/{REPO_ADI} GitHub deposunda son açılan sorun (issue) başlıkları ve etiket dağılımı yer alıyor:

    ETİKET DAĞILIMI:
    {etiket_ozeti}

    SON ISSUE BAŞLIKLARI:
    {baslik_listesi}

    Lütfen yazılımcı ekibi için Türkçe, kısa ve net bir "Günlük Geliştirici Raporu" hazırla:
    1. Yazılımcıların şu an en çok hangi modülde veya konuda zorlandığını 3 maddede özetle.
    2. Ekip için kısa bir öncelik tavsiyesi ver.
    """
    
    try:
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )
        return response.text
    except Exception as e:
        return f"Yapay zeka analizi sırasında hata oluştu: {e}"

# ==========================================
# ADIM 4: TELEGRAM BOT İLE BİLDİRİM GÖNDERME
# ==========================================
def telegram_gonder(rapor, grafik_adi):
    print("[4/4] Rapor ve grafik Telegram'a gönderiliyor...")
    bugun = datetime.now().strftime("%d.%m.%Y %H:%M")
    mesaj = f"📊 *GÜNLÜK GELİŞTİRİCİ RAPORU*\n📦 Depo: `{REPO_SAHIBI}/{REPO_ADI}`\n🕒 Tarih: {bugun}\n\n{rapor}"
    
    # 1. Önce metin raporunu gönder
    msg_url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    requests.post(msg_url, data={
        "chat_id": CHAT_ID,
        "text": mesaj
    })
    
    # 2. Sonra filigranlı grafiği gönder
    photo_url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendPhoto"
    with open(grafik_adi, "rb") as foto:
        requests.post(photo_url, data={
            "chat_id": CHAT_ID,
            "caption": f"{REPO_SAHIBI}/{REPO_ADI} - Issue Etiket Dağılım Grafiği"
        }, files={"photo": foto})
    
    print("✅ İşlem tamamlandı! Telegram'ı kontrol et.")

# ==========================================
# ANA ÇALIŞTIRMA AKIŞI (PIPELINE)
# ==========================================
if __name__ == "__main__":
    ham_veriler = veri_cek()
    if ham_veriler:
        df, etiket_sayilari, grafik_yolu = veri_isle_ve_grafik_ciz(ham_veriler)
        ai_raporu = yapay_zeka_analizi(df, etiket_sayilari)
        print("\n--- YAPAY ZEKA ÖZETİ ---\n", ai_raporu, "\n------------------------\n")
        telegram_gonder(ai_raporu, grafik_yolu)
