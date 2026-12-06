# Copyright 2026 Inisiatif Mandiri Filantropi Indonesia
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html).

from odoo import fields, models


class NpoPartnerOccupation(models.Model):
    _name = "npo.partner.occupation"
    _description = "Master Data Pekerjaan & Profesi (Standar BPS/Kemenaker)"
    _order = "sequence asc, name asc"
    _rec_names_search = ["name", "code"]

    name = fields.Char(
        string="Nama Pekerjaan / Profesi",
        required=True,
        index=True,
    )
    code = fields.Char(
        string="Kode Klasifikasi (KBLI/BPS)",
        index=True,
    )
    sequence = fields.Integer(
        string="Urutan",
        default=10,
    )
    category = fields.Selection(
        selection=[
            ("informal", "Sektor Informal / Pekerja Lepas / Serabutan"),
            ("formal_private", "Karyawan Swasta"),
            ("formal_govt", "Aparatur Sipil Negara / TNI / Polri / BUMN"),
            ("entrepreneur", "Wirausaha / Pedagang Kecil"),
            ("agriculture", "Petani / Peternak / Nelayan"),
            ("unemployed", "Belum / Tidak Bekerja / Lansia"),
        ],
        string="Kategori Pekerjaan",
        default="informal",
        required=True,
    )
    is_vulnerable = fields.Boolean(
        string="Kategori Pekerjaan Rentan",
        default=False,
        help="Tandai jika profesi ini tergolong rentan terhadap guncangan ekonomi atau kemiskinan",
    )
    description = fields.Text(
        string="Keterangan",
    )
    active = fields.Boolean(
        string="Aktif",
        default=True,
    )
