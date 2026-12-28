# Run with:
# python odoo-bin shell -c conf/odoo.conf -d <database> < accounts_tax.py

l = []

model = env['account.tax']
records = model.search([])
for rec in records:
    get_metadata = rec.get_metadata()[0]
    meta = get_metadata.get('xmlid', False)
    if meta:
      module, name = meta.split('.')
      if module == 'l10n_nl_rgs':
          continue

      data = env['ir.model.data'].search([('name', '=', name),('module' , '!=' , module), ('model', '=', model._name)],
                                       limit=1)
      if data:
        l.append(rec.id)
fiscal  = env['account.fiscal.position.tax'].search(['|',('tax_src_id','in',l),('tax_dest_id','in',l)])
fiscal.unlink()
model.browse(l).unlink()
env.cr.commit()