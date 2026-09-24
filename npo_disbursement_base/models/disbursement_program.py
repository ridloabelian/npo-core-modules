# Copyright 2026 Inisiatif Mandiri Filantropi Indonesia
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).

from odoo import api, fields, models


class NpoDisbursementProgram(models.Model):
    _name = "npo.disbursement.program"
    _description = "Program Penyaluran Manfaat & Bantuan Sosial"
    _order = "name asc"

    name = fields.Char(
        string="Nama Program Penyaluran",
        required=True,
        index=True,
        help="Contoh: Bantuan Beasiswa Yatim Dhuafa, Paket Pangan Mustahik, Modal Usaha Bergulir",
    )
    code = fields.Char(
        string="Kode Program",
        required=True,
        index=True,
    )
    category = fields.Selection(
        selection=[
            ("social", "Kesejahteraan Sosial & Kemanusiaan"),
            ("health", "Kesehatan & Bantuan Pengobatan"),
            ("education", "Pendidikan & Beasiswa"),
            ("economic", "Ekonomi & Modal Usaha Produktif"),
            ("infrastructure", "Sarana Prasarana & Bedah Rumah"),
            ("emergency", "Bencana Alam & Tanggap Darurat"),
        ],
        string="Kategori Program",
        default="social",
        required=True,
    )
    budget_amount = fields.Monetary(
        string="Alokasi Pagu Anggaran",
        currency_field="currency_id",
        help="Target atau batas maksimal anggaran penyaluran untuk program ini.",
    )
    disbursed_amount = fields.Monetary(
        string="Total Realisasi Penyaluran",
        currency_field="currency_id",
        compute="_compute_disbursed_stats",
        store=True,
    )
    remaining_budget = fields.Monetary(
        string="Sisa Pagu Anggaran",
        currency_field="currency_id",
        compute="_compute_disbursed_stats",
        store=True,
    )
    disbursement_count = fields.Integer(
        string="Jumlah Transaksi Penyaluran",
        compute="_compute_disbursed_stats",
        store=True,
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
    active = fields.Boolean(
        string="Aktif",
        default=True,
    )
    description = fields.Text(
        string="Kriteria Kelayakan & Deskripsi Program",
    )

    if hasattr(models, "Constraint"):
        _code_company_uniq = models.Constraint("unique(code, company_id)", "Kode Program Penyaluran harus unik per lembaga!")
    else:
        _sql_constraints = [
            ("code_company_uniq", "unique(code, company_id)", "Kode Program Penyaluran harus unik per lembaga!"),
        ]

    @api.depends("company_id")
    def _compute_disbursed_stats(self):
        # Mengkalkulasi realisasi dari npo.disbursement.request yang berstatus 'done'
        req_obj = self.env["npo.disbursement.request"]
        for rec in self:
            requests = req_obj.search([
                ("program_id", "=", rec.id),
                ("state", "=", "done"),
            ])
            total_disbursed = sum(requests.mapped("amount"))
            rec.disbursed_amount = total_disbursed
            rec.disbursement_count = len(requests)
            rec.remaining_budget = rec.budget_amount - total_disbursed if rec.budget_amount else 0.0
