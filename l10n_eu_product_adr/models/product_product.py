# Copyright 2019 Iryna Vyshnevska (Camptocamp)
# Copyright 2021 Opener B.V. <stefan@opener.amsterdam>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl)
from odoo import api, models


class ProductProduct(models.Model):
    _name = "product.product"
    _inherit = [_name, "product.adr.mixin"]

    @api.model_create_multi
    def create(self, vals_list):
        """Propagate the template's adr settings when creating variants"""
        for vals in vals_list:
            if (
                "product_tmpl_id" in vals
                and "adr_goods_id" not in vals
                and "is_dangerous" not in vals
            ):
                template = self.env["product.template"].browse(vals["product_tmpl_id"])
                vals.update(
                    {
                        "adr_goods_id": template.adr_goods_id.id,
                        "is_dangerous": template.is_dangerous,
                    }
                )
        return super().create(vals_list)
