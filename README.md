# NPO Core Modules (Sistem Fondasi Filantropi & Kesejahteraan Sosial Indonesia)

[![Odoo Version](https://img.shields.io/badge/Odoo-18.0%20LTS%20%7C%2019.0%20CE%20%7C%2020.0-purple.svg)](https://www.odoo.com)
[![License: LGPL v3](https://img.shields.io/badge/License-LGPL%20v3-blue.svg)](https://www.gnu.org/licenses/lgpl-3.0)
[![OCA Standard](https://img.shields.io/badge/Standards-OCA%20Guidelines-green.svg)](https://odoo-community.org/)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Status](https://img.shields.io/badge/Release-v20.0.1.0.0-success.svg)]()

Repositori **`npo-core-modules`** adalah **FONDASI UNIVERSAL (Shared Core)** yang dirancang netral (tanpa bias agama, mazhab, atau sektor tertentu) untuk tata kelola organisasi nirlaba (*Non-Profit Organizations / NPO*), filantropi, dan institusi kesejahteraan sosial di Indonesia.

Modul ini dibangun agar dapat berdiri sendiri maupun menjadi dependensi dasar bagi implementasi vertikal sektor hilir, seperti:
1. **Sektor Wakaf** (Nazhir Wakaf, Mauquf 'Alaih, Tata Kelola BWI & PSAK 412/112).
2. **Sektor Zakat & Infak** (BAZNAS, LAZ, 8 Asnaf Mustahik, PSAK 409/109).
3. **Sektor Kesejahteraan Sosial** (Lembaga Kesejahteraan Sosial / LKS Kemensos, Panti Asuhan, Yayasan Kemanusiaan, Organisasi Penanggulangan Bencana).

---

## 🏛️ Arsitektur Ekosistem & Diagram Solusi

```mermaid
flowchart TD
    subgraph CoreFoundation["FONDASI UNIVERSAL (npo-core-modules)"]
        direction TB
        P1["npo_partner_id<br/><b>Identitas Kependudukan & Kemendagri</b><br/>• NIK (16-Digit Integritas)<br/>• KK & Susunan Keluarga<br/>• 38 Provinsi, Kab/Kota, Kec, Desa<br/>• Pekerjaan BPS & Sosio-Ekonomi"]
        
        A1["npo_assessment<br/><b>Mesin Asesmen Kemiskinan Universal</b><br/>• Multi-Kriteria (Rumah, Aset, Sanitasi)<br/>• Skoring 0-100 & Desil DTKS 1-10<br/>• Foto Lapangan & Bukti SKTM"]
        
        D1["npo_disbursement_base<br/><b>Mesin Penyaluran Manfaat</b><br/>• Multi-Stage Approval Workflow<br/>• BAST Legal Format Standar Audit<br/>• Kuitansi Resmi Terbilang Rupiah"]

        P1 -->|Data Mustahik & Demografi| A1
        P1 -->|Data Penerima & Rekening| D1
        A1 -->|Skor Kelayakan & Plafon Bantuan| D1
    end

    subgraph VerticalImplementations["MODUL VERTIKAL SEKTOR HILIR (Spesifik)"]
        W1["ERP WAKAF INDONESIA<br/>(waqf_core, waqf_distribution)<br/>• Tata Kelola Nazhir & Mauquf 'Alaih<br/>• Sertifikat BWI & PSAK 412"]
        Z1["ERP ZAKAT & INFAK<br/>(l10n_id_zakat_base)<br/>• 8 Asnaf Fiqih (Fakir, Miskin, Fisabilillah)<br/>• Akuntansi PSAK 409 (PSAK 109)"]
        L1["LKS KEMENSOS & SOSIAL<br/>(l10n_id_lks_base)<br/>• Klien PPKS (Pemerlu Pelayanan Kesejahteraan)<br/>• Akreditasi BSNP & Kemensos"]
    end

    CoreFoundation --> W1
    CoreFoundation --> Z1
    CoreFoundation --> L1
```

---

## 📊 Entity-Relationship Diagram (ERD)

```mermaid
erDiagram
    RES_PARTNER ||--o{ NPO_ADMINISTRATIVE_PROVINCE : "province_id"
    RES_PARTNER ||--o{ NPO_ADMINISTRATIVE_REGENCY : "regency_id"
    RES_PARTNER ||--o{ NPO_ADMINISTRATIVE_DISTRICT : "district_id"
    RES_PARTNER ||--o{ NPO_ADMINISTRATIVE_VILLAGE : "village_id"
    RES_PARTNER ||--o{ NPO_PARTNER_OCCUPATION : "occupation_id"
    RES_PARTNER ||--o{ RES_PARTNER : "head_of_family_id"

    RES_PARTNER ||--o{ NPO_ASSESSMENT : "partner_id"
    NPO_ASSESSMENT ||--|{ NPO_ASSESSMENT_LINE : "line_ids"
    NPO_ASSESSMENT ||--o{ NPO_ASSESSMENT_PHOTO : "photo_ids"
    NPO_ASSESSMENT_CATEGORY ||--|{ NPO_ASSESSMENT_CRITERION : "criterion_ids"
    NPO_ASSESSMENT_CRITERION ||--|{ NPO_ASSESSMENT_CRITERION_OPTION : "option_ids"
    NPO_ASSESSMENT_LINE }o--|| NPO_ASSESSMENT_CATEGORY : "category_id"
    NPO_ASSESSMENT_LINE }o--|| NPO_ASSESSMENT_CRITERION : "criterion_id"
    NPO_ASSESSMENT_LINE }o--|| NPO_ASSESSMENT_CRITERION_OPTION : "option_id"

    NPO_DISBURSEMENT_PROGRAM ||--o{ NPO_DISBURSEMENT_REQUEST : "program_id"
    RES_PARTNER ||--o{ NPO_DISBURSEMENT_REQUEST : "partner_id"
    NPO_ASSESSMENT ||--o{ NPO_DISBURSEMENT_REQUEST : "assessment_id"
    NPO_DISBURSEMENT_REQUEST ||--o{ NPO_DISBURSEMENT_REQUEST_LINE : "line_ids"
```

---

## 📦 Rincian Modul Fondasi

### 1. `npo_partner_id` — Identitas Kependudukan & Wilayah Indonesia
Modul perluasan `res.partner` untuk standardisasi data kependudukan perorangan dan entitas lembaga di Indonesia.
* **Validasi Ketat NIK (16-Digit)**:
  - Regex `^\d{16}$` & integritas numerik.
  - Memverifikasi kode tanggal lahir (01-31 untuk laki-laki, 41-71 untuk perempuan) dan bulan (01-12).
  - Cross-check otomatis antara NIK dengan field `gender` dan `birth_date`.
  - Deteksi dan pencegahan duplikasi NIK melalui `_sql_constraints` dan `@api.constrains`.
* **Nomor Kartu Keluarga (KK 16-Digit)**:
  - Validasi panjang digit dan integrasi susunan keluarga (Kepala Keluarga, Suami/Istri, Anak, Orang Tua).
  - Pencegahan pendaftaran lebih dari satu Kepala Keluarga pada Nomor KK yang sama.
* **Legalitas Lembaga**:
  - Dukungan NPWP 15-digit (format lama) dan 16-digit (format PMK 112/2022).
  - Validasi Nomor Induk Berusaha (NIB 13-digit OSS).
* **Master Wilayah Administrasi Kemendagri**:
  - Master data lengkap **38 Provinsi Indonesia** resmi Kemendagri.
  - Hirarki bertingkat: Provinsi -> Kabupaten/Kota -> Kecamatan -> Kelurahan/Desa + Kode Pos.
  - Onchange otomatis: Memilih Desa/Kelurahan otomatis mengisi data Kecamatan, Kab/Kota, Provinsi, dan Kode Pos.
* **Master Pekerjaan (BPS/Kemenaker)**:
  - Klasifikasi profesi formal, informal, wirausaha mikro, buruh, dan penandaan tingkat kerentanan ekonomi (*vulnerable occupation*).

---

### 2. `npo_assessment` — Mesin Asesmen Kemiskinan Universal
Mesin asesmen dan survei lapangan multi-kriteria untuk mengukur derajat kemiskinan dan kelayakan calon penerima manfaat.
* **Multi-Kriteria Penilaian**:
  1. *Kondisi Fisik Rumah* (Bobot 25%): Lantai, Dinding, Atap, Status Kepemilikan.
  2. *Energi, Sanitasi & Air Bersih* (Bobot 20%): Daya Listrik PLN, Sumber Air Minum, Fasilitas Jamban/MCK.
  3. *Ekonomi & Pendapatan* (Bobot 25%): Pendapatan Per Kapita Bulanan, Jumlah Tanggungan, Rasio Konsumsi.
  4. *Kepemilikan Aset* (Bobot 15%): Kendaraan Bermotor, Alat Elektronik.
  5. *Kesehatan & Kerentanan Khusus* (Bobot 15%): Penyakit Kronis/Menahun, Disabilitas Berat, Lansia Terlantar, Balita Gizi Buruk.
* **Otomasi Skor & Desil DTKS**:
  - Skor Kerentanan Total (0 - 100) dihitung secara tertimbang otomatis.
  - **Desil 1 (Ekstrem)**: Skor $\ge 80 \rightarrow$ Prioritas Utama Bantuan.
  - **Desil 2 (Miskin)**: Skor $60 - 79.99 \rightarrow$ Layak Bantuan Reguler.
  - **Desil 3 (Rentan)**: Skor $40 - 59.99 \rightarrow$ Layak Bantuan Bersyarat / Insidental.
  - **Desil > 4 (Mampu)**: Skor $< 40 \rightarrow$ Tidak Layak / Mandiri.
* **Dokumentasi Lapangan & Bukti Legal**:
  - Galeri foto observasi (Tampak Depan, Ruang Tamu, Dapur/Sanitasi, Foto Bersama Surveyor).
  - Geotagging lokasi survei (Latitude, Longitude, Tautan Langsung Google Maps).
  - Dokumen kelengkapan (SKTM, Surat Keterangan Dokter/Medis).
  - **Cetak Laporan Asesmen QWeb PDF Resmi** lengkap dengan lembar pengesahan komite.

---

### 3. `npo_disbursement_base` — Mesin Penyaluran Manfaat Universal
Mesin tata kelola penyaluran bantuan sosial/manfaat dari pengajuan hingga bukti serah terima sah.
* **Alur Multi-Stage Verification Workflow**:
  ```
  [ Draft ] ──> [ Verifikasi Lapangan ] ──> [ Approval Komite ] ──> [ Siap Salur ] ──> [ Selesai (Done) ]
  ```
* **Integrasi dengan Asesmen**:
  - Penyaluran dapat ditautkan ke dokumen Asesmen yang telah disetujui, otomatis mengadopsi Skor, Desil, dan rekomendasi plafon bantuan.
* **Multi-Skema Penyaluran**:
  - Tunai (Cash).
  - Transfer Bank (Bank, No. Rekening, dan Pemilik Rekening).
  - Natura / Sembako / Barang (Tabel rincian barang, satuan kuantitas, harga, dan subtotal).
* **Otomasi Dokumen Legal Standar Audit**:
  - **Berita Acara Serah Terima (BAST)**: Format hukum standar Republik Indonesia memuat identitas Pihak Pertama (Penyalur), Pihak Kedua (Penerima dengan NIK & Alamat), Rincian Manfaat, dan Tanda Tangan Saksi (Ketua RT/RW).
  - **Kuitansi Tanda Terima Resmi**: Desain bukti bayar dengan nomor kuitansi otomatis dan fungsi **Terbilang Bahasa Indonesia** (Rupiah) otomatis tanpa *library* luar.

---

## 🔒 Matriks Hak Akses & Role Pengguna

| Model / Fitur | User / Staf Operasional | Surveyor Lapangan | Manajer / Komite Approval |
| :--- | :---: | :---: | :---: |
| **Identitas Kependudukan (`res.partner`)** | Read / Create / Edit | Read / Edit Alamat | Full CRUD + Konfigurasi |
| **Master Wilayah Kemendagri** | Read | Read | Full CRUD |
| **Formulir Asesmen Lapangan** | Read | Create / Edit / Submit / Foto | Full Approval / Reject / Reset |
| **Parameter & Bobot Asesmen** | Read | Read | Full Konfigurasi |
| **Pengajuan Penyaluran** | Create / Edit Draft | Read | Full Approval Pleno |
| **Eksekusi Salur & BAST** | Process Ready to Pay | Read / Saksi | Final Authorize / Disburse |

---

## 🚀 Panduan Instalasi & Penggunaan

### 1. Letakkan Modul di Direktori Addons Odoo
Pastikan folder `npo_partner_id`, `npo_assessment`, dan `npo_disbursement_base` berada di dalam path `addons_path` Odoo Anda:

```bash
# Contoh struktur di docker extra-addons:
/mnt/extra-addons/
  ├── npo_partner_id/
  ├── npo_assessment/
  └── npo_disbursement_base/
```

### 2. Update Apps List & Install
1. Masuk ke mode Pengembang (*Developer Mode*) di Odoo (`/web?debug=1`).
2. Masuk ke menu **Apps** $\rightarrow$ klik **Update Apps List**.
3. Cari modul berikut dan lakukan instalasi:
   - `npo_partner_id` (*Identitas Kependudukan & Wilayah Indonesia*)
   - `npo_assessment` (*Universal Poverty & Eligibility Assessment Engine*)
   - `npo_disbursement_base` (*Universal Aid & Benefit Disbursement Engine*)

---

## 📜 Lisensi & Kontributor

- **Lisensi**: LGPL-3.0 (GNU Lesser General Public License v3.0).
- **Pengembang**: Inisiatif Mandiri Filantropi Indonesia bekerjasama dengan komunitas *open-source* Odoo Indonesia.
- **Kompatibilitas**: Teruji berjalan mulus di **Odoo 18.0 LTS**, **Odoo 19.0 Community Edition**, dan **Odoo 20.0**.
