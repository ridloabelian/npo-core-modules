# Copyright 2026 Inisiatif Mandiri Filantropi Indonesia
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).

from odoo import api, fields, models


class NpoAdministrativeProvince(models.Model):
    _name = "npo.administrative.province"
    _description = "Wilayah Administrasi: Provinsi (Kemendagri)"
    _order = "code asc"
    _rec_names_search = ["name", "code"]

    code = fields.Char(
        string="Kode Kemendagri",
        size=2,
        required=True,
        index=True,
        help="Kode 2-digit resmi Kemendagri untuk Provinsi (contoh: 31 untuk DKI Jakarta)",
    )
    name = fields.Char(
        string="Nama Provinsi",
        required=True,
        index=True,
    )
    regency_ids = fields.One2many(
        comodel_name="npo.administrative.regency",
        inverse_name="province_id",
        string="Daftar Kabupaten / Kota",
    )
    regency_count = fields.Integer(
        string="Jumlah Kab/Kota",
        compute="_compute_regency_count",
    )

    if hasattr(models, "Constraint"):
        _code_uniq = models.Constraint("unique(code)", "Kode Provinsi Kemendagri harus unik!")
    else:
        _sql_constraints = [
            ("code_uniq", "unique(code)", "Kode Provinsi Kemendagri harus unik!"),
        ]

    @api.depends("regency_ids")
    def _compute_regency_count(self):
        for rec in self:
            rec.regency_count = len(rec.regency_ids)

    @api.depends("code", "name")
    def _compute_display_name(self):
        for rec in self:
            rec.display_name = f"[{rec.code}] {rec.name}" if rec.code else (rec.name or "")


class NpoAdministrativeRegency(models.Model):
    _name = "npo.administrative.regency"
    _description = "Wilayah Administrasi: Kabupaten / Kota (Kemendagri)"
    _order = "code asc"
    _rec_names_search = ["name", "code"]

    code = fields.Char(
        string="Kode Kemendagri",
        size=5,
        required=True,
        index=True,
        help="Kode resmi Kemendagri untuk Kabupaten/Kota (contoh: 31.71 atau 32.01)",
    )
    name = fields.Char(
        string="Nama Kabupaten / Kota",
        required=True,
        index=True,
    )
    type = fields.Selection(
        selection=[
            ("kabupaten", "Kabupaten"),
            ("kota", "Kota"),
        ],
        string="Tipe Wilayah",
        default="kabupaten",
        required=True,
    )
    province_id = fields.Many2one(
        comodel_name="npo.administrative.province",
        string="Provinsi",
        required=True,
        ondelete="cascade",
        index=True,
    )
    district_ids = fields.One2many(
        comodel_name="npo.administrative.district",
        inverse_name="regency_id",
        string="Daftar Kecamatan",
    )
    district_count = fields.Integer(
        string="Jumlah Kecamatan",
        compute="_compute_district_count",
    )

    if hasattr(models, "Constraint"):
        _code_uniq = models.Constraint("unique(code)", "Kode Kabupaten/Kota Kemendagri harus unik!")
    else:
        _sql_constraints = [
            ("code_uniq", "unique(code)", "Kode Kabupaten/Kota Kemendagri harus unik!"),
        ]

    @api.depends("district_ids")
    def _compute_district_count(self):
        for rec in self:
            rec.district_count = len(rec.district_ids)

    @api.depends("code", "name", "type")
    def _compute_display_name(self):
        for rec in self:
            prefix = "Kota" if rec.type == "kota" else "Kab."
            rec.display_name = f"[{rec.code}] {prefix} {rec.name}" if rec.code else (rec.name or "")


class NpoAdministrativeDistrict(models.Model):
    _name = "npo.administrative.district"
    _description = "Wilayah Administrasi: Kecamatan (Kemendagri)"
    _order = "code asc"
    _rec_names_search = ["name", "code"]

    code = fields.Char(
        string="Kode Kemendagri",
        size=8,
        required=True,
        index=True,
        help="Kode resmi Kemendagri untuk Kecamatan (contoh: 31.71.01 atau 32.01.01)",
    )
    name = fields.Char(
        string="Nama Kecamatan",
        required=True,
        index=True,
    )
    regency_id = fields.Many2one(
        comodel_name="npo.administrative.regency",
        string="Kabupaten / Kota",
        required=True,
        ondelete="cascade",
        index=True,
    )
    province_id = fields.Many2one(
        comodel_name="npo.administrative.province",
        string="Provinsi",
        related="regency_id.province_id",
        store=True,
        readonly=True,
    )
    village_ids = fields.One2many(
        comodel_name="npo.administrative.village",
        inverse_name="district_id",
        string="Daftar Desa / Kelurahan",
    )
    village_count = fields.Integer(
        string="Jumlah Desa/Kelurahan",
        compute="_compute_village_count",
    )

    if hasattr(models, "Constraint"):
        _code_uniq = models.Constraint("unique(code)", "Kode Kecamatan Kemendagri harus unik!")
    else:
        _sql_constraints = [
            ("code_uniq", "unique(code)", "Kode Kecamatan Kemendagri harus unik!"),
        ]

    @api.depends("village_ids")
    def _compute_village_count(self):
        for rec in self:
            rec.village_count = len(rec.village_ids)

    @api.depends("code", "name")
    def _compute_display_name(self):
        for rec in self:
            rec.display_name = f"[{rec.code}] Kec. {rec.name}" if rec.code else (rec.name or "")


class NpoAdministrativeVillage(models.Model):
    _name = "npo.administrative.village"
    _description = "Wilayah Administrasi: Kelurahan / Desa (Kemendagri)"
    _order = "code asc"
    _rec_names_search = ["name", "code"]

    code = fields.Char(
        string="Kode Kemendagri",
        size=13,
        required=True,
        index=True,
        help="Kode resmi Kemendagri untuk Kelurahan/Desa (contoh: 31.71.01.1001)",
    )
    name = fields.Char(
        string="Nama Kelurahan / Desa",
        required=True,
        index=True,
    )
    type = fields.Selection(
        selection=[
            ("desa", "Desa"),
            ("kelurahan", "Kelurahan"),
        ],
        string="Tipe",
        default="kelurahan",
        required=True,
    )
    district_id = fields.Many2one(
        comodel_name="npo.administrative.district",
        string="Kecamatan",
        required=True,
        ondelete="cascade",
        index=True,
    )
    regency_id = fields.Many2one(
        comodel_name="npo.administrative.regency",
        string="Kabupaten / Kota",
        related="district_id.regency_id",
        store=True,
        readonly=True,
    )
    province_id = fields.Many2one(
        comodel_name="npo.administrative.province",
        string="Provinsi",
        related="district_id.province_id",
        store=True,
        readonly=True,
    )
    postal_code = fields.Char(
        string="Kode Pos",
        size=6,
        index=True,
    )

    if hasattr(models, "Constraint"):
        _code_uniq = models.Constraint("unique(code)", "Kode Desa/Kelurahan Kemendagri harus unik!")
    else:
        _sql_constraints = [
            ("code_uniq", "unique(code)", "Kode Desa/Kelurahan Kemendagri harus unik!"),
        ]

    @api.depends("code", "name", "type", "postal_code")
    def _compute_display_name(self):
        for rec in self:
            prefix = "Kel." if rec.type == "kelurahan" else "Ds."
            postal = f" ({rec.postal_code})" if rec.postal_code else ""
            rec.display_name = f"[{rec.code}] {prefix} {rec.name}{postal}" if rec.code else (rec.name or "")
