# Copyright 2026 Inisiatif Mandiri Filantropi Indonesia
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).

{
    "name": "Universal Aid & Benefit Disbursement Engine (NPO Core)",
    "summary": "Mesin Penyaluran Manfaat, Alur Verifikasi Multi-Stage, Cetak BAST & Kuitansi QWeb PDF",
    "version": "20.0.1.0.0",
    "category": "Community/Non-Profit",
    "author": "Inisiatif Mandiri Filantropi Indonesia, Odoo Community Association (OCA)",
    "website": "https://github.com/ridloabelian/npo-core-modules",
    "license": "LGPL-3",
    "application": True,
    "installable": True,
    "auto_install": False,
    "depends": [
        "base",
        "mail",
        "npo_partner_id",
        "npo_assessment",
    ],
    "data": [
        "security/npo_disbursement_security.xml",
        "security/ir.model.access.csv",
        "data/ir_sequence_data.xml",
        "data/disbursement_program_data.xml",
        "views/disbursement_request_views.xml",
        "views/disbursement_program_views.xml",
        "views/disbursement_menus.xml",
        "report/disbursement_reports.xml",
        "report/report_bast_template.xml",
        "report/report_receipt_template.xml",
    ],
    "images": [
        "static/description/icon.png",
    ],
}
