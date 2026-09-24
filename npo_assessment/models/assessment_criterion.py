# Copyright 2026 Inisiatif Mandiri Filantropi Indonesia
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).

from odoo import fields, models


class NpoAssessmentCriterion(models.Model):
    _name = "npo.assessment.criterion"
    _description = "Kriteria & Parameter Penilaian Asesmen"
    _order = "sequence asc, id asc"

    name = fields.Char(
        string="Nama Indikator / Kriteria",
        required=True,
        index=True,
        help="Contoh: Jenis Lantai Rumah, Sumber Penerangan, Status Kepemilikan Rumah",
    )
    code = fields.Char(
        string="Kode Kriteria",
        required=True,
        index=True,
    )
    category_id = fields.Many2one(
        comodel_name="npo.assessment.category",
        string="Kategori Asesmen",
        required=True,
        ondelete="cascade",
        index=True,
    )
    sequence = fields.Integer(
        string="Urutan",
        default=10,
    )
    weight = fields.Float(
        string="Bobot Parameter",
        default=1.0,
        help="Bobot relatif dalam kategori.",
    )
    option_ids = fields.One2many(
        comodel_name="npo.assessment.criterion.option",
        inverse_name="criterion_id",
        string="Pilihan Skor Jawaban",
    )
    description = fields.Text(
        string="Petunjuk Lapangan",
    )
    active = fields.Boolean(
        string="Aktif",
        default=True,
    )


class NpoAssessmentCriterionOption(models.Model):
    _name = "npo.assessment.criterion.option"
    _description = "Opsi & Poin Skor Kriteria Asesmen"
    _order = "sequence asc, score asc"

    name = fields.Char(
        string="Deskripsi Opsi Kondisi",
        required=True,
        help="Contoh: Tanah / Semen Retak / Keramik Rusak",
    )
    criterion_id = fields.Many2one(
        comodel_name="npo.assessment.criterion",
        string="Kriteria",
        required=True,
        ondelete="cascade",
        index=True,
    )
    score = fields.Float(
        string="Poin Skor",
        required=True,
        default=0.0,
        help="Skor kondisi (makin rendah makin miskin/rentan).",
    )
    sequence = fields.Integer(
        string="Urutan",
        default=10,
    )
