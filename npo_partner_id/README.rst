=============================================================
Identitas Kependudukan & Wilayah Indonesia (npo_partner_id)
=============================================================

.. 
   Copyright 2026 Inisiatif Mandiri Filantropi Indonesia
   License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).

Modul ini adalah modul fondasi universal untuk mengelola identitas kependudukan Indonesia
dan master wilayah administrasi sesuai standar resmi Kemendagri Republik Indonesia.

Fitur Utama
===========
* **Identitas Kependudukan Indonesia**:
  - Validasi ketat NIK 16 digit (Regex, integritas tanggal lahir pria/wanita, bulan lahir, dan konsistensi demografi).
  - Validasi Nomor Kartu Keluarga (KK 16 digit) dengan proteksi duplikasi Kepala Keluarga.
  - Dukungan NPWP 15 digit dan 16 digit (PMK 112/2022) serta NIB 13 digit OSS.
  - Profil demografi: Jenis Kelamin, Tempat/Tanggal Lahir, Usia Otomatis, Agama, Golongan Darah, Pendidikan Terakhir.
  - Status Sosial Ekonomi: Penghasilan Bulanan, Pengeluaran Bulanan, Master Profesi & Pekerjaan (BPS).
  - Hubungan Keluarga: Kepala Keluarga, Suami/Istri, Anak, Orang Tua, dan hitung otomatis tanggungan.
* **Master Wilayah Kemendagri**:
  - 38 Provinsi resmi Indonesia lengkap dengan kodifikasi Kemendagri.
  - Kabupaten / Kota, Kecamatan, Kelurahan / Desa, dan Kode Pos.
  - Auto-fill cascading onchange dari Desa ke Kecamatan, Kab/Kota, dan Provinsi.
* **Pencegahan Duplikasi**:
  - Constraint SQL dan Python level mencegah pendaftaran NIK ganda dalam entitas/perusahaan.

Instalasi & Dependensi
======================
* Dependensi: ``base``, ``mail``
* Odoo Versi: 18.0 LTS & 19.0 Community Edition

Konfigurasi & Penggunaan
========================
1. Masuk ke menu **Manajemen NPO > Data Penerima & Mitra > Penerima Manfaat**.
2. Daftarkan kontak baru, lengkapi NIK dan Nomor KK. Sistem akan memvalidasi format dan keunikan data.
3. Pilih Kelurahan/Desa pada bagian alamat untuk pengisian otomatis Kecamatan, Kab/Kota, dan Provinsi.
