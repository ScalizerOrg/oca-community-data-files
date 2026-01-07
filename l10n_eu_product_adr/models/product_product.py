# Copyright 2019 Iryna Vyshnevska (Camptocamp)
# Copyright 2021 Opener B.V. <stefan@opener.amsterdam>
# Copyright 2026 Scalizer (<https://www.scalizer.fr>)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl)
from odoo import api, models


class ProductProduct(models.Model):
    _name = "product.product"
    _inherit = [_name, "product.adr.mixin"]

    @api.model_create_multi
    def create(self, vals_list):
        """Propagate the template's adr settings when creating variants"""
        adr_fields = self._get_adr_fields()
        for vals in vals_list:
            if "product_tmpl_id" in vals and not adr_fields & vals.keys():
                template = self.env["product.template"].browse(vals["product_tmpl_id"])
                vals.update(
                    (
                        field,
                        template._fields[field].convert_to_write(
                            template[field], template
                        ),
                    )
                    for field in adr_fields
                )
        return super().create(vals_list)
