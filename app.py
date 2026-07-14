import streamlit as st
import pandas as pd
import uuid
import os
from datetime import datetime

# Sayfa Yapılandırması
st.set_page_config(page_title="İnciroğlu Otomotiv | Müşteri Takip", layout="wide")

# Veri Kalıcılığı: CSV dosyasına kaydetme fonksiyonu
def verileri_kaydet():
    st.session_state.musteriler.to_csv("musteriler.csv", index=False)

# Verileri CSV'den yükleme veya oluşturma
if os.path.exists("musteriler.csv"):
    st.session_state.musteriler = pd.read_csv("musteriler.csv")
else:
    st.session_state.musteriler = pd.DataFrame(columns=[
        "ID", "Tarih", "İsim", "Telefon", "Model", "Danışman", "Durum", "Test Sürüşü", "Özet"
    ])

# Başlık
st.markdown("""
    <div style='background-color: #333333; padding: 20px; border-radius: 10px; margin-bottom: 20px;'>
        <h1 style='text-align: center; color: #FFFFFF; font-family: Arial, sans-serif;'>
        İnciroğlu Otomotiv Müşteri Takip Sistemi
        </h1>
    </div>
    """, unsafe_allow_html=True)

# 1. Kayıt Formu
with st.form("yeni_kayit", clear_on_submit=True):
    col1, col2, col3 = st.columns(3)
    isim = col1.text_input("Müşteri Adı Soyadı")
    telefon = col2.text_input("Telefon Numarası")
    
    tum_modeller = [
        "BMW 1 Serisi", "BMW 2 Serisi", "BMW 3 Serisi", "BMW 4 Serisi", "BMW 5 Serisi", 
        "BMW 7 Serisi", "BMW i4", "BMW i5", "BMW iX3 50 xDrive", "BMW iX", "BMW i7",
        "BMW X1", "BMW X2", "BMW X3", "BMW X5", "BMW X7",
        "MINI COUNTRYMAN E", "MINI 3 KAPI", "MINI COUNTRYMAN C", 
        "MINI COUNTRYMAN JCW ALL4", "MINI JCW", "MINI CABRIO"
    ]
    model = col3.selectbox("Model", tum_modeller)
    
    col4, col5, col6 = st.columns(3)
    danismanlar = ["Çavuş Karakaya", "Furkan Benli", "Raife Karakız", "M.Tugay Karsantı", "Arif Yüksel", "Osman Sami Özkes"]
    danisman = col4.selectbox("Danışman", danismanlar)
    durum = col5.selectbox("Durum", ["Beklemede", "Satış Gerçekleşti", "Kaybedildi"])
    test_surusu = col6.radio("Test Sürüşü", ["Yapıldı", "Yapılmadı"], horizontal=True)
    ozet = st.text_input("Görüşme Özeti")
    
    if st.form_submit_button("➕ Müşteriyi Kaydet"):
        yeni_id = str(uuid.uuid4())[:8].upper()
        tarih = datetime.now().strftime("%Y-%m-%d")
        yeni_kayit = pd.DataFrame([[yeni_id, tarih, isim, telefon, model, danisman, durum, test_surusu, ozet]], 
                                   columns=st.session_state.musteriler.columns)
        st.session_state.musteriler = pd.concat([st.session_state.musteriler, yeni_kayit], ignore_index=True)
        verileri_kaydet()
        st.success(f"Kayıt başarılı! ID: {yeni_id}")

# 2. Arama ve Düzenlenebilir Liste (Durum, Telefon vb. buradan çift tıklanarak değiştirilir)
st.markdown("---")
arama = st.text_input("🔍 Müşteri Adı, Telefon veya Model ile Ara:")
df = st.session_state.musteriler

if arama:
    df = df[df.apply(lambda row: arama.lower() in str(row['İsim']).lower() or 
                                 arama.lower() in str(row['Telefon']).lower() or 
                                 arama.lower() in str(row['Model']).lower(), axis=1)]

st.subheader("📋 Müşteri Listesi (Durum değiştirmek için hücreye tıklayın)")
edited_df = st.data_editor(
    df, 
    use_container_width=True, 
    hide_index=True, 
    num_rows="dynamic",
    column_config={
        "Durum": st.column_config.SelectboxColumn("Durum", options=["Beklemede", "Satış Gerçekleşti", "Kaybedildi"]),
        "Test Sürüşü": st.column_config.SelectboxColumn("Test Sürüşü", options=["Yapıldı", "Yapılmadı"])
    }
)

if st.button("💾 Değişiklikleri Güncelle"):
    st.session_state.musteriler = edited_df
    verileri_kaydet()
    st.success("Tüm değişiklikler başarıyla kaydedildi!")
    st.rerun()

# 3. Spesifik Kayıt Silme Algoritması
st.markdown("---")
with st.expander("🗑️ Belirli Bir Müşteriyi Sistemden Sil"):
    if not st.session_state.musteriler.empty:
        # ID ve İsimleri birleştirerek daha kolay bir seçim sunalım
        secenekler = ["Seçiniz..."] + st.session_state.musteriler['ID'].tolist()
        
        def format_isim(id_val):
            if id_val == "Seçiniz...":
                return id_val
            isim = st.session_state.musteriler[st.session_state.musteriler['ID'] == id_val]['İsim'].values[0]
            return f"{id_val} - {isim}"
            
        silinecek_id = st.selectbox("Silmek istediğiniz müşteriyi seçin:", secenekler, format_func=format_isim)
        
        if st.button("❌ Müşteriyi Kalıcı Olarak Sil"):
            if silinecek_id != "Seçiniz...":
                # Seçilen ID'yi DataFrame'den çıkar
                st.session_state.musteriler = st.session_state.musteriler[st.session_state.musteriler['ID'] != silinecek_id]
                verileri_kaydet()
                st.success("Müşteri başarıyla silindi!")
                st.rerun()
            else:
                st.error("Lütfen silmek için bir müşteri seçin.")
    else:
        st.info("Şu anda sistemde kayıtlı müşteri bulunmuyor.")

# 4. Hatırlatma Algoritması
st.markdown("---")
st.subheader("⏰ Takip Hatırlatıcısı (3+ Gün)")
bugun = datetime.now()
hatirlatma_listesi = []

for idx, row in st.session_state.musteriler.iterrows():
    try:
        kayit_tarihi = datetime.strptime(str(row['Tarih']), "%Y-%m-%d")
        if row['Durum'] == "Beklemede" and (bugun - kayit_tarihi).days >= 3:
            hatirlatma_listesi.append(row)
    except:
        continue

if hatirlatma_listesi:
    st.warning("⚠️ Takip süresi dolan müşterileriniz var!")
    st.dataframe(pd.DataFrame(hatirlatma_listesi)[['İsim', 'Telefon', 'Model', 'Danışman', 'Özet']])
else:
    st.info("Takip süresi dolan bekleyen müşteriniz bulunmuyor.")