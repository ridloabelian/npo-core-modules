==================================================================
Universal Aid & Benefit Disbursement Engine (npo_disbursement_base)
==================================================================

.. 
   Copyright 2026 Inisiatif Mandiri Filantropi Indonesia
   License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).

Modul ini adalah mesin penyaluran manfaat dan bantuan sosial universal yang mengelola
alur permohonan, verifikasi lapangan, persetujuan komite, hingga pencetakan dokumen legal serah terima.

Fitur Utama
===========
* **Manajemen Program Penyaluran**:
  - Penataan program berdasarkan kategori (Sosial, Kesehatan, Pendidikan, Ekonomi, Sarana Hunian, Kebencanaan).
  - Monitoring pagu anggaran dan realisasi penyerapan otomatis.
* **Alur Verifikasi Multi-Stage Berjenjang**:
  - Draft Pengajuan -> Verifikasi Lapangan -> Approval Komite/Pimpinan -> Siap Salur (Ready to Pay) -> Tersalurkan (Done).
  - Integrasi langsung dengan Dokumen Asesmen Kemiskinan Terverifikasi (otomatis menarik Skor, Desil, dan Plafon Rekomendasi).
* **Multi-Skema Bantuan**:
  - Uang Tunai (Cash).
  - Transfer Bank (dilengkapi pencatatan rekening dan validasi perbankan).
  - Barang / Sembako Natura (dilengkapi tabel rincian komoditas, kuantitas, satuan, dan kalkulasi subtotal otomatis).
  - Jasa / Layanan Medis / Pendidikan.
* **Otomasi Dokumen Legal Standar Audit**:
  - **Berita Acara Serah Terima (BAST)** dalam format QWeb PDF resmi lengkap dengan identitas Pihak Pertama (Penyalur), Pihak Kedua (Penerima dengan NIK/KK), dan Saksi (Ketua RT/Tokoh Lingkungan).
  - **Kuitansi Tanda Terima Resmi** dengan konversi nominal angka numerik ke huruf **Terbilang Bahasa Indonesia** (Rupiah) otomatis tanpa dependensi eksternal.

Instalasi & Dependensi
======================
* Dependensi: ``base``, ``mail``, ``npo_partner_id``, ``npo_assessment``
* Odoo Versi: 18.0 LTS & 19.0 Community Edition
