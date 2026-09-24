# Copyright 2026 Inisiatif Mandiri Filantropi Indonesia
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).

import re
from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError


def indonesian_terbilang(number):
    """Fungsi konversi angka numerik ke terbilang Bahasa Indonesia resmi."""
    if not number:
        return "Nol Rupiah"

    number = int(round(number))
    if number < 0:
        return "Minus " + indonesian_terbilang(-number)

    units = [
        "", "Satu", "Dua", "Tiga", "Empat", "Lima", "Enam",
        "Tujuh", "Delapan", "Sembilan", "Sepuluh", "Sebelas",
    ]

    def spell(n):
        if n < 12:
            return units[n]
        elif n < 20:
            return spell(n - 10) + " Belas"
        elif n < 100:
            rem = n % 10
            return spell(n // 10) + " Puluh" + (" " + spell(rem) if rem else "")
        elif n < 200:
            rem = n - 100
            return "Seratus" + (" " + spell(rem) if rem else "")
        elif n < 1000:
            rem = n % 100
            return spell(n // 100) + " Ratus" + (" " + spell(rem) if rem else "")
        elif n < 2000:
            rem = n - 1000
            return "Seribu" + (" " + spell(rem) if rem else "")
        elif n < 1000000:
            rem = n % 1000
            return spell(n // 1000) + " Ribu" + (" " + spell(rem) if rem else "")
        elif n < 1000000000:
            rem = n % 1000000
            return spell(n // 1000000) + " Juta" + (" " + spell(rem) if rem else "")
        elif n < 1000000000000:
            rem = n % 1000000000
            return spell(n // 1000000000) + " Miliar" + (" " + spell(rem) if rem else "")
        else:
            rem = n % 1000000000000
            return spell(n // 1000000000000) + " Triliun" + (" " + spell(rem) if rem else "")

    result = spell(number).strip() + " Rupiah"
    return re.sub(r"\s+", " ", result)


class NpoDisbursementRequest(models.Model):
    _name = "npo.disbursement.request"
    _description = "Pengajuan & Penyaluran Manfaat Universal"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "request_date desc, id desc"

    name = fields.Char(
        string="Nomor Pengajuan",
        required=True,
        copy=False,
        readonly=True,
        default="/",
        tracking=True,
    )
    partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Penerima Manfaat",
        required=True,
        tracking=True,
        index=True,
    )
    partner_nik = fields.Char(
        string="NIK KTP Penerima",
        related="partner_id.nik",
        store=True,
        readonly=True,
    )
    partner_kk = fields.Char(
        string="No. KK Penerima",
        related="partner_id.kk_number",
        store=True,
        readonly=True,
    )
    partner_phone = fields.Char(
        string="No. Telepon / WA",
        related="partner_id.phone",
        readonly=True,
    )
    partner_address = fields.Text(
        string="Alamat Lengkap",
        related="partner_id.full_administrative_address",
        readonly=True,
    )
    assessment_id = fields.Many2one(
        comodel_name="npo.assessment",
        string="Dasar Asesmen Kemiskinan",
        domain="[('partner_id', '=', partner_id), ('state', '=', 'approved')]",
        tracking=True,
        help="Survei kelayakan / kemiskinan yang telah disetujui komite untuk penerima manfaat ini.",
    )
    assessment_score = fields.Float(
        string="Skor Kerentanan Asesmen",
        related="assessment_id.total_score",
        readonly=True,
    )
    assessment_decile = fields.Selection(
        string="Klasifikasi Desil",
        related="assessment_id.decile_classification",
        readonly=True,
    )
    program_id = fields.Many2one(
        comodel_name="npo.disbursement.program",
        string="Program Penyaluran",
        required=True,
        tracking=True,
    )
    request_date = fields.Date(
        string="Tanggal Pengajuan",
        default=fields.Date.context_today,
        required=True,
        tracking=True,
    )
    disbursement_type = fields.Selection(
        selection=[
            ("cash", "Uang Tunai"),
            ("transfer", "Transfer Rekening Bank"),
            ("goods", "Barang / Sembako Natura"),
            ("service", "Jasa / Layanan Medis / Pendidikan"),
        ],
        string="Bentuk Penyaluran",
        default="cash",
        required=True,
        tracking=True,
    )
    currency_id = fields.Many2one(
        comodel_name="res.currency",
        string="Mata Uang",
        default=lambda self: self.env.company.currency_id,
        required=True,
    )
    amount = fields.Monetary(
        string="Nominal Bantuan / Penyaluran",
        currency_field="currency_id",
        required=True,
        tracking=True,
    )
    amount_in_words = fields.Char(
        string="Terbilang",
        compute="_compute_amount_in_words",
        store=True,
    )

    # -------------------------------------------------------------------------
    # RINCIAN BARANG (UNTUK BANTUAN NATURA / SEMBAKO)
    # -------------------------------------------------------------------------
    line_ids = fields.One2many(
        comodel_name="npo.disbursement.request.line",
        inverse_name="request_id",
        string="Rincian Komoditas / Barang",
        copy=True,
    )

    # -------------------------------------------------------------------------
    # INFORMASI REKENING BANK PENERIMA (TRANSFER)
    # -------------------------------------------------------------------------
    bank_name = fields.Char(
        string="Nama Bank",
    )
    bank_account_number = fields.Char(
        string="Nomor Rekening",
    )
    bank_account_holder = fields.Char(
        string="Nama Pemilik Rekening",
    )

    # -------------------------------------------------------------------------
    # WORKFLOW & AUDIT APPROVAL
    # -------------------------------------------------------------------------
    state = fields.Selection(
        selection=[
            ("draft", "Draft Pengajuan"),
            ("survey_verified", "Verifikasi Lapangan"),
            ("committee_approved", "Approval Komite / Pimpinan"),
            ("ready_to_pay", "Siap Salur (Ready to Pay)"),
            ("done", "Tersalurkan (Selesai)"),
            ("cancelled", "Dibatalkan / Ditolak"),
        ],
        string="Status",
        default="draft",
        tracking=True,
        index=True,
    )

    # Verifikasi Lapangan
    verified_by = fields.Many2one(
        comodel_name="res.users",
        string="Diverifikasi Oleh",
        readonly=True,
        tracking=True,
    )
    verified_date = fields.Datetime(
        string="Waktu Verifikasi",
        readonly=True,
    )
    verification_notes = fields.Text(
        string="Catatan Hasil Verifikasi Lapangan",
    )

    # Approval Komite / Pimpinan
    approved_by = fields.Many2one(
        comodel_name="res.users",
        string="Disetujui Oleh (Komite/Pimpinan)",
        readonly=True,
        tracking=True,
    )
    approved_date = fields.Datetime(
        string="Waktu Persetujuan",
        readonly=True,
    )
    committee_notes = fields.Text(
        string="Catatan Sidang Persetujuan Komite",
    )

    # Realisasi Penyaluran & Legalitas
    disbursed_by = fields.Many2one(
        comodel_name="res.users",
        string="Disalurkan Oleh (Petugas)",
        readonly=True,
        tracking=True,
    )
    disbursement_date = fields.Date(
        string="Tanggal Realisasi Serah Terima",
        tracking=True,
    )
    bast_number = fields.Char(
        string="Nomor BAST Resmi",
        readonly=True,
        copy=False,
    )
    receipt_number = fields.Char(
        string="Nomor Kuitansi Resmi",
        readonly=True,
        copy=False,
    )
    witness_name = fields.Char(
        string="Nama Saksi Penyerahan",
        help="Nama Ketua RT/RW, Kepala Desa, atau tokoh lingkungan setempat.",
    )
    witness_role = fields.Char(
        string="Jabatan Saksi",
        default="Ketua RT / Tokoh Masyarakat Setempat",
    )
    payment_proof = fields.Binary(
        string="Bukti Serah Terima / Transfer",
        attachment=True,
    )
    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Lembaga / Perusahaan",
        default=lambda self: self.env.company,
        required=True,
    )

    # -------------------------------------------------------------------------
    # COMPUTED FIELDS & ONCHANGE
    # -------------------------------------------------------------------------
    @api.depends("amount")
    def _compute_amount_in_words(self):
        for rec in self:
            rec.amount_in_words = indonesian_terbilang(rec.amount)

    @api.onchange("assessment_id")
    def _onchange_assessment_id(self):
        if self.assessment_id:
            if self.assessment_id.recommended_amount:
                self.amount = self.assessment_id.recommended_amount
            if self.assessment_id.recommended_aid_type in ("cash", "transfer", "goods"):
                self.disbursement_type = self.assessment_id.recommended_aid_type

    @api.onchange("line_ids")
    def _onchange_line_ids(self):
        # Jika tipe bantuan berupa barang, kalkulasi total harga dari rincian barang
        if self.disbursement_type == "goods" and self.line_ids:
            self.amount = sum(self.line_ids.mapped("subtotal"))

    # -------------------------------------------------------------------------
    # ACTIONS & WORKFLOW TRANSITIONS
    # -------------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name", "/") == "/":
                vals["name"] = self.env["ir.sequence"].next_by_code("npo.disbursement.request.sequence") or "/"
        return super().create(vals_list)

    def action_verify(self):
        self.ensure_one()
        if self.state != "draft":
            raise UserError(_("Verifikasi hanya dapat dilakukan pada status Draft Pengajuan."))
        self.write({
            "state": "survey_verified",
            "verified_by": self.env.user.id,
            "verified_date": fields.Datetime.now(),
        })

    def action_approve(self):
        self.ensure_one()
        if self.state != "survey_verified":
            raise UserError(_("Persetujuan Komite hanya dapat dilakukan setelah dokumen terverifikasi."))
        self.write({
            "state": "committee_approved",
            "approved_by": self.env.user.id,
            "approved_date": fields.Datetime.now(),
        })

    def action_ready_to_pay(self):
        self.ensure_one()
        if self.state != "committee_approved":
            raise UserError(_("Status Siap Salur hanya dapat disiapkan setelah mendapat persetujuan komite."))
        self.state = "ready_to_pay"

    def action_disburse(self):
        self.ensure_one()
        if self.state != "ready_to_pay":
            raise UserError(_("Penyaluran hanya dapat dieksekusi jika status Siap Salur (Ready to Pay)."))

        # Generate Nomor BAST & Nomor Kuitansi jika belum ada
        updates = {
            "state": "done",
            "disbursed_by": self.env.user.id,
            "disbursement_date": fields.Date.context_today(self),
        }
        if not self.bast_number:
            updates["bast_number"] = self.env["ir.sequence"].next_by_code("npo.disbursement.bast.sequence") or "BAST/TEMP"
        if not self.receipt_number:
            updates["receipt_number"] = self.env["ir.sequence"].next_by_code("npo.disbursement.receipt.sequence") or "KW/TEMP"

        self.write(updates)
        return True

    def action_cancel(self):
        self.ensure_one()
        self.state = "cancelled"

    def action_reset_draft(self):
        self.ensure_one()
        self.state = "draft"

    def action_print_bast(self):
        self.ensure_one()
        return self.env.ref("npo_disbursement_base.action_report_bast").report_action(self)

    def action_print_receipt(self):
        self.ensure_one()
        return self.env.ref("npo_disbursement_base.action_report_receipt").report_action(self)


class NpoDisbursementRequestLine(models.Model):
    _name = "npo.disbursement.request.line"
    _description = "Rincian Barang Penyaluran Manfaat"
    _order = "id asc"

    request_id = fields.Many2one(
        comodel_name="npo.disbursement.request",
        string="Pengajuan Penyaluran",
        required=True,
        ondelete="cascade",
        index=True,
    )
    name = fields.Char(
        string="Nama Komoditas / Barang",
        required=True,
        help="Contoh: Beras Premium 5 Kg, Minyak Goreng 2 Liter, Paket Alat Tulis",
    )
    quantity = fields.Float(
        string="Jumlah",
        default=1.0,
        required=True,
    )
    uom = fields.Char(
        string="Satuan",
        default="Paket",
        required=True,
    )
    currency_id = fields.Many2one(
        comodel_name="res.currency",
        related="request_id.currency_id",
        readonly=True,
    )
    unit_price = fields.Monetary(
        string="Harga Satuan",
        currency_field="currency_id",
        required=True,
    )
    subtotal = fields.Monetary(
        string="Subtotal",
        currency_field="currency_id",
        compute="_compute_subtotal",
        store=True,
    )

    @api.depends("quantity", "unit_price")
    def _compute_subtotal(self):
        for rec in self:
            rec.subtotal = rec.quantity * rec.unit_price


class NpoDisbursement(models.Model):
    _name = "npo.disbursement"
    _inherit = "npo.disbursement.request"
    _description = "Transaksi Penyaluran Manfaat NPO"


class NpoDisbursementLine(models.Model):
    _name = "npo.disbursement.line"
    _inherit = "npo.disbursement.request.line"
    _description = "Baris Rincian Penyaluran Manfaat NPO"
