## 18.0.1.1.0 (2026-01-07)

- \[IMP\] Made the scope at which the dangerous goods is specified (whole
  template or by variant) selected explicitly.

## 14.0.1.0.0 (2021-05-04)

- \[BREAKING\] Gather dangerous goods attributes on a new model
  adr.goods, and replace all product attributes with a Many2one on this
  model. Remove all other unused or unclear attributes.
- \[ADD\] XML data for the dangerous goods table from the 2019 edition,
  including translations in 3 languages.
