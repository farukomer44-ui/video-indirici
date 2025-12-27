# VIDEO INDIRICI - NORMAL INDIRME PROGRAMI GIBI
# Faruk için hazırlandı - DÜZELTİLMİŞ

import streamlit as st
import yt_dlp
import os
import time
from pathlib import Path
import threading

st.set_page_config(
    page_title="Video İndirici",
    page_icon="📥",
    layout="centered"
)

# Global değişkenler
indirme_devam_ediyor = False
indirilen_dosya = ""
toplam_boyut = 0
indirilen_miktar = 0
indirme_hizi = 0
kalan_sure = 0

def video_indir(url, format_secim, kalite, kayit_dizini):
    """Video indirme fonksiyonu"""
    global indirme_devam_ediyor, indirilen_dosya, toplam_boyut
    global indirilen_miktar, indirme_hizi, kalan_sure
    
    try:
        indirme_devam_ediyor = True
        
        # Yapılandırma
        ydl_opts = {
            'outtmpl': f'{kayit_dizini}/%(title)s.%(ext)s',
            'quiet': False,
            'no_warnings': False,
        }
        
        # Format ayarı
        if format_secim == "MP3":
            ydl_opts.update({
                'format': 'bestaudio/best',
                'postprocessors': [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '192',
                }],
            })
        else:
            # Video kalitesi
            kalite_map = {
                '360p': 'best[height<=360]',
                '480p': 'best[height<=480]',
                '720p': 'best[height<=720]',
                '1080p': 'best[height<=1080]',
                'En Yüksek': 'best',
            }
            ydl_opts['format'] = kalite_map.get(kalite, 'best')
        
        # İlerleme takibi
        class IndirmeDurumu:
            def __init__(self):
                pass
            
            def hook(self, d):
                global indirilen_miktar, indirme_hizi, kalan_sure, toplam_boyut
                
                if d['status'] == 'downloading':
                    # Yüzdeyi al
                    if '_percent_str' in d:
                        try:
                            yuzde_str = d['_percent_str'].replace('%', '').strip()
                            if yuzde_str:
                                yuzde = float(yuzde_str)
                                indirilen_miktar = yuzde
                        except:
                            pass
                    
                    # Hız
                    if '_speed_str' in d:
                        hiz_str = d['_speed_str']
                        indirme_hizi = hiz_str
                    
                    # Kalan süre
                    if '_eta_str' in d:
                        eta_str = d['_eta_str']
                        kalan_sure = eta_str
                
                elif d['status'] == 'finished':
                    indirme_devam_ediyor = False
        
        durum = IndirmeDurumu()
        ydl_opts['progress_hooks'] = [durum.hook]
        
        # İndirmeyi başlat
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            # Video bilgilerini al
            info = ydl.extract_info(url, download=False)
            indirilen_dosya = info.get('title', 'video')
            
            # İndirmeyi başlat
            ydl.download([url])
        
        indirme_devam_ediyor = False
        return True, indirilen_dosya
        
    except Exception as e:
        indirme_devam_ediyor = False
        return False, str(e)

# Arayüz
st.title("📥 Video İndirici")
st.markdown("**Normal indirme programı gibi çalışır**")

# Test linki butonu
if st.button("🎬 Test İçin Örnek Link Kullan", type="secondary"):
    st.session_state.test_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    st.rerun()

# Form
with st.form("indirme_formu"):
    # URL
    url = st.text_input(
        "📋 YouTube Video Linki:",
        placeholder="https://www.youtube.com/watch?v=...",
        help="YouTube'dan video linkini kopyalayıp buraya yapıştırın"
    )
    
    if 'test_url' in st.session_state:
        url = st.session_state.test_url
        st.info(f"Test linki yüklendi: {st.session_state.test_url}")
    
    # Format ve kalite
    col1, col2 = st.columns(2)
    with col1:
        format_secim = st.selectbox(
            "📁 İndirme Formatı:",
            ["MP4 Video", "MP3 Ses"]
        )
    
    with col2:
        if format_secim == "MP4 Video":
            kalite = st.selectbox(
                "🎯 Video Kalitesi:",
                ["360p", "480p", "720p", "1080p", "En Yüksek"]
            )
        else:
            kalite = "MP3"
    
    # Kayıt dizini
    kayit_dizini = st.text_input(
        "📂 Kaydedilecek Klasör:",
        value=str(Path.home() / "Downloads")
    )
    
    # FORM SUBMIT BUTONU - BU ÇOK ÖNEMLİ!
    gonder = st.form_submit_button(
        "🚀 İNDİRMEYİ BAŞLAT",
        type="primary",
        use_container_width=True
    )

# İndirme başlatıldıysa
if gonder and url:
    st.session_state.indirme_basladi = True
    st.session_state.url = url
    st.session_state.format = format_secim
    st.session_state.kalite = kalite
    st.session_state.dizin = kayit_dizini

# İndirme ekranı
if 'indirme_basladi' in st.session_state and st.session_state.indirme_basladi:
    st.markdown("---")
    st.subheader("📊 İndirme Durumu")
    
    # Durum konteynerleri
    durum_placeholder = st.empty()
    ilerleme_placeholder = st.empty()
    detay_placeholder = st.empty()
    mesaj_placeholder = st.empty()
    
    # Başlangıç mesajı
    mesaj_placeholder.info("⏳ İndirme başlıyor... Lütfen bekleyin.")
    
    # İndirme thread'ini başlat
    if 'thread' not in st.session_state:
        st.session_state.thread = threading.Thread(
            target=video_indir,
            args=(
                st.session_state.url,
                "MP3" if "MP3" in st.session_state.format else "MP4",
                st.session_state.kalite,
                st.session_state.dizin
            )
        )
        st.session_state.thread.start()
        st.session_state.baslangic_zamani = time.time()
    
    # İndirme durumunu göster
    while 'thread' in st.session_state and st.session_state.thread.is_alive():
        with durum_placeholder.container():
            # İlerleme çubuğu
            if indirilen_miktar > 0:
                ilerleme_placeholder.progress(indirilen_miktar / 100)
            else:
                ilerleme_placeholder.progress(0)
            
            # Detaylı bilgiler
            with detay_placeholder.container():
                st.markdown(f"**📁 Dosya:** {indirilen_dosya if indirilen_dosya else 'İndiriliyor...'}")
                
                if indirilen_miktar > 0:
                    st.markdown(f"**📊 İlerleme:** %{indirilen_miktar:.1f}")
                
                if indirme_hizi:
                    st.markdown(f"**🚀 Hız:** {indirme_hizi}")
                
                if kalan_sure:
                    st.markdown(f"**⏱️ Tahmini Kalan Süre:** {kalan_sure}")
                
                # Geçen süre
                gecen_sure = time.time() - st.session_state.baslangic_zamani
                dakika = int(gecen_sure // 60)
                saniye = int(gecen_sure % 60)
                st.markdown(f"**🕒 Geçen Süre:** {dakika:02d}:{saniye:02d}")
        
        time.sleep(1)
    
    # İndirme bitti
    if 'indirme_basladi' in st.session_state:
        st.session_state.indirme_basladi = False
    
    # Sonuç
    mesaj_placeholder.empty()
    st.success("✅ **İndirme Tamamlandı!**")
    
    if indirilen_dosya:
        st.markdown(f"""
        **📥 İndirilen Dosya:** {indirilen_dosya}
        **📂 Kayıt Dizini:** {st.session_state.dizin}
        
        Dosya başarıyla indirildi!
        """)
    
    # Butonlar
    col1, col2 = st.columns(2)
    with col1:
        if st.button("📂 İndirilenler Klasörünü Aç", use_container_width=True):
            if os.path.exists(st.session_state.dizin):
                os.startfile(st.session_state.dizin)
            else:
                st.warning("Klasör bulunamadı!")
    
    with col2:
        if st.button("🔄 Yeni İndirme Başlat", use_container_width=True):
            # Session state'i temizle
            for key in ['indirme_basladi', 'thread', 'url', 'format', 'kalite', 'dizin']:
                if key in st.session_state:
                    del st.session_state[key]
            st.rerun()

# Yardım bölümü
with st.expander("ℹ️ Nasıl Kullanılır?", expanded=True):
    st.markdown("""
    **📋 Adımlar:**
    1. YouTube'dan video linki kopyala
    2. Linki yukarıdaki kutuya yapıştır
    3. Format seç (MP4 video veya MP3 müzik)
    4. Kalite seç (sadece video için)
    5. **"İndirmeyi Başlat"** butonuna tıkla
    
    **🎯 Ekranda Görecekleriniz:**
    - İndirme ilerleme çubuğu
    - Dosya adı
    - İndirme yüzdesi
    - İndirme hızı
    - Kalan süre
    - Geçen süre
    - İndirme tamamlandı mesajı
    
    **⚠️ Dikkat:**
    - MP3 için FFmpeg gerekli (program uyarı verirse)
    - İndirme boyunca sayfayı kapatma
    - İnternet hızınıza göre süre değişir
    """)

# FFmpeg uyarısı
if 'format' in st.session_state and "MP3" in st.session_state.format:
    st.warning("""
    **🔊 MP3 İndirme İçin FFmpeg:**
    Eğer MP3 indirme çalışmazsa:
    1. https://www.gyan.dev/ffmpeg/builds/
    2. "ffmpeg-release-essentials.zip" indir
    3. ZIP'i masaüstüne çıkar
    4. `bin` klasöründeki tüm .exe dosyalarını masaüstüne kopyala
    """)

# Alt bilgi
st.markdown("---")
st.caption("🎬 Video İndirici v2.1 | Gerçek zamanlı indirme takibi")