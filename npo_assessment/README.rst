=============================================================
Universal Poverty & Eligibility Assessment Engine (npo_assessment)
=============================================================

.. 
   Copyright 2026 Inisiatif Mandiri Filantropi Indonesia
   License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).

Modul ini menyediakan mesin penilaian kemiskinan dan kelayakan universal multi-kriteria 
berstandar Desil DTKS (Data Terpadu Kesejahteraan Sosial) Kemensos dan P3KE Kemenko PMK.

Fitur Utama
===========
* **Header & Alur Asesmen Terstruktur**:
  - Pendaftaran target calon penerima manfaat (link otomatis ke data kependudukan NIK & KK).
  - Alur status berjenjang: Draft -> Sedang Disurvei -> Menunggu Review -> Terverifikasi -> Disetujui Komite.
  - Pencatatan surveyor lapangan, tanggal survei, dan geolokasi GPS (Google Maps).
* **Multi-Kriteria Penilaian & Bobot**:
  - Kondisi Fisik Rumah (Lantai, Dinding, Atap, Kepemilikan).
  - Energi, Sanitasi & Air Bersih (Daya Listrik PLN, Sumber Air Minum, Jamban).
  - Beban Ekonomi (Pendapatan Per Kapita, Jumlah Tanggungan).
  - Kepemilikan Aset (Kendaraan, Barang Elektronik).
  - Status Kesehatan & Kerentanan (Penyakit Kronis, Disabilitas, Lansia Terlantar).
* **Perhitungan Skor & Desil Otomatis**:
  - Menghasilkan Skor Kerentanan 0 - 100 dengan bobot terstandarisasi.
  - Klasifikasi Desil 1 (Ekstrem), Desil 2 (Miskin), Desil 3 (Rentan), dan Desil > 4 (Mampu).
  - Rekomendasi sistem otomatis: Prioritas Utama, Reguler, Bersyarat, atau Tidak Layak.
* **Dokumentasi & Laporan PDF**:
  - Lampiran foto kondisi rumah (Depan, Ruang Tamu, Sanitasi, dll.) serta berkas SKTM.
  - Cetak Formulir & Hasil Asesmen Kemiskinan QWeb PDF resmi lengkap dengan kolom tanda tangan komite.

Instalasi & Dependensi
======================
* Dependensi: ``base``, ``mail``, ``npo_partner_id``
* Odoo Versi: 18.0 LTS & 19.0 Community Edition
