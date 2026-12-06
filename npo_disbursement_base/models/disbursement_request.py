# Copyright 2026 Inisiatif Mandiri Filantropi Indonesia
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).

import re
from odoo import _, api, fields, models
from odoo.exceptions import AccessError, UserError, ValidationError


def indonesian_terbilang(number):
    """Fungsi konversi angka numerik ke terbilang Bahasa Indonesia resmi."""
    number = int(round(number or 0))
    if number == 0:
        return "Nol Rupiah"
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
        copy=False,
        tracking=True,
        index=True,
    )

    # Verifikasi Lapangan
    verified_by = fields.Many2one(
        comodel_name="res.users",
        string="Diverifikasi Oleh",
        readonly=True,
        copy=False,
        tracking=True,
    )
    verified_date = fields.Datetime(
        string="Waktu Verifikasi",
        readonly=True,
        copy=False,
    )
    verification_notes = fields.Text(
        string="Catatan Hasil Verifikasi Lapangan",
    )

    # Approval Komite / Pimpinan
    approved_by = fields.Many2one(
        comodel_name="res.users",
        string="Disetujui Oleh (Komite/Pimpinan)",
        readonly=True,
        copy=False,
        tracking=True,
    )
    approved_date = fields.Datetime(
        string="Waktu Persetujuan",
        readonly=True,
        copy=False,
    )
    committee_notes = fields.Text(
        string="Catatan Sidang Persetujuan Komite",
    )

    # Realisasi Penyaluran & Legalitas
    disbursed_by = fields.Many2one(
        comodel_name="res.users",
        string="Disalurkan Oleh (Petugas)",
        readonly=True,
        copy=False,
        tracking=True,
    )
    disbursement_date = fields.Date(
        string="Tanggal Realisasi Serah Terima",
        copy=False,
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
    # COMPUTED FIELDS, VALIDASI & ONCHANGE
    # -------------------------------------------------------------------------
    @api.constrains("amount")
    def _check_amount(self):
        for rec in self:
            if rec.amount < 0:
                raise ValidationError(_("Nominal bantuan / penyaluran tidak boleh bernilai negatif."))

    @api.constrains("assessment_id", "partner_id")
    def _check_assessment_partner(self):
        for rec in self:
            if rec.assessment_id:
                if rec.assessment_id.partner_id != rec.partner_id:
                    raise ValidationError(
                        _("Dokumen asesmen '%(asm)s' terdaftar untuk '%(asm_partner)s', bukan '%(partner)s'.")
                        % {
                            "asm": rec.assessment_id.name,
                            "asm_partner": rec.assessment_id.partner_id.name,
                            "partner": rec.partner_id.name,
                        }
                    )
                if rec.assessment_id.state != "approved":
                    raise ValidationError(
                        _("Dasar asesmen '%s' harus berstatus Disetujui Komite sebelum ditautkan ke penyaluran.")
                        % rec.assessment_id.name
                    )

    def _validate_transfer_bank_info(self):
        for rec in self:
            if rec.disbursement_type == "transfer" and not (
                rec.bank_name and rec.bank_account_number and rec.bank_account_holder
            ):
                raise ValidationError(
                    _(
                        "Untuk penyaluran melalui Transfer Bank, harap lengkapi Nama Bank, Nomor Rekening, "
                        "dan Nama Pemilik Rekening terlebih dahulu."
                    )
                )

    def _sync_goods_amount(self):
        """Menyelaraskan nominal bantuan dengan total subtotal rincian barang untuk tipe natura/barang."""
        for rec in self:
            if rec.disbursement_type == "goods" and rec.line_ids:
                total = sum(rec.line_ids.mapped("subtotal"))
                if rec.amount != total:
                    rec.amount = total

    @api.depends("amount")
    def _compute_amount_in_words(self):
        for rec in self:
            rec.amount_in_words = indonesian_terbilang(rec.amount)

    @api.onchange("assessment_id")
    def _onchange_assessment_id(self):
        if self.assessment_id:
            if not self.partner_id:
                self.partner_id = self.assessment_id.partner_id
            if self.assessment_id.recommended_amount:
                self.amount = self.assessment_id.recommended_amount
            aid_type_map = {
                "cash": "cash",
                "goods": "goods",
                "health": "service",
                "education": "service",
            }
            mapped_type = aid_type_map.get(self.assessment_id.recommended_aid_type)
            if mapped_type:
                self.disbursement_type = mapped_type

    @api.onchange("line_ids", "disbursement_type")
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
        records = super().create(vals_list)
        records._sync_goods_amount()
        return records

    def write(self, vals):
        res = super().write(vals)
        if "line_ids" in vals or "disbursement_type" in vals:
            self._sync_goods_amount()
        return res

    def unlink(self):
        for rec in self:
            if rec.state not in ("draft", "cancelled"):
                raise UserError(
                    _("Permohonan penyaluran '%s' tidak dapat dihapus kecuali pada status Draft atau Dibatalkan.")
                    % rec.name
                )
        return super().unlink()

    def action_verify(self):
        self.ensure_one()
        if self.state != "draft":
            raise UserError(_("Verifikasi hanya dapat dilakukan pada status Draft Pengajuan."))
        if self.amount <= 0:
            raise ValidationError(_("Nominal bantuan / penyaluran harus lebih besar dari 0 sebelum diverifikasi."))
        if self.disbursement_type == "goods" and not self.line_ids:
            raise ValidationError(
                _("Untuk bentuk penyaluran Barang / Sembako Natura, harap isi minimal satu rincian komoditas barang.")
            )
        self.write({
            "state": "survey_verified",
            "verified_by": self.env.user.id,
            "verified_date": fields.Datetime.now(),
        })

    def action_approve(self):
        self.ensure_one()
        if not self.env.user.has_group("npo_partner_id.group_npo_manager"):
            raise AccessError(_("Hanya Manajer / Administrator NPO yang berwenang memberikan persetujuan komite."))
        if self.state != "survey_verified":
            raise UserError(_("Persetujuan Komite hanya dapat dilakukan setelah dokumen terverifikasi."))
        if self.amount <= 0:
            raise ValidationError(_("Nominal bantuan / penyaluran harus lebih besar dari 0."))
        self.write({
            "state": "committee_approved",
            "approved_by": self.env.user.id,
            "approved_date": fields.Datetime.now(),
        })

    def action_ready_to_pay(self):
        self.ensure_one()
        if not self.env.user.has_group("npo_partner_id.group_npo_user"):
            raise AccessError(_("Anda tidak memiliki hak akses untuk menyiapkan penyaluran."))
        if self.state != "committee_approved":
            raise UserError(_("Status Siap Salur hanya dapat disiapkan setelah mendapat persetujuan komite."))
        self._validate_transfer_bank_info()
        self.state = "ready_to_pay"

    def action_disburse(self):
        self.ensure_one()
        if not self.env.user.has_group("npo_partner_id.group_npo_user"):
            raise AccessError(_("Anda tidak memiliki hak akses untuk mengeksekusi penyaluran."))
        if self.state != "ready_to_pay":
            raise UserError(_("Penyaluran hanya dapat dieksekusi jika status Siap Salur (Ready to Pay)."))
        if self.amount <= 0:
            raise ValidationError(_("Nominal penyaluran harus lebih besar dari 0."))
        self._validate_transfer_bank_info()

        # Generate Nomor BAST & Nomor Kuitansi jika belum ada
        updates = {
            "state": "done",
            "disbursed_by": self.env.user.id,
            "disbursement_date": self.disbursement_date or fields.Date.context_today(self),
        }
        if not self.bast_number:
            updates["bast_number"] = self.env["ir.sequence"].next_by_code("npo.disbursement.bast.sequence") or "BAST/TEMP"
        if not self.receipt_number:
            updates["receipt_number"] = self.env["ir.sequence"].next_by_code("npo.disbursement.receipt.sequence") or "KW/TEMP"

        self.write(updates)
        return True

    def action_cancel(self):
        self.ensure_one()
        if self.state in ("done", "cancelled"):
            raise UserError(_("Penyaluran yang sudah selesai atau dibatalkan tidak dapat dibatalkan lagi."))
        self.state = "cancelled"

    def action_reset_draft(self):
        self.ensure_one()
        if self.state != "cancelled":
            raise UserError(_("Reset ke Draft hanya dapat dilakukan dari status Dibatalkan / Ditolak."))
        self.write({
            "state": "draft",
            "verified_by": False,
            "verified_date": False,
            "approved_by": False,
            "approved_date": False,
        })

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

    @api.constrains("quantity", "unit_price")
    def _check_positive_values(self):
        for rec in self:
            if rec.quantity <= 0:
                raise ValidationError(_("Jumlah komoditas / barang harus lebih besar dari 0."))
            if rec.unit_price < 0:
                raise ValidationError(_("Harga satuan barang tidak boleh bernilai negatif."))

    @api.model_create_multi
    def create(self, vals_list):
        request_ids = {vals.get("request_id") for vals in vals_list if vals.get("request_id")}
        if request_ids:
            request_model = self._fields["request_id"].comodel_name
            locked = self.env[request_model].browse(list(request_ids)).filtered(
                lambda r: r.state in ("done", "cancelled")
            )
            if locked:
                raise UserError(
                    _("Tidak dapat menambahkan rincian barang pada penyaluran yang sudah selesai/dibatalkan (%s).")
                    % ", ".join(locked.mapped("name"))
                )
        lines = super().create(vals_list)
        lines.mapped("request_id")._sync_goods_amount()
        return lines

    def write(self, vals):
        requests = self.mapped("request_id")
        if vals.get("request_id"):
            request_model = self._fields["request_id"].comodel_name
            requests |= self.env[request_model].browse(vals["request_id"])
        locked = requests.filtered(lambda r: r.state in ("done", "cancelled"))
        if locked:
            raise UserError(
                _("Tidak dapat mengubah rincian barang pada penyaluran yang sudah selesai/dibatalkan (%s).")
                % ", ".join(locked.mapped("name"))
            )
        res = super().write(vals)
        self.mapped("request_id")._sync_goods_amount()
        return res

    def unlink(self):
        requests = self.mapped("request_id")
        locked = requests.filtered(lambda r: r.state in ("done", "cancelled"))
        if locked:
            raise UserError(
                _("Tidak dapat menghapus rincian barang pada penyaluran yang sudah selesai/dibatalkan (%s).")
                % ", ".join(locked.mapped("name"))
            )
        res = super().unlink()
        requests._sync_goods_amount()
        return res

    @api.depends("quantity", "unit_price")
    def _compute_subtotal(self):
        for rec in self:
            rec.subtotal = rec.quantity * rec.unit_price


class NpoDisbursement(models.Model):
    _name = "npo.disbursement"
    _inherit = "npo.disbursement.request"
    _description = "Transaksi Penyaluran Manfaat NPO"

    line_ids = fields.One2many(
        comodel_name="npo.disbursement.line",
        inverse_name="request_id",
        string="Rincian Komoditas / Barang",
        copy=True,
    )


class NpoDisbursementLine(models.Model):
    _name = "npo.disbursement.line"
    _inherit = "npo.disbursement.request.line"
    _description = "Baris Rincian Penyaluran Manfaat NPO"

    request_id = fields.Many2one(
        comodel_name="npo.disbursement",
        string="Pengajuan Penyaluran",
        required=True,
        ondelete="cascade",
        index=True,
    )
