# Copyright 2019 Iryna Vyshnevska (Camptocamp)
# Copyright 2021 Opener B.V. <stefan@opener.amsterdam>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl)
from odoo import api, fields, models
from odoo.exceptions import UserError


class ProductTemplate(models.Model):
    _name = "product.template"
    _inherit = [_name, "product.adr.mixin"]

    adr_goods_on_variants = fields.Boolean(
        compute="_compute_adr_goods_on_variants",
        help="Indicates whether the adr configuration is different for each variant.",
    )
    is_dangerous = fields.Boolean(
        compute="_compute_is_dangerous", store=True, readonly=False
    )
    adr_goods_id = fields.Many2one(
        compute="_compute_adr_goods_id", store=True, readonly=False
    )

    @api.depends("product_variant_ids.adr_goods_id")
    def _compute_adr_goods_on_variants(self):
        for template in self:
            template.adr_goods_on_variants = not all(
                product.adr_goods_id == (template.product_variant_ids[0].adr_goods_id)
                for product in template.product_variant_ids[1:]
            )

    def _compute_adr_template_field_from_variant_field(self, fname, default=False):
        for template in self.filtered("product_variant_id"):
            template[fname] = template.product_variant_id[fname]

    @api.depends("product_variant_ids.is_dangerous")
    def _compute_is_dangerous(self):
        self._compute_adr_template_field_from_variant_field("is_dangerous")

    @api.depends("product_variant_ids.adr_goods_id")
    def _compute_adr_goods_id(self):
        self._compute_adr_template_field_from_variant_field("adr_goods_id")

    def write(self, values):
        """Delegate dangerous goods fields to variants

        while preventing a sweeping change over variants with different settings
        """
        variant_vals = {}
        for field in ("is_dangerous", "adr_goods_id"):
            if field in values:
                variant_vals[field] = values[field]
        if variant_vals:
            if values.get("adr_goods_on_variants", False) or any(
                template.adr_goods_on_variants for template in self
            ):
                raise UserError(
                    self.env._(
                        "There are different dangerous goods configured on "
                        "this product's variant, so you cannot update the "
                        "dangerous goods from here. Please reconfigure each "
                        "variant separately."
                    )
                )
        res = super().write(values)
        if variant_vals:
            self.mapped("product_variant_ids").write(variant_vals)
        return res

    @api.model_create_multi
    def create(self, vals_list):
        """Propagate the template's adr settings on the created variants"""
        res = super().create(vals_list)
        for template, vals in zip(res, vals_list, strict=False):
            variant_vals = {}
            for field in ("is_dangerous", "adr_goods_id"):
                if field in vals:
                    variant_vals[field] = vals[field]
                if variant_vals:
                    template.product_variant_ids.write(variant_vals)
        return res
