# Copyright 2026 Inisiatif Mandiri Filantropi Indonesia
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


class NpoDisbursement(models.Model):
    _name = "npo.disbursement"
    _description = "Transaksi Penyaluran Manfaat NPO"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "disbursement_date desc, id desc"

    name = fields.Char(
        string="Nomor Penyaluran",
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _("Baru"),
        tracking=True,
    )
    program_id = fields.Many2one(
        comodel_name="npo.disbursement.program",
        string="Program Penyaluran",
        required=True,
        tracking=True,
        domain="[('state', '=', 'active')]",
    )
    program_nature = fields.Selection(
        related="program_id.program_nature",
        string="Sifat Program",
        store=True,
        readonly=True,
    )
    disbursement_date = fields.Date(
        string="Tanggal Penyaluran",
        default=fields.Date.context_today,
        required=True,
        tracking=True,
    )
    responsible_user_id = fields.Many2one(
        comodel_name="res.users",
        string="Penanggung Jawab Lapangan",
        default=lambda self: self.env.user,
        required=True,
        tracking=True,
    )
    disbursement_type = fields.Selection(
        selection=[
            ("cash", "Uang Tunai (Cash Handover)"),
            ("bank_transfer", "Transfer Bank / Rekening"),
            ("goods", "Barang / Natura / Sembako"),
            ("service", "Layanan Jasa / Beasiswa / Pelatihan"),
        ],
        string="Metode Penyaluran",
        default="bank_transfer",
        required=True,
    )
    currency_id = fields.Many2one(
        comodel_name="res.currency",
        string="Mata Uang",
        default=lambda self: self.env.company.currency_id,
        required=True,
    )
    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Lembaga / Perusahaan",
        default=lambda self: self.env.company,
        required=True,
    )
    state = fields.Selection(
        selection=[
            ("draft", "Draf"),
            ("submitted", "Diajukan"),
            ("approved", "Disetujui Pimpinan"),
            ("disbursed", "Tersalurkan / Selesai"),
            ("cancelled", "Dibatalkan"),
        ],
        string="Status",
        default="draft",
        required=True,
        tracking=True,
    )
    line_ids = fields.One2many(
        comodel_name="npo.disbursement.line",
        inverse_name="disbursement_id",
        string="Rincian Penerima Manfaat",
    )
    total_amount = fields.Monetary(
        string="Total Nominal Bantuan",
        compute="_compute_total_amount",
        store=True,
        currency_field="currency_id",
        tracking=True,
    )
    total_beneficiaries = fields.Integer(
        string="Total Penerima Manfaat",
        compute="_compute_total_beneficiaries",
        store=True,
    )
    notes = fields.Text(
        string="Catatan Penyaluran & Laporan Lapangan",
    )
    approved_by_id = fields.Many2one(
        comodel_name="res.users",
        string="Disetujui Oleh",
        readonly=True,
    )
    approval_date = fields.Date(
        string="Tanggal Persetujuan",
        readonly=True,
    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name", _("Baru")) == _("Baru"):
                vals["name"] = self.env["ir.sequence"].next_by_code("npo.disbursement") or _("Baru")
        return super().create(vals_list)

    @api.depends("line_ids.amount")
    def _compute_total_amount(self):
        for rec in self:
            rec.total_amount = sum(rec.line_ids.mapped("amount"))

    @api.depends("line_ids")
    def _compute_total_beneficiaries(self):
        for rec in self:
            rec.total_beneficiaries = len(rec.line_ids)

    def action_submit(self):
        for rec in self:
            if not rec.line_ids:
                raise UserError(_("Mohon masukkan minimal 1 baris penerima manfaat."))
            if rec.total_amount <= 0:
                raise UserError(_("Total nominal penyaluran harus lebih besar dari 0."))
            rec.state = "submitted"

    def action_approve(self):
        self.write({
            "state": "approved",
            "approved_by_id": self.env.user.id,
            "approval_date": fields.Date.context_today(self),
        })

    def action_disburse(self):
        """Dapat di-override oleh modul zakat_distribution untuk membuat jurnal otomatis"""
        for rec in self:
            rec.state = "disbursed"

    def action_cancel(self):
        self.write({"state": "cancelled"})

    def action_draft(self):
        self.write({"state": "draft"})


class NpoDisbursementLine(models.Model):
    _name = "npo.disbursement.line"
    _description = "Baris Rincian Penerima Manfaat Penyaluran"
    _order = "id asc"

    disbursement_id = fields.Many2one(
        comodel_name="npo.disbursement",
        string="Induk Penyaluran",
        required=True,
        ondelete="cascade",
    )
    partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Nama Penerima Manfaat / Mustahik",
        required=True,
    )
    nik = fields.Char(
        string="NIK",
        related="partner_id.nik",
        store=True,
        readonly=True,
    )
    assessment_id = fields.Many2one(
        comodel_name="npo.assessment",
        string="Rujukan Asesmen",
        domain="[('partner_id', '=', partner_id), ('state', '=', 'approved')]",
    )
    currency_id = fields.Many2one(
        related="disbursement_id.currency_id",
        string="Mata Uang",
        readonly=True,
    )
    amount = fields.Monetary(
        string="Nominal Bantuan (Rp)",
        currency_field="currency_id",
        required=True,
        default=0.0,
    )
    description = fields.Char(
        string="Keterangan / Bantuan Spesifik",
        help="Contoh: Paket Sembako Ramadhan, Beasiswa Kuliah Semester 5",
    )
