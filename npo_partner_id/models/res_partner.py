# Copyright 2026 Inisiatif Mandiri Filantropi Indonesia
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).

import re
from datetime import date
from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class ResPartner(models.Model):
    _inherit = "res.partner"

    # -------------------------------------------------------------------------
    # IDENTITAS KEPENDUDUKAN & ENTITAS INDONESIA
    # -------------------------------------------------------------------------
    is_npo_beneficiary = fields.Boolean(
        string="Penerima Manfaat / Klien NPO",
        default=False,
        index=True,
        tracking=True,
        help="Centang jika kontak ini merupakan mustahik, penerima manfaat sosial, atau klien layanan.",
    )
    id_type = fields.Selection(
        selection=[
            ("nik", "NIK (KTP Perorangan)"),
            ("npwp", "NPWP (Badan / Lembaga / Perorangan)"),
            ("nib", "NIB (Nomor Induk Berusaha)"),
            ("other", "Lainnya / Belum Ada"),
        ],
        string="Tipe Identitas Utama",
        default="nik",
        tracking=True,
    )
    nik = fields.Char(
        string="Nomor Induk Kependudukan (NIK)",
        size=16,
        index=True,
        tracking=True,
        help="16 digit NIK resmi sesuai KTP / Kartu Keluarga Dukcapil Kemendagri.",
    )
    kk_number = fields.Char(
        string="Nomor Kartu Keluarga (No. KK)",
        size=16,
        index=True,
        tracking=True,
        help="16 digit nomor Kartu Keluarga resmi dari Dukcapil.",
    )
    npwp = fields.Char(
        string="Nomor Pokok Wajib Pajak (NPWP)",
        size=20,
        index=True,
        tracking=True,
        help="NPWP 15 digit format lama atau 16 digit format baru sesuai PMK 112/2022.",
    )
    nib = fields.Char(
        string="NIB (Nomor Induk Berusaha)",
        size=13,
        index=True,
        tracking=True,
        help="13 digit Nomor Induk Berusaha dari sistem OSS Kementerian Investasi/BKPM.",
    )

    # -------------------------------------------------------------------------
    # PROFIL DEMOGRAFI & SOSIAL INDIVIDU
    # -------------------------------------------------------------------------
    gender = fields.Selection(
        selection=[
            ("male", "Laki-laki"),
            ("female", "Perempuan"),
        ],
        string="Jenis Kelamin",
        tracking=True,
    )
    birth_place = fields.Char(
        string="Tempat Lahir",
    )
    birth_date = fields.Date(
        string="Tanggal Lahir",
        tracking=True,
    )
    age = fields.Integer(
        string="Usia (Tahun)",
        compute="_compute_age",
        store=True,
    )
    marital_status = fields.Selection(
        selection=[
            ("single", "Belum Kawin"),
            ("married", "Kawin"),
            ("divorced", "Cerai Hidup"),
            ("widowed", "Cerai Mati"),
        ],
        string="Status Perkawinan",
        tracking=True,
    )
    religion = fields.Selection(
        selection=[
            ("islam", "Islam"),
            ("kristen", "Kristen Protestan"),
            ("katolik", "Katolik"),
            ("hindu", "Hindu"),
            ("buddha", "Buddha"),
            ("konghucu", "Khonghucu"),
            ("other", "Penghayat Kepercayaan / Lainnya"),
        ],
        string="Agama",
    )
    blood_type = fields.Selection(
        selection=[
            ("A", "A"),
            ("B", "B"),
            ("AB", "AB"),
            ("O", "O"),
        ],
        string="Golongan Darah",
    )
    last_education = fields.Selection(
        selection=[
            ("none", "Tidak / Belum Sekolah"),
            ("sd", "SD / MI / Sederajat"),
            ("smp", "SMP / MTs / Sederajat"),
            ("sma", "SMA / SMK / MA / Sederajat"),
            ("diploma", "Diploma (D1 - D3)"),
            ("s1", "Sarjana (S1 / D4)"),
            ("s2", "Magister (S2)"),
            ("s3", "Doktor (S3)"),
        ],
        string="Pendidikan Terakhir",
    )

    # -------------------------------------------------------------------------
    # PEKERJAAN & EKONOMI
    # -------------------------------------------------------------------------
    occupation_id = fields.Many2one(
        comodel_name="npo.partner.occupation",
        string="Pekerjaan / Mata Pencaharian",
        tracking=True,
    )
    occupation_description = fields.Char(
        string="Rincian Usaha / Pekerjaan",
        help="Deskripsi spesifik jenis pekerjaan (contoh: Penjual cilok keliling, Petani padi penggarap)",
    )
    currency_id = fields.Many2one(
        comodel_name="res.currency",
        string="Mata Uang",
        default=lambda self: self.env.company.currency_id,
    )
    monthly_income = fields.Monetary(
        string="Penghasilan Rata-rata / Bulan",
        currency_field="currency_id",
        tracking=True,
    )
    monthly_expense = fields.Monetary(
        string="Pengeluaran Pokok / Bulan",
        currency_field="currency_id",
        tracking=True,
    )

    # -------------------------------------------------------------------------
    # STRUKTUR KELUARGA & TANGGUNGAN
    # -------------------------------------------------------------------------
    family_role = fields.Selection(
        selection=[
            ("head", "Kepala Keluarga"),
            ("spouse", "Suami / Istri"),
            ("child", "Anak"),
            ("parent", "Orang Tua / Mertua"),
            ("relative", "Famili Lain"),
        ],
        string="Kedudukan dalam Keluarga",
        default="head",
        tracking=True,
    )
    head_of_family_id = fields.Many2one(
        comodel_name="res.partner",
        string="Kepala Keluarga",
        domain="[('family_role', '=', 'head')]",
        help="Pilih Kepala Keluarga jika kontak ini merupakan anggota keluarga.",
    )
    family_member_ids = fields.One2many(
        comodel_name="res.partner",
        inverse_name="head_of_family_id",
        string="Daftar Anggota Keluarga",
    )
    dependent_count = fields.Integer(
        string="Jumlah Tanggungan Terdaftar",
        compute="_compute_dependent_count",
        store=True,
    )

    # -------------------------------------------------------------------------
    # WILAYAH ADMINISTRASI KEMENDAGRI
    # -------------------------------------------------------------------------
    province_id = fields.Many2one(
        comodel_name="npo.administrative.province",
        string="Provinsi",
        tracking=True,
    )
    regency_id = fields.Many2one(
        comodel_name="npo.administrative.regency",
        string="Kabupaten / Kota",
        domain="[('province_id', '=?', province_id)]",
        tracking=True,
    )
    district_id = fields.Many2one(
        comodel_name="npo.administrative.district",
        string="Kecamatan",
        domain="[('regency_id', '=?', regency_id)]",
        tracking=True,
    )
    village_id = fields.Many2one(
        comodel_name="npo.administrative.village",
        string="Kelurahan / Desa",
        domain="[('district_id', '=?', district_id)]",
        tracking=True,
    )
    rt = fields.Char(
        string="RT",
        size=4,
    )
    rw = fields.Char(
        string="RW",
        size=4,
    )
    postal_code = fields.Char(
        string="Kode Pos",
        size=6,
    )
    full_administrative_address = fields.Text(
        string="Alamat Lengkap Terstandarisasi",
        compute="_compute_full_administrative_address",
        store=True,
    )

    # -------------------------------------------------------------------------
    # CONSTRAINTS & COMPUTED FIELDS
    # -------------------------------------------------------------------------
    if hasattr(models, "Constraint"):
        _nik_company_uniq = models.Constraint(
            "unique(nik, company_id)",
            "NIK sudah terdaftar dalam sistem untuk entitas/perusahaan ini! NIK harus unik.",
        )
    else:
        _sql_constraints = [
            (
                "nik_company_uniq",
                "unique(nik, company_id)",
                "NIK sudah terdaftar dalam sistem untuk entitas/perusahaan ini! NIK harus unik.",
            ),
        ]

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            # Standarisasi NIK & KK (strip whitespace, None jika string kosong agar sql constraint tidak clash)
            if "nik" in vals:
                vals["nik"] = vals["nik"].strip() if vals["nik"] else False
            if "kk_number" in vals:
                vals["kk_number"] = vals["kk_number"].strip() if vals["kk_number"] else False
            if "npwp" in vals:
                vals["npwp"] = vals["npwp"].strip() if vals["npwp"] else False
            if "nib" in vals:
                vals["nib"] = vals["nib"].strip() if vals["nib"] else False
        return super().create(vals_list)

    def write(self, vals):
        if "nik" in vals:
            vals["nik"] = vals["nik"].strip() if vals["nik"] else False
        if "kk_number" in vals:
            vals["kk_number"] = vals["kk_number"].strip() if vals["kk_number"] else False
        if "npwp" in vals:
            vals["npwp"] = vals["npwp"].strip() if vals["npwp"] else False
        if "nib" in vals:
            vals["nib"] = vals["nib"].strip() if vals["nib"] else False
        return super().write(vals)

    @api.depends("birth_date")
    def _compute_age(self):
        today = date.today()
        for rec in self:
            if rec.birth_date:
                born = rec.birth_date
                rec.age = today.year - born.year - ((today.month, today.day) < (born.month, born.day))
            else:
                rec.age = 0

    @api.depends("family_member_ids")
    def _compute_dependent_count(self):
        for rec in self:
            rec.dependent_count = len(rec.family_member_ids)

    @api.depends("street", "rt", "rw", "village_id", "district_id", "regency_id", "province_id", "postal_code")
    def _compute_full_administrative_address(self):
        for rec in self:
            parts = []
            if rec.street:
                parts.append(rec.street)
            rt_rw = []
            if rec.rt:
                rt_rw.append(f"RT {rec.rt.zfill(3)}")
            if rec.rw:
                rt_rw.append(f"RW {rec.rw.zfill(3)}")
            if rt_rw:
                parts.append(" / ".join(rt_rw))
            if rec.village_id:
                prefix = "Kel." if rec.village_id.type == "kelurahan" else "Ds."
                parts.append(f"{prefix} {rec.village_id.name}")
            if rec.district_id:
                parts.append(f"Kec. {rec.district_id.name}")
            if rec.regency_id:
                prefix = "Kota" if rec.regency_id.type == "kota" else "Kab."
                parts.append(f"{prefix} {rec.regency_id.name}")
            if rec.province_id:
                parts.append(f"Prov. {rec.province_id.name}")
            if rec.postal_code:
                parts.append(rec.postal_code)

            rec.full_administrative_address = ", ".join(parts) if parts else ""

    # -------------------------------------------------------------------------
    # VALIDASI INTEGRITAS NIK, KK, NPWP, NIB
    # -------------------------------------------------------------------------
    @api.constrains("nik", "gender", "birth_date")
    def _check_nik(self):
        for rec in self:
            if not rec.nik:
                continue

            # 1. Validasi 16 Digit Numerik
            if not re.match(r"^\d{16}$", rec.nik):
                raise ValidationError(
                    _("NIK '%s' tidak valid! NIK harus terdiri dari tepat 16 digit angka.") % rec.nik
                )

            # 2. Integritas Numerik Tanggal Lahir pada NIK
            # Karakter ke-7 dan 8 adalah tanggal lahir (pria: 01-31, wanita: 41-71)
            # Karakter ke-9 dan 10 adalah bulan lahir (01-12)
            day_str = rec.nik[6:8]
            month_str = rec.nik[8:10]
            year_str = rec.nik[10:12]

            day = int(day_str)
            month = int(month_str)
            year_2digit = int(year_str)

            # Cek validitas bulan
            if not (1 <= month <= 12):
                raise ValidationError(
                    _(
                        "Bulan lahir pada NIK '%(nik)s' (digit 9-10: %(month)s) tidak valid! Bulan harus di antara 01 sampai 12."
                    )
                    % {"nik": rec.nik, "month": month_str}
                )

            # Cek validitas tanggal
            is_valid_male_day = 1 <= day <= 31
            is_valid_female_day = 41 <= day <= 71

            if not (is_valid_male_day or is_valid_female_day):
                raise ValidationError(
                    _(
                        "Tanggal lahir pada NIK '%(nik)s' (digit 7-8: %(day)s) tidak valid! "
                        "Tanggal harus antara 01-31 (laki-laki) atau 41-71 (perempuan)."
                    )
                    % {"nik": rec.nik, "day": day_str}
                )

            # Cek konsistensi jenis kelamin jika diisi
            if rec.gender == "female" and is_valid_male_day:
                raise ValidationError(
                    _(
                        "Inkonsistensi Gender: NIK '%(nik)s' memiliki kode tanggal %(day)02d "
                        "(Laki-laki), tetapi jenis kelamin kontak dipilih 'Perempuan'."
                    )
                    % {"nik": rec.nik, "day": day}
                )
            elif rec.gender == "male" and is_valid_female_day:
                raise ValidationError(
                    _(
                        "Inkonsistensi Gender: NIK '%(nik)s' memiliki kode tanggal %(day)02d "
                        "(Perempuan), tetapi jenis kelamin kontak dipilih 'Laki-laki'."
                    )
                    % {"nik": rec.nik, "day": day}
                )

            # Cek konsistensi tanggal lahir jika diisi
            if rec.birth_date:
                expected_day = rec.birth_date.day + 40 if rec.gender == "female" or is_valid_female_day else rec.birth_date.day
                expected_month = rec.birth_date.month
                expected_year_2digit = rec.birth_date.year % 100

                if (day != expected_day) or (month != expected_month) or (year_2digit != expected_year_2digit):
                    raise ValidationError(
                        _(
                            "Inkonsistensi Tanggal Lahir: Kode tanggal lahir di NIK (%(day)02d-%(month)02d-%(year)02d) "
                            "tidak sesuai dengan Tanggal Lahir kontak (%(birth)s)!"
                        )
                        % {
                            "day": day,
                            "month": month,
                            "year": year_2digit,
                            "birth": rec.birth_date.strftime("%d-%m-%Y"),
                        }
                    )

            # 3. Deteksi Duplikasi NIK secara Proaktif
            dup = self.search(
                [
                    ("nik", "=", rec.nik),
                    ("id", "!=", rec.id),
                    ("company_id", "=", rec.company_id.id),
                ],
                limit=1,
            )
            if dup:
                raise ValidationError(
                    _(
                        "Duplikasi NIK terdeteksi! NIK '%(nik)s' sudah terdaftar atas nama kontak '%(name)s' (ID: %(id)s)."
                    )
                    % {"nik": rec.nik, "name": dup.name, "id": dup.id}
                )

    @api.constrains("kk_number", "family_role")
    def _check_kk_number(self):
        for rec in self:
            if not rec.kk_number:
                continue

            # Validasi 16 Digit
            if not re.match(r"^\d{16}$", rec.kk_number):
                raise ValidationError(
                    _("Nomor KK '%s' tidak valid! Nomor Kartu Keluarga harus terdiri dari tepat 16 digit angka.")
                    % rec.kk_number
                )

            # Cegah duplikasi Kepala Keluarga dalam satu Nomor KK yang sama
            if rec.family_role == "head":
                dup_head = self.search(
                    [
                        ("kk_number", "=", rec.kk_number),
                        ("family_role", "=", "head"),
                        ("id", "!=", rec.id),
                        ("company_id", "=", rec.company_id.id),
                    ],
                    limit=1,
                )
                if dup_head:
                    raise ValidationError(
                        _(
                            "Nomor KK '%(kk)s' sudah memiliki Kepala Keluarga yang terdaftar, "
                            "yaitu '%(name)s'. Dalam satu Kartu Keluarga hanya boleh ada 1 Kepala Keluarga!"
                        )
                        % {"kk": rec.kk_number, "name": dup_head.name}
                    )

    @api.constrains("npwp")
    def _check_npwp(self):
        for rec in self:
            if not rec.npwp:
                continue
            clean_npwp = re.sub(r"[^0-9]", "", rec.npwp)
            if len(clean_npwp) not in (15, 16):
                raise ValidationError(
                    _("NPWP '%s' tidak valid! NPWP harus berupa 15 digit (format lama) atau 16 digit (format PMK 112/2022).")
                    % rec.npwp
                )

    @api.constrains("nib")
    def _check_nib(self):
        for rec in self:
            if not rec.nib:
                continue
            clean_nib = re.sub(r"[^0-9]", "", rec.nib)
            if len(clean_nib) != 13:
                raise ValidationError(
                    _("NIB '%s' tidak valid! Nomor Induk Berusaha (NIB) harus terdiri dari 13 digit angka.")
                    % rec.nib
                )

    # -------------------------------------------------------------------------
    # ONCHANGE CASCADING LOGIC UNTUK WILAYAH ADMINISTRASI
    # -------------------------------------------------------------------------
    @api.onchange("village_id")
    def _onchange_village_id(self):
        if self.village_id:
            self.district_id = self.village_id.district_id
            self.regency_id = self.village_id.regency_id
            self.province_id = self.village_id.province_id
            if self.village_id.postal_code:
                self.postal_code = self.village_id.postal_code

    @api.onchange("district_id")
    def _onchange_district_id(self):
        if self.district_id:
            self.regency_id = self.district_id.regency_id
            self.province_id = self.district_id.province_id
            if self.village_id and self.village_id.district_id != self.district_id:
                self.village_id = False

    @api.onchange("regency_id")
    def _onchange_regency_id(self):
        if self.regency_id:
            self.province_id = self.regency_id.province_id
            if self.district_id and self.district_id.regency_id != self.regency_id:
                self.district_id = False
            if self.village_id and self.village_id.regency_id != self.regency_id:
                self.village_id = False

    @api.onchange("province_id")
    def _onchange_province_id(self):
        if self.province_id:
            if self.regency_id and self.regency_id.province_id != self.province_id:
                self.regency_id = False
            if self.district_id and self.district_id.province_id != self.province_id:
                self.district_id = False
            if self.village_id and self.village_id.province_id != self.province_id:
                self.village_id = False
