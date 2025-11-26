import streamlit as st

# Judul aplikasi
st.title("Kalkulator Sederhana 🧮")

st.write("Masukkan dua angka, pilih operasi, lalu lihat hasilnya.")

# Input angka
angka1 = st.number_input("Angka pertama", value=0.0, format="%.4f")
angka2 = st.number_input("Angka kedua", value=0.0, format="%.4f")

# Pilih operasi
operasi = st.selectbox(
    "Pilih operasi",
    ("Penjumlahan (+)", "Pengurangan (-)", "Perkalian (×)", "Pembagian (÷)")
)

# Tombol hitung
if st.button("Hitung"):
    if operasi == "Penjumlahan (+)":
        hasil = angka1 + angka2
        simbol = "+"
    elif operasi == "Pengurangan (-)":
        hasil = angka1 - angka2
        simbol = "-"
    elif operasi == "Perkalian (×)":
        hasil = angka1 * angka2
        simbol = "×"
    else:  # Pembagian
        simbol = "÷"
        if angka2 == 0:
            hasil = "Tidak terdefinisi (pembagian dengan 0)"
        else:
            hasil = angka1 / angka2

    st.markdown("### Hasil:")
    if isinstance(hasil, str):
        st.error(hasil)
    else:
        st.success(f"{angka1} {simbol} {angka2} = {hasil}")
