# Copyright 2026 Inisiatif Mandiri Filantropi Indonesia
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).

from odoo import _, api, fields, models
from odoo.exceptions import AccessError, UserError, ValidationError


class NpoAssessment(models.Model):
    _name = "npo.assessment"
    _description = "Asesmen & Survei Kemiskinan / Kelayakan Universal"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "survey_date desc, id desc"

    name = fields.Char(
        string="Nomor Dokumen",
        required=True,
        copy=False,
        readonly=True,
        default="/",
        tracking=True,
    )
    partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Calon Penerima Manfaat",
        required=True,
        tracking=True,
        index=True,
    )
    partner_nik = fields.Char(
        string="NIK KTP",
        related="partner_id.nik",
        store=True,
        readonly=True,
    )
    partner_kk = fields.Char(
        string="Nomor KK",
        related="partner_id.kk_number",
        store=True,
        readonly=True,
    )
    partner_phone = fields.Char(
        string="No. Telepon / WhatsApp",
        related="partner_id.phone",
        readonly=True,
    )
    partner_address = fields.Text(
        string="Alamat KTP",
        related="partner_id.full_administrative_address",
        readonly=True,
    )
    survey_date = fields.Date(
        string="Tanggal Survei Lapangan",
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
    verifier_id = fields.Many2one(
        comodel_name="res.users",
        string="Diverifikasi Oleh",
        readonly=True,
        copy=False,
        tracking=True,
    )
    verification_date = fields.Date(
        string="Tanggal Verifikasi",
        readonly=True,
        copy=False,
    )
    approver_id = fields.Many2one(
        comodel_name="res.users",
        string="Disetujui Oleh (Komite)",
        readonly=True,
        copy=False,
        tracking=True,
    )
    approval_date = fields.Date(
        string="Tanggal Persetujuan",
        readonly=True,
        copy=False,
    )
    survey_type = fields.Selection(
        selection=[
            ("initial", "Asesmen Awal (Pendaftaran Baru)"),
            ("periodic", "Asesmen Ulang / Monitoring Berkala"),
            ("emergency", "Asesmen Cepat Tanggap Darurat / Bencana"),
        ],
        string="Jenis Asesmen",
        default="initial",
        required=True,
        tracking=True,
    )
    state = fields.Selection(
        selection=[
            ("draft", "Draft Rencana"),
            ("in_progress", "Sedang Disurvei"),
            ("submitted", "Menunggu Review"),
            ("verified", "Terverifikasi"),
            ("approved", "Disetujui Komite"),
            ("rejected", "Ditolak / Tidak Layak"),
            ("cancel", "Dibatalkan"),
        ],
        string="Status",
        default="draft",
        copy=False,
        tracking=True,
        index=True,
    )

    # -------------------------------------------------------------------------
    # GEOLOKASI & LOKASI SURVEI
    # -------------------------------------------------------------------------
    address_surveyed = fields.Text(
        string="Alamat Lokasi Survei",
        help="Alamat fisik tempat survei berlangsung jika berbeda dari alamat KTP.",
    )
    latitude = fields.Float(
        string="Latitude (GPS)",
        digits=(10, 7),
    )
    longitude = fields.Float(
        string="Longitude (GPS)",
        digits=(10, 7),
    )
    google_maps_url = fields.Char(
        string="Tautan Peta Lokasi",
        compute="_compute_google_maps_url",
    )

    # -------------------------------------------------------------------------
    # SKORING & DESIL KEMISKINAN
    # -------------------------------------------------------------------------
    line_ids = fields.One2many(
        comodel_name="npo.assessment.line",
        inverse_name="assessment_id",
        string="Rincian Parameter Asesmen",
        copy=True,
    )
    total_score = fields.Float(
        string="Skor Kerentanan Akhir (0-100)",
        compute="_compute_scores",
        store=True,
        tracking=True,
        help="Indeks Kerentanan Kemiskinan Terbobot. 100 = Sangat Miskin/Ekstrem, 0 = Sangat Mampu.",
    )
    decile_score = fields.Integer(
        string="Desil Kemiskinan (1-10)",
        compute="_compute_scores",
        store=True,
        tracking=True,
        help="Standar Desil 1 s.d. 10 mengacu pada data P3KE / DTKS Kemensos.",
    )
    decile_classification = fields.Selection(
        selection=[
            ("desil_1", "Desil 1: Sangat Miskin (Kemiskinan Ekstrem)"),
            ("desil_2", "Desil 2: Miskin"),
            ("desil_3", "Desil 3: Hampir Miskin / Rentan"),
            ("desil_4_plus", "Desil > 4: Mampu / Tidak Layak Bantuan Reguler"),
        ],
        string="Klasifikasi Kelayakan",
        compute="_compute_scores",
        store=True,
        tracking=True,
    )
    recommendation = fields.Selection(
        selection=[
            ("priority", "Prioritas Utama (Sangat Layak & Mendesak)"),
            ("regular", "Layak Bantuan Reguler"),
            ("conditional", "Layak Bantuan Bersyarat / Insidental"),
            ("not_eligible", "Tidak Layak / Tidak Direkomendasikan"),
        ],
        string="Rekomendasi Kelayakan Sistem",
        compute="_compute_scores",
        store=True,
        tracking=True,
    )

    # -------------------------------------------------------------------------
    # DOKUMEN PENDUKUNG & FOTO LAPANGAN
    # -------------------------------------------------------------------------
    has_sktm = fields.Boolean(
        string="Memiliki SKTM?",
        help="Surat Keterangan Tidak Mampu dari Kelurahan / Desa setempat.",
    )
    sktm_number = fields.Char(
        string="Nomor SKTM",
    )
    sktm_date = fields.Date(
        string="Tanggal Terbit SKTM",
    )
    has_medical_certificate = fields.Boolean(
        string="Memiliki Surat Keterangan Medis?",
        help="Untuk calon penerima manfaat program bantuan kesehatan / pengobatan.",
    )
    medical_diagnosis = fields.Char(
        string="Diagnosa Medis / Kondisi Sakit",
    )
    attachment_ids = fields.Many2many(
        comodel_name="ir.attachment",
        relation="npo_assessment_ir_attachment_rel",
        column1="assessment_id",
        column2="attachment_id",
        string="Dokumen / Berkas Lampiran",
    )
    photo_ids = fields.One2many(
        comodel_name="npo.assessment.photo",
        inverse_name="assessment_id",
        string="Dokumentasi Foto Survei Lapangan",
    )

    # -------------------------------------------------------------------------
    # REKOMENDASI BANTUAN & CATATAN
    # -------------------------------------------------------------------------
    recommended_aid_type = fields.Selection(
        selection=[
            ("cash", "Bantuan Uang Tunai (Biaya Hidup)"),
            ("goods", "Bantuan Logistik / Sembako Natura"),
            ("health", "Bantuan Medis / Pelayanan Kesehatan"),
            ("education", "Beasiswa Pendidikan / Sekolah"),
            ("economic", "Bantuan Modal Usaha Produktif"),
            ("shelter", "Bantuan Renovasi Rumah / Tempat Tinggal"),
        ],
        string="Rekomendasi Bentuk Bantuan",
        tracking=True,
    )
    currency_id = fields.Many2one(
        comodel_name="res.currency",
        string="Mata Uang",
        default=lambda self: self.env.company.currency_id,
    )
    recommended_amount = fields.Monetary(
        string="Rekomendasi Plafon Anggaran",
        currency_field="currency_id",
    )
    surveyor_notes = fields.Html(
        string="Catatan & Observasi Surveyor Lapangan",
    )
    reviewer_notes = fields.Html(
        string="Catatan Reviewer / Komite Penyaluran",
    )
    company_id = fields.Many2one(
        comodel_name="res.company",
        string="Lembaga / Perusahaan",
        default=lambda self: self.env.company,
        required=True,
    )

    # -------------------------------------------------------------------------
    # COMPUTED FIELDS, VALIDASI & SCORING AUTOMATION
    # -------------------------------------------------------------------------
    @api.constrains("latitude", "longitude")
    def _check_coordinates(self):
        for rec in self:
            if not (-90.0 <= rec.latitude <= 90.0):
                raise ValidationError(_("Latitude GPS harus berada di antara -90 dan 90 derajat."))
            if not (-180.0 <= rec.longitude <= 180.0):
                raise ValidationError(_("Longitude GPS harus berada di antara -180 dan 180 derajat."))

    @api.constrains("recommended_amount")
    def _check_recommended_amount(self):
        for rec in self:
            if rec.recommended_amount < 0:
                raise ValidationError(_("Rekomendasi plafon anggaran tidak boleh bernilai negatif."))

    @api.depends("latitude", "longitude")
    def _compute_google_maps_url(self):
        for rec in self:
            if rec.latitude or rec.longitude:
                rec.google_maps_url = f"https://www.google.com/maps?q={rec.latitude},{rec.longitude}"
            else:
                rec.google_maps_url = False

    @api.depends(
        "line_ids",
        "line_ids.option_id",
        "line_ids.score",
        "line_ids.category_id.weight",
        "line_ids.criterion_id.weight",
    )
    def _compute_scores(self):
        for rec in self:
            answered_lines = rec.line_ids.filtered(lambda l: l.option_id)
            if not answered_lines:
                rec.total_score = 0.0
                rec.decile_score = 10
                rec.decile_classification = "desil_4_plus"
                rec.recommendation = "not_eligible"
                continue

            category_totals = {}
            for line in answered_lines:
                cat = line.category_id
                if not cat:
                    continue
                crit_weight = line.criterion_id.weight or 1.0
                if cat.id not in category_totals:
                    category_totals[cat.id] = {
                        "weight": cat.weight,
                        "weighted_sum": 0.0,
                        "weight_sum": 0.0,
                    }
                category_totals[cat.id]["weighted_sum"] += line.score * crit_weight
                category_totals[cat.id]["weight_sum"] += crit_weight

            total_weighted_score = 0.0
            total_weights_applied = 0.0

            for data in category_totals.values():
                if data["weight_sum"] > 0:
                    avg_cat_score = data["weighted_sum"] / data["weight_sum"]
                    weight = data["weight"]
                    total_weighted_score += avg_cat_score * (weight / 100.0)
                    total_weights_applied += weight

            if total_weights_applied > 0:
                final_score = total_weighted_score / (total_weights_applied / 100.0)
            else:
                final_score = 0.0

            rec.total_score = round(final_score, 2)

            if rec.total_score >= 80.0:
                rec.decile_score = 1
                rec.decile_classification = "desil_1"
                rec.recommendation = "priority"
            elif rec.total_score >= 60.0:
                rec.decile_score = 2
                rec.decile_classification = "desil_2"
                rec.recommendation = "regular"
            elif rec.total_score >= 40.0:
                rec.decile_score = 3
                rec.decile_classification = "desil_3"
                rec.recommendation = "conditional"
            else:
                decile = max(4, min(10, 10 - int(rec.total_score * 7 / 40.0)))
                rec.decile_score = decile
                rec.decile_classification = "desil_4_plus"
                rec.recommendation = "not_eligible"

    # -------------------------------------------------------------------------
    # ORM OVERRIDES & ACTIONS
    # -------------------------------------------------------------------------
    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name", "/") == "/":
                vals["name"] = self.env["ir.sequence"].next_by_code("npo.assessment.sequence") or "/"
        return super().create(vals_list)

    def unlink(self):
        for rec in self:
            if rec.state not in ("draft", "cancel"):
                raise UserError(
                    _("Dokumen asesmen '%s' tidak dapat dihapus kecuali pada status Draft Rencana atau Dibatalkan.")
                    % rec.name
                )
        return super().unlink()

    def action_populate_criteria(self):
        """Otomatis memuat seluruh indikator parameter aktif ke dalam tabel asesmen tanpa mengisi jawaban awal."""
        self.ensure_one()
        if self.state not in ("draft", "in_progress"):
            raise UserError(_("Indikator parameter hanya dapat dimuat pada status Draft atau Sedang Disurvei."))

        existing_criterion_ids = self.line_ids.mapped("criterion_id.id")
        criteria = self.env["npo.assessment.criterion"].search([
            ("active", "=", True),
            ("category_id.active", "=", True),
            ("id", "not in", existing_criterion_ids),
        ], order="category_id asc, sequence asc")

        new_lines = [
            (0, 0, {
                "category_id": crit.category_id.id,
                "criterion_id": crit.id,
                "option_id": False,
            })
            for crit in criteria
        ]

        if new_lines:
            self.write({"line_ids": new_lines})
        return True

    def action_start_survey(self):
        self.ensure_one()
        if self.state != "draft":
            raise UserError(_("Survei hanya dapat dimulai dari status Draft Rencana."))
        if not self.line_ids:
            self.action_populate_criteria()
        self.state = "in_progress"

    def action_submit(self):
        self.ensure_one()
        if self.state != "in_progress":
            raise UserError(_("Pengajuan hasil survei hanya dapat dilakukan pada status Sedang Disurvei."))
        if not self.line_ids:
            raise ValidationError(_("Harap muat dan isi minimal satu parameter asesmen sebelum mengajukan hasil survei."))
        unanswered = self.line_ids.filtered(lambda l: not l.option_id)
        if unanswered:
            raise ValidationError(
                _("Masih terdapat %d parameter yang belum diisi pilihan nilainya! Harap lengkapi semua indikator.")
                % len(unanswered)
            )
        self.state = "submitted"

    def action_verify(self):
        self.ensure_one()
        if not self.env.user.has_group("npo_partner_id.group_npo_surveyor"):
            raise AccessError(_("Hanya Surveyor / Petugas Lapangan atau Manajer NPO yang berwenang melakukan verifikasi."))
        if self.state != "submitted":
            raise UserError(_("Verifikasi lapangan hanya dapat dilakukan pada dokumen berstatus Menunggu Review."))
        self.write({
            "state": "verified",
            "verifier_id": self.env.user.id,
            "verification_date": fields.Date.context_today(self),
        })

    def action_approve(self):
        self.ensure_one()
        if not self.env.user.has_group("npo_partner_id.group_npo_manager"):
            raise AccessError(_("Hanya Manajer / Administrator NPO yang berwenang menyetujui hasil asesmen."))
        if self.state != "verified":
            raise UserError(_("Persetujuan komite hanya dapat dilakukan pada dokumen yang sudah Terverifikasi."))
        self.write({
            "state": "approved",
            "approver_id": self.env.user.id,
            "approval_date": fields.Date.context_today(self),
        })
        if not self.partner_id.is_npo_beneficiary:
            self.partner_id.is_npo_beneficiary = True

    def action_reject(self):
        self.ensure_one()
        if not self.env.user.has_group("npo_partner_id.group_npo_manager"):
            raise AccessError(_("Hanya Manajer / Administrator NPO yang berwenang menolak hasil asesmen."))
        if self.state not in ("submitted", "verified"):
            raise UserError(_("Penolakan hanya dapat dilakukan pada status Menunggu Review atau Terverifikasi."))
        self.state = "rejected"

    def action_cancel(self):
        self.ensure_one()
        if self.state not in ("draft", "in_progress"):
            raise UserError(_("Pembatalan hanya dapat dilakukan pada status Draft Rencana atau Sedang Disurvei."))
        self.state = "cancel"

    def action_reset_draft(self):
        self.ensure_one()
        if self.state not in ("rejected", "cancel"):
            raise UserError(_("Reset ke Draft hanya dapat dilakukan dari status Ditolak atau Dibatalkan."))
        self.write({
            "state": "draft",
            "verifier_id": False,
            "verification_date": False,
            "approver_id": False,
            "approval_date": False,
        })


class NpoAssessmentLine(models.Model):
    _name = "npo.assessment.line"
    _description = "Baris Parameter Penilaian Asesmen"
    _order = "category_id asc, id asc"

    assessment_id = fields.Many2one(
        comodel_name="npo.assessment",
        string="Dokumen Asesmen",
        required=True,
        ondelete="cascade",
        index=True,
    )
    category_id = fields.Many2one(
        comodel_name="npo.assessment.category",
        string="Kategori",
        required=True,
        index=True,
    )
    criterion_id = fields.Many2one(
        comodel_name="npo.assessment.criterion",
        string="Parameter Penilaian",
        required=True,
        domain="[('category_id', '=', category_id)]",
    )
    option_id = fields.Many2one(
        comodel_name="npo.assessment.criterion.option",
        string="Kondisi Teramati / Pilihan",
        domain="[('criterion_id', '=', criterion_id)]",
    )
    score = fields.Float(
        string="Skor Parameter (0-100)",
        compute="_compute_score",
        store=True,
    )
    weight = fields.Float(
        string="Bobot Kategori (%)",
        related="category_id.weight",
        store=True,
    )
    notes = fields.Char(
        string="Catatan Lapangan",
    )

    if hasattr(models, "Constraint"):
        _assessment_criterion_uniq = models.Constraint(
            "unique(assessment_id, criterion_id)",
            "Setiap indikator kriteria hanya boleh dinilai satu kali per dokumen asesmen!",
        )
    else:
        _sql_constraints = [
            (
                "assessment_criterion_uniq",
                "unique(assessment_id, criterion_id)",
                "Setiap indikator kriteria hanya boleh dinilai satu kali per dokumen asesmen!",
            ),
        ]

    @api.constrains("category_id", "criterion_id", "option_id")
    def _check_criterion_consistency(self):
        for rec in self:
            if rec.criterion_id and rec.category_id and rec.criterion_id.category_id != rec.category_id:
                raise ValidationError(
                    _("Kriteria '%(crit)s' tidak termasuk dalam kategori '%(cat)s'.")
                    % {"crit": rec.criterion_id.name, "cat": rec.category_id.name}
                )
            if rec.option_id and rec.criterion_id and rec.option_id.criterion_id != rec.criterion_id:
                raise ValidationError(
                    _("Opsi kondisi '%(opt)s' bukan milik parameter '%(crit)s'.")
                    % {"opt": rec.option_id.name, "crit": rec.criterion_id.name}
                )

    @api.model_create_multi
    def create(self, vals_list):
        assessment_ids = {vals.get("assessment_id") for vals in vals_list if vals.get("assessment_id")}
        if assessment_ids:
            locked = self.env["npo.assessment"].browse(list(assessment_ids)).filtered(
                lambda a: a.state in ("approved", "rejected", "cancel")
            )
            if locked:
                raise UserError(
                    _("Tidak dapat menambahkan parameter pada dokumen asesmen yang sudah final/dibatalkan (%s).")
                    % ", ".join(locked.mapped("name"))
                )
        return super().create(vals_list)

    def write(self, vals):
        assessments = self.mapped("assessment_id")
        if vals.get("assessment_id"):
            assessments |= self.env["npo.assessment"].browse(vals["assessment_id"])
        locked = assessments.filtered(lambda a: a.state in ("approved", "rejected", "cancel"))
        if locked:
            raise UserError(
                _("Tidak dapat mengubah parameter pada dokumen asesmen yang sudah final/dibatalkan (%s).")
                % ", ".join(locked.mapped("name"))
            )
        return super().write(vals)

    def unlink(self):
        locked = self.mapped("assessment_id").filtered(lambda a: a.state in ("approved", "rejected", "cancel"))
        if locked:
            raise UserError(
                _("Tidak dapat menghapus parameter pada dokumen asesmen yang sudah final/dibatalkan (%s).")
                % ", ".join(locked.mapped("name"))
            )
        return super().unlink()

    @api.depends("option_id", "option_id.score")
    def _compute_score(self):
        for rec in self:
            rec.score = rec.option_id.score if rec.option_id else 0.0

    @api.onchange("criterion_id")
    def _onchange_criterion_id(self):
        if self.criterion_id:
            self.category_id = self.criterion_id.category_id
            if self.option_id and self.option_id.criterion_id != self.criterion_id:
                self.option_id = False


class NpoAssessmentPhoto(models.Model):
    _name = "npo.assessment.photo"
    _description = "Foto Dokumentasi Lapangan Asesmen"
    _order = "id asc"

    assessment_id = fields.Many2one(
        comodel_name="npo.assessment",
        string="Dokumen Asesmen",
        required=True,
        ondelete="cascade",
        index=True,
    )
    name = fields.Char(
        string="Judul / Keterangan Foto",
        required=True,
        help="Contoh: Kondisi Atap Bocor, Lantai Rumah Masih Tanah, MCK Bersama",
    )
    photo_type = fields.Selection(
        selection=[
            ("house_front", "Tampak Depan Rumah & Atap"),
            ("living_room", "Ruang Tamu / Lantai & Dinding"),
            ("kitchen_toilet", "Dapur, Sumber Air & Sanitasi"),
            ("surveyor_action", "Surveyor Bersama Penerima Manfaat"),
            ("support_document", "Dokumen Fisik / SKTM / Rekam Medis"),
            ("other", "Foto Dokumentasi Lainnya"),
        ],
        string="Kategori Foto",
        default="house_front",
        required=True,
    )
    image = fields.Binary(
        string="File Foto",
        required=True,
        attachment=True,
    )
    notes = fields.Text(
        string="Catatan Tambahan",
    )
