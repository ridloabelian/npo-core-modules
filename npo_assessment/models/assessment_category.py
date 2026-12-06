# Copyright 2026 Inisiatif Mandiri Filantropi Indonesia
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


class NpoAssessmentCategory(models.Model):
    _name = "npo.assessment.category"
    _description = "Kategori Penilaian Asesmen Kemiskinan"
    _order = "sequence asc, id asc"

    name = fields.Char(
        string="Nama Kategori Penilaian",
        required=True,
        index=True,
        help="Contoh: Kondisi Fisik Rumah, Kepemilikan Aset, Daya Listrik & Sanitasi, Beban Ekonomi",
    )
    code = fields.Char(
        string="Kode Kategori",
        required=True,
        index=True,
    )
    weight = fields.Float(
        string="Bobot Kategori (%)",
        default=20.0,
        help="Bobot kontribusi kategori ini dalam perhitungan Skor Kemiskinan Total (0-100%).",
    )
    sequence = fields.Integer(
        string="Urutan",
        default=10,
    )
    criterion_ids = fields.One2many(
        comodel_name="npo.assessment.criterion",
        inverse_name="category_id",
        string="Daftar Parameter / Kriteria",
    )
    criterion_count = fields.Integer(
        string="Jumlah Kriteria",
        compute="_compute_criterion_count",
    )
    description = fields.Text(
        string="Deskripsi / Panduan Surveyor",
    )
    active = fields.Boolean(
        string="Aktif",
        default=True,
    )

    if hasattr(models, "Constraint"):
        _code_uniq = models.Constraint("unique(code)", "Kode Kategori Penilaian harus unik!")
    else:
        _sql_constraints = [
            ("code_uniq", "unique(code)", "Kode Kategori Penilaian harus unik!"),
        ]

    @api.constrains("weight")
    def _check_weight(self):
        for rec in self:
            if not (0.0 <= rec.weight <= 100.0):
                raise ValidationError(_("Bobot kategori penilaian harus berada antara 0% sampai 100%."))

    @api.depends("criterion_ids")
    def _compute_criterion_count(self):
        for rec in self:
            rec.criterion_count = len(rec.criterion_ids)
