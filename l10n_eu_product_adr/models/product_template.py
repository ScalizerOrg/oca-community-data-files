# Copyright 2019 Iryna Vyshnevska (Camptocamp)
# Copyright 2021 Opener B.V. <stefan@opener.amsterdam>
# Copyright 2026 Scalizer (<https://www.scalizer.fr>)
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl)
from odoo import api, fields, models
from odoo.exceptions import UserError


class ProductTemplate(models.Model):
    _name = "product.template"
    _inherit = [_name, "product.adr.mixin"]

    adr_goods_on_variants = fields.Boolean(
        compute="_compute_adr_goods_on_variants",
        inverse="_inverse_adr_goods_on_variants",
        store=True,
        help="Indicates whether the adr configuration is different for each variant.",
    )
    is_dangerous = fields.Boolean(
        compute="_compute_is_dangerous", store=True, readonly=False
    )
    adr_goods_id = fields.Many2one(
        compute="_compute_adr_goods_id", store=True, readonly=False
    )

    @api.depends(
        lambda model: (
            f"product_variant_ids.{field}" for field in model._get_adr_fields()
        )
    )
    def _compute_adr_goods_on_variants(self):
        adr_fields = self._get_adr_fields()
        for template in self:
            template.adr_goods_on_variants = any(
                len(set(product[field] for product in template.product_variant_ids)) > 1
                for field in adr_fields
            )

    def _inverse_adr_goods_on_variants(self):
        """Revert to template-level settings."""
        adr_fields = self._get_adr_fields()
        for template in self.filtered(lambda t: not t.adr_goods_on_variants):
            template.product_variant_ids.write(
                {
                    field: template._fields[field].convert_to_write(
                        template[field], template
                    )
                    for field in adr_fields
                }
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
        adr_fields = self._get_adr_fields()
        variant_vals = {field: values[field] for field in adr_fields & values.keys()}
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
        adr_fields = self._get_adr_fields()
        for template, vals in zip(res, vals_list, strict=False):
            variant_vals = {field: vals[field] for field in adr_fields & vals.keys()}
            if variant_vals:
                template.product_variant_ids.write(variant_vals)
        return res
