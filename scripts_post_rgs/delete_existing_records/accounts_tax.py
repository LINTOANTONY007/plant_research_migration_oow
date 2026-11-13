# Available variables:
#  - env: Odoo Environment on which the action is triggered
#  - model: Odoo Model of the record on which the action is triggered; is a void recordset
#  - record: record on which the action is triggered; may be void
#  - records: recordset of all records on which the action is triggered in multi-mode; may be void
#  - time, datetime, dateutil, timezone: useful Python libraries
#  - float_compare: Odoo function to compare floats based on specific precisions
#  - log: log(message, level='info'): logging function to record debug information in ir.logging table
#  - UserError: Warning Exception to use with raise
#  - Command: x2Many commands namespace
# To return an action, assign: action = {...}

l = []
records = env['account.tax'].search([])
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