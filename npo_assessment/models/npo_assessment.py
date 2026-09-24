# Copyright 2026 Inisiatif Mandiri Filantropi Indonesia
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class NpoAssessment(models.Model):
    _name = "npo.assessment"
    _description = "Survei & Asesmen Kelayakan Mustahik / Klien NPO"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "assessment_date desc, id desc"

    name = fields.Char(
        string="Nomor Asesmen",
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _("Baru"),
        tracking=True,
    )
    partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Nama Mustahik / Calon Penerima Manfaat",
        required=True,
        tracking=True,
        index=True,
    )
    nik = fields.Char(
        string="NIK",
        related="partner_id.nik",
        store=True,
        readonly=True,
    )
    assessment_date = fields.Date(
        string="Tanggal Survei / Asesmen",
        default=fields.Date.context_today,
        required=True,
        tracking=True,
    )
    surveyor_id = fields.Many2one(
        comodel_name="res.users",
        string="Petugas Surveyor",
        default=lambda self: self.env.user,
        required=True,
        tracking=True,
    )
    assessment_type = fields.Selection(
        selection=[
            ("initial", "Asesmen Awal / Baru"),
            ("routine", "Evaluasi / Re-Asesmen Berkala"),
            ("emergency", "Asesmen Cepat Tanggap Darurat"),
        ],
        string="Jenis Asesmen",
        default="initial",
        required=True,
    )
    state = fields.Selection(
        selection=[
            ("draft", "Draf"),
            ("submitted", "Diajukan"),
            ("verified", "Diverifikasi"),
            ("approved", "Disetujui"),
            ("rejected", "Ditolak / Tidak Layak"),
        ],
        string="Status",
        default="draft",
        required=True,
        tracking=True,
    )
    line_ids = fields.One2many(
        comodel_name="npo.assessment.line",
        inverse_name="assessment_id",
        string="Rincian Parameter Asesmen",
    )
    total_score = fields.Float(
        string="Skor Total Asesmen",
        compute="_compute_total_score",
        store=True,
        tracking=True,
    )
    poverty_classification = fields.Selection(
        selection=[
            ("extreme_poor", "Sangat Miskin / Fakir (Prioritas I)"),
            ("poor", "Miskin (Prioritas II)"),
            ("near_poor", "Rentan Miskin / Desil 3"),
            ("non_poor", "Mampu / Tidak Layak"),
        ],
        string="Klasifikasi Kelayakan",
        compute="_compute_poverty_classification",
        store=True,
        tracking=True,
    )
    survey_summary = fields.Text(
        string="Hasil Observasi Lapangan & Fakta Temuan",
    )
    recommendation = fields.Text(
        string="Rekomendasi Bantuan & Tindak Lanjut",
    )
    approved_by_id = fields.Many2one(
        comodel_name="res.users",
        string="Disetujui Oleh",
        readonly=True,
        tracking=True,
    )
    approval_date = fields.Date(
        string="Tanggal Persetujuan",
        readonly=True,
    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name", _("Baru")) == _("Baru"):
                vals["name"] = self.env["ir.sequence"].next_by_code("npo.assessment") or _("Baru")
        return super().create(vals_list)

    @api.depends("line_ids.score", "line_ids.weight")
    def _compute_total_score(self):
        for rec in self:
            if not rec.line_ids:
                rec.total_score = 0.0
                continue
            weighted_sum = sum(line.score * line.weight for line in rec.line_ids)
            total_weight = sum(line.weight for line in rec.line_ids) or 1.0
            rec.total_score = round(weighted_sum / total_weight, 2)

    @api.depends("total_score")
    def _compute_poverty_classification(self):
        for rec in self:
            if rec.total_score <= 30.0:
                rec.poverty_classification = "extreme_poor"
            elif rec.total_score <= 55.0:
                rec.poverty_classification = "poor"
            elif rec.total_score <= 75.0:
                rec.poverty_classification = "near_poor"
            else:
                rec.poverty_classification = "non_poor"

    def action_load_default_criteria(self):
        """Memuat indikator kriteria aktif ke dalam tabel asesmen"""
        self.ensure_one()
        if self.state != "draft":
            raise UserError(_("Indikator hanya dapat dimuat ulang saat asesmen berstatus Draf."))
        self.line_ids.unlink()
        criteria = self.env["npo.assessment.criterion"].search([("active", "=", True)])
        lines = []
        for crit in criteria:
            lines.append((0, 0, {
                "category_id": crit.category_id.id,
                "criterion_id": crit.id,
                "weight": crit.weight,
                "score": 0.0,
            }))
        self.write({"line_ids": lines})

    def action_submit(self):
        for rec in self:
            if not rec.line_ids:
                raise UserError(_("Harap isi parameter asesmen sebelum mengajukan."))
            rec.state = "submitted"

    def action_verify(self):
        self.write({"state": "verified"})

    def action_approve(self):
        self.write({
            "state": "approved",
            "approved_by_id": self.env.user.id,
            "approval_date": fields.Date.context_today(self),
        })
        # Tandai kontak sebagai penerima manfaat
        for rec in self:
            if rec.partner_id:
                rec.partner_id.write({"is_npo_beneficiary": True})

    def action_reject(self):
        self.write({"state": "rejected"})

    def action_draft(self):
        self.write({"state": "draft"})


class NpoAssessmentLine(models.Model):
    _name = "npo.assessment.line"
    _description = "Baris Penilaian Parameter Asesmen"
    _order = "category_id asc, id asc"

    assessment_id = fields.Many2one(
        comodel_name="npo.assessment",
        string="Asesmen",
        required=True,
        ondelete="cascade",
    )
    category_id = fields.Many2one(
        comodel_name="npo.assessment.category",
        string="Kategori",
        required=True,
    )
    criterion_id = fields.Many2one(
        comodel_name="npo.assessment.criterion",
        string="Parameter / Kriteria",
        required=True,
    )
    option_id = fields.Many2one(
        comodel_name="npo.assessment.criterion.option",
        string="Pilihan Jawaban Kondisi",
        domain="[('criterion_id', '=', criterion_id)]",
    )
    weight = fields.Float(
        string="Bobot",
        default=1.0,
    )
    score = fields.Float(
        string="Skor Diperoleh",
        default=0.0,
    )
    notes = fields.Char(
        string="Keterangan / Temuan Spesifik",
    )

    @api.onchange("option_id")
    def _onchange_option_id(self):
        if self.option_id:
            self.score = self.option_id.score
