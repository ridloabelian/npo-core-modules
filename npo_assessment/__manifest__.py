# Copyright 2026 Inisiatif Mandiri Filantropi Indonesia
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).

{
    "name": "Universal Poverty & Eligibility Assessment Engine (NPO Core)",
    "summary": "Mesin Asesmen & Survei Kemiskinan Multi-Kriteria Berstandar Desil DTKS/P3KE",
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
    ],
    "data": [
        "security/npo_assessment_security.xml",
        "security/ir.model.access.csv",
        "data/ir_sequence_data.xml",
        "data/assessment_parameter_data.xml",
        "views/npo_assessment_views.xml",
        "views/assessment_parameter_views.xml",
        "views/npo_assessment_menus.xml",
        "report/assessment_reports.xml",
        "report/assessment_report_template.xml",
    ],
    "images": [
        "static/description/icon.png",
    ],
}
