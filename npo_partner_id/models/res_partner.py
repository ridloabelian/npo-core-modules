# Copyright 2026 Inisiatif Mandiri Filantropi Indonesia
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).

import re
from datetime import date
from dateutil.relativedelta import relativedelta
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
        search="_search_age",
        store=False,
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
        compute="_compute_npo_currency_id",
        readonly=True,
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

    @api.model
    def _npo_setup_security_groups(self):
        """Konfigurasi grup keamanan NPO secara kompatibel untuk Odoo 18, 19, dan 20."""
        ResGroups = self.env["res.groups"].sudo()
        category = self.env.ref("npo_partner_id.category_npo_management", raise_if_not_found=False)
        group_user = self.env.ref("npo_partner_id.group_npo_user", raise_if_not_found=False)
        group_surveyor = self.env.ref("npo_partner_id.group_npo_surveyor", raise_if_not_found=False)
        group_manager = self.env.ref("npo_partner_id.group_npo_manager", raise_if_not_found=False)
        user_root = self.env.ref("base.user_root", raise_if_not_found=False)
        user_admin = self.env.ref("base.user_admin", raise_if_not_found=False)

        admin_users = [u.id for u in (user_root, user_admin) if u]
        if group_manager and admin_users:
            user_field = "user_ids" if "user_ids" in ResGroups._fields else "users" if "users" in ResGroups._fields else None
            if user_field:
                group_manager.sudo().write({user_field: [(4, uid) for uid in admin_users]})

        group_ids = [g.id for g in (group_user, group_surveyor, group_manager) if g]
        if category and group_ids:
            npo_groups = ResGroups.browse(group_ids)
            if "category_id" in ResGroups._fields:
                npo_groups.write({"category_id": category.id})
            elif "privilege_id" in ResGroups._fields and "res.groups.privilege" in self.env:
                Privilege = self.env["res.groups.privilege"].sudo()
                privilege = Privilege.search(
                    [("category_id", "=", category.id), ("name", "=", category.name)],
                    limit=1,
                )
                if not privilege:
                    privilege = Privilege.create({
                        "name": category.name,
                        "category_id": category.id,
                        "sequence": category.sequence,
                    })
                npo_groups.write({"privilege_id": privilege.id})

    @api.model
    def _sanitize_id_vals(self, vals):
        """Membersihkan spasi berlebih dan mengubah string kosong identitas menjadi False tanpa mutasi dict asal."""
        res = dict(vals)
        for field_name in ("nik", "kk_number", "npwp", "nib"):
            if field_name in res:
                val = res[field_name]
                if isinstance(val, str):
                    res[field_name] = val.strip() or False
                elif not val:
                    res[field_name] = False
        return res

    @api.model_create_multi
    def create(self, vals_list):
        sanitized_list = [self._sanitize_id_vals(vals) for vals in vals_list]
        return super().create(sanitized_list)

    def write(self, vals):
        return super().write(self._sanitize_id_vals(vals))

    @api.depends("company_id")
    def _compute_npo_currency_id(self):
        default_currency = self.env.company.currency_id
        for rec in self:
            rec.currency_id = rec.company_id.currency_id or default_currency

    @api.depends("birth_date")
    def _compute_age(self):
        today = fields.Date.context_today(self)
        for rec in self:
            if rec.birth_date:
                born = rec.birth_date
                age_val = today.year - born.year - ((today.month, today.day) < (born.month, born.day))
                rec.age = max(0, age_val)
            else:
                rec.age = 0

    @api.model
    def _search_age(self, operator, value):
        """Menerjemahkan pencarian usia ke domain birth_date secara dinamis."""
        today = fields.Date.context_today(self)

        def _cutoff(years):
            return today - relativedelta(years=years)

        def _combine_or(domains):
            if not domains:
                return [(0, "=", 1)]
            result = list(domains[0])
            for dom in domains[1:]:
                result = ["|"] + result + list(dom)
            return result

        def _domain_for_single(op, age_val):
            if op in ("=", "=="):
                if age_val < 0:
                    return [(0, "=", 1)]
                if age_val == 0:
                    return ["|", ("birth_date", "=", False), ("birth_date", ">", _cutoff(1))]
                return [
                    "&",
                    "&",
                    ("birth_date", "!=", False),
                    ("birth_date", "<=", _cutoff(age_val)),
                    ("birth_date", ">", _cutoff(age_val + 1)),
                ]
            if op in ("!=", "<>"):
                if age_val < 0:
                    return [(1, "=", 1)]
                if age_val == 0:
                    return ["&", ("birth_date", "!=", False), ("birth_date", "<=", _cutoff(1))]
                return [
                    "|",
                    "|",
                    ("birth_date", "=", False),
                    ("birth_date", ">", _cutoff(age_val)),
                    ("birth_date", "<=", _cutoff(age_val + 1)),
                ]
            if op == ">=":
                if age_val <= 0:
                    return [(1, "=", 1)]
                return ["&", ("birth_date", "!=", False), ("birth_date", "<=", _cutoff(age_val))]
            if op == ">":
                if age_val < 0:
                    return [(1, "=", 1)]
                return ["&", ("birth_date", "!=", False), ("birth_date", "<=", _cutoff(age_val + 1))]
            if op == "<":
                if age_val <= 0:
                    return [(0, "=", 1)]
                return ["|", ("birth_date", "=", False), ("birth_date", ">", _cutoff(age_val))]
            if op == "<=":
                if age_val < 0:
                    return [(0, "=", 1)]
                return ["|", ("birth_date", "=", False), ("birth_date", ">", _cutoff(age_val + 1))]
            return [(1, "=", 1)]

        if operator in ("in", "not in"):
            values = value if isinstance(value, (list, tuple, set)) else [value]
            parsed_vals = []
            for item in values:
                if item is False or item is None:
                    parsed_vals.append(0)
                else:
                    parsed_vals.append(int(item))
            if operator == "in":
                return _combine_or([_domain_for_single("=", v) for v in parsed_vals])
            if not parsed_vals:
                return [(1, "=", 1)]
            combined = []
            for v in parsed_vals:
                combined.extend(_domain_for_single("!=", v))
            return combined

        if value is False or value is None:
            parsed = 0
        else:
            parsed = int(value)
        return _domain_for_single(operator, parsed)

    @api.depends("family_member_ids")
    def _compute_dependent_count(self):
        for rec in self:
            rec.dependent_count = len(rec.family_member_ids)

    @api.depends("street", "rt", "rw", "village_id", "district_id", "regency_id", "province_id", "postal_code", "zip")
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
            postal = rec.postal_code or rec.zip
            if postal:
                parts.append(postal)

            rec.full_administrative_address = ", ".join(parts) if parts else ""

    # -------------------------------------------------------------------------
    # VALIDASI INTEGRITAS NIK, KK, NPWP, NIB & PROFIL SOSIAL
    # -------------------------------------------------------------------------
    @api.constrains("birth_date")
    def _check_birth_date(self):
        today = fields.Date.context_today(self)
        for rec in self:
            if rec.birth_date and rec.birth_date > today:
                raise ValidationError(
                    _("Tanggal lahir (%s) tidak boleh melebihi tanggal hari ini.")
                    % rec.birth_date.strftime("%d-%m-%Y")
                )

    @api.constrains("monthly_income", "monthly_expense")
    def _check_financial_amounts(self):
        for rec in self:
            if rec.monthly_income < 0:
                raise ValidationError(_("Penghasilan rata-rata / bulan tidak boleh bernilai negatif."))
            if rec.monthly_expense < 0:
                raise ValidationError(_("Pengeluaran pokok / bulan tidak boleh bernilai negatif."))

    @api.constrains("head_of_family_id", "family_role")
    def _check_family_hierarchy(self):
        for rec in self:
            if rec.head_of_family_id and rec.head_of_family_id == rec:
                raise ValidationError(_("Kontak tidak dapat menjadi Kepala Keluarga bagi dirinya sendiri."))
            if rec.family_role == "head" and rec.head_of_family_id:
                raise ValidationError(
                    _("Kontak dengan kedudukan 'Kepala Keluarga' tidak boleh memiliki referensi Kepala Keluarga lain.")
                )

    @api.onchange("family_role")
    def _onchange_family_role(self):
        if self.family_role == "head":
            self.head_of_family_id = False

    @api.onchange("nik")
    def _onchange_nik(self):
        if not self.nik:
            return
        cleaned = self.nik.strip()
        if re.match(r"^\d{16}$", cleaned) and not self.gender:
            day = int(cleaned[6:8])
            if 41 <= day <= 71:
                self.gender = "female"
            elif 1 <= day <= 31:
                self.gender = "male"

    @api.constrains("nik", "gender", "birth_date", "company_id")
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

            # Cek validitas tanggal kalender (mis. 30 Feb, 31 Apr, atau 29 Feb non-kabisat)
            actual_day = day - 40 if is_valid_female_day else day
            check_year = rec.birth_date.year if rec.birth_date else (2000 + year_2digit)
            try:
                date(check_year, month, actual_day)
            except ValueError:
                raise ValidationError(
                    _(
                        "Tanggal lahir pada NIK '%(nik)s' (%(day)02d-%(month)02d-%(year)02d) tidak valid secara kalender!"
                    )
                    % {"nik": rec.nik, "day": actual_day, "month": month, "year": year_2digit}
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
                if (
                    (actual_day != rec.birth_date.day)
                    or (month != rec.birth_date.month)
                    or (year_2digit != rec.birth_date.year % 100)
                ):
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

            # 3. Deteksi Duplikasi NIK secara Proaktif (abaikan record rules & status arsip)
            dup = self.sudo().with_context(active_test=False).search(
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

    @api.constrains("kk_number", "family_role", "company_id")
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
                dup_head = self.sudo().search(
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
            if not re.fullmatch(r"[\d.\-\s]+", rec.npwp):
                raise ValidationError(
                    _("NPWP '%s' tidak valid! NPWP hanya boleh berisi angka serta tanda titik atau strip.")
                    % rec.npwp
                )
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
            if not re.fullmatch(r"[\d.\-\s]+", rec.nib):
                raise ValidationError(
                    _("NIB '%s' tidak valid! Nomor Induk Berusaha (NIB) hanya boleh berisi angka.")
                    % rec.nib
                )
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
            if self.regency_id:
                self.city = self.regency_id.name
            if self.village_id.postal_code:
                self.postal_code = self.village_id.postal_code
                self.zip = self.village_id.postal_code

    @api.onchange("district_id")
    def _onchange_district_id(self):
        if self.district_id:
            self.regency_id = self.district_id.regency_id
            self.province_id = self.district_id.province_id
            if self.regency_id:
                self.city = self.regency_id.name
            if self.village_id and self.village_id.district_id != self.district_id:
                self.village_id = False

    @api.onchange("regency_id")
    def _onchange_regency_id(self):
        if self.regency_id:
            self.province_id = self.regency_id.province_id
            self.city = self.regency_id.name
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
