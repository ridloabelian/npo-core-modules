# Copyright 2026 Inisiatif Mandiri Filantropi Indonesia
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).

from odoo import api, fields, models


class NpoDisbursementProgram(models.Model):
    _name = "npo.disbursement.program"
    _description = "Program Penyaluran & Pendayagunaan NPO"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "sequence asc, name asc"

    name = fields.Char(
        string="Nama Program",
        required=True,
        tracking=True,
        index=True,
    )
    code = fields.Char(
        string="Kode Program",
        required=True,
        index=True,
    )
    sequence = fields.Integer(
        string="Urutan",
        default=10,
    )
    program_nature = fields.Selection(
        selection=[
            ("consumptive", "Pendistribusian (Konsumtif / Bantuan Darurat)"),
            ("productive", "Pendayagunaan (Produktif / Pemberdayaan Mandiri)"),
        ],
        string="Sifat Program",
        default="consumptive",
        required=True,
        tracking=True,
    )
    target_beneficiary_count = fields.Integer(
        string="Target Penerima Manfaat",
        default=0,
    )
    budget_allocated = fields.Monetary(
        string="Plafon Anggaran Program",
        currency_field="currency_id",
        tracking=True,
    )
    budget_realized = fields.Monetary(
        string="Realisasi Penyaluran",
        compute="_compute_budget_realized",
        store=True,
        currency_field="currency_id",
    )
    budget_remaining = fields.Monetary(
        string="Sisa Anggaran",
        compute="_compute_budget_remaining",
        store=True,
        currency_field="currency_id",
    )
    currency_id = fields.Many2one(
        comodel_name="res.currency",
        string="Mata Uang",
        default=lambda self: self.env.company.currency_id,
        required=True,
    )
    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Entitas / Lembaga",
        default=lambda self: self.env.company,
        required=True,
    )
    start_date = fields.Date(
        string="Tanggal Mulai",
    )
    end_date = fields.Date(
        string="Tanggal Berakhir",
    )
    state = fields.Selection(
        selection=[
            ("draft", "Draf"),
            ("active", "Aktif Berjalan"),
            ("completed", "Selesai / Terpenuhi"),
            ("cancelled", "Dibatalkan"),
        ],
        string="Status",
        default="draft",
        tracking=True,
    )
    description = fields.Text(
        string="Tujuan & Deskripsi Program",
    )
    disbursement_ids = fields.One2many(
        comodel_name="npo.disbursement",
        inverse_name="program_id",
        string="Daftar Realisasi Penyaluran",
    )
    actual_beneficiary_count = fields.Integer(
        string="Realisasi Penerima Manfaat",
        compute="_compute_actual_beneficiary_count",
    )

    @api.depends("disbursement_ids.total_amount", "disbursement_ids.state")
    def _compute_budget_realized(self):
        for rec in self:
            disbursed = rec.disbursement_ids.filtered(lambda d: d.state == "disbursed")
            rec.budget_realized = sum(disbursed.mapped("total_amount"))

    @api.depends("budget_allocated", "budget_realized")
    def _compute_budget_remaining(self):
        for rec in self:
            rec.budget_remaining = rec.budget_allocated - rec.budget_realized

    @api.depends("disbursement_ids.line_ids.partner_id", "disbursement_ids.state")
    def _compute_actual_beneficiary_count(self):
        for rec in self:
            disbursed = rec.disbursement_ids.filtered(lambda d: d.state == "disbursed")
            partners = disbursed.mapped("line_ids.partner_id")
            rec.actual_beneficiary_count = len(set(partners.ids))

    def action_activate(self):
        self.write({"state": "active"})

    def action_complete(self):
        self.write({"state": "completed"})

    def action_draft(self):
        self.write({"state": "draft"})
