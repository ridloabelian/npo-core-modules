# Copyright 2026 Inisiatif Mandiri Filantropi Indonesia
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).

{
    "name": "NPO Partner ID & Wilayah Administrasi Indonesia",
    "summary": "Master Data Identitas Kependudukan (NIK, KK, NPWP, NIB), Profil NPO, dan Wilayah Administrasi Kemendagri",
    "version": "19.0.1.0.0",
    "category": "Non-Profit Organization",
    "author": "Inisiatif Mandiri Filantropi Indonesia, OCA",
    "website": "https://github.com/ridloabelian/npo-core-modules",
    "license": "LGPL-3",
    "application": False,
    "installable": True,
    "auto_install": False,
    "depends": [
        "base",
        "mail",
    ],
    "data": [
        "security/npo_partner_security.xml",
        "security/ir.model.access.csv",
        "data/administrative_data.xml",
        "data/occupation_data.xml",
        "views/administrative_division_views.xml",
        "views/partner_occupation_views.xml",
        "views/res_partner_views.xml",
        "views/npo_partner_menus.xml",
    ],
    "images": [
        "static/description/icon.png",
    ],
}
