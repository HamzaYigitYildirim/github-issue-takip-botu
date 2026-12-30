# GitHub Issue Takip & Analiz Botu

Bu proje, Python ve Yapay Zeka dersi final ödevi kapsamında geliştirilmiş uçtan uca bir veri boru hattı (pipeline) uygulamasıdır.

## Projenin İşleyişi
1. **Canlı Veri Çekme:** GitHub REST API ile `facebook/react` deposundan son açılan 30 issue dinamik olarak çekilir.
2. **Veri İşleme ve Görselleştirme:** Pandas ile işlenip Matplotlib ile filigranlı çubuk grafik oluşturulur.
3. **Yapay Zeka Analizi:** Google Gemini (`gemini-3.5-flash-lite`) ile sorunlar özetlenerek "Günlük Geliştirici Raporu" hazırlanır.
4. **Otomatik Bildirim:** Rapor ve grafik Telegram Bot API ile gönderilir.

## Kurulum ve Çalıştırma
1. `pip install -r requirements.txt`
2. `main.py` içindeki `TELEGRAM_TOKEN`, `CHAT_ID` ve `GEMINI_API_KEY` alanlarını doldurun.
3. `python main.py`
