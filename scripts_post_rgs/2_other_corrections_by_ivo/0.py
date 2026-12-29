# env.cr.execute(
#     f"""UPDATE res_users SET operating_unit_id = (SELECT id FROM operating_unit LIMIT 1) operating_unit_id IS NULL;""")
# env.cr.execute(
#     f"""UPDATE account_payment SET operating_unit_id = (SELECT id FROM operating_unit LIMIT 1) operating_unit_id IS NULL;""")
# env.cr.execute(
#     f"""UPDATE account_move SET operating_unit_id = (SELECT id FROM operating_unit LIMIT 1) WHERE operating_unit_id IS NULL;""")
# env.cr.execute(
#     f"""UPDATE account_move_line SET operating_unit_id = (SELECT id FROM operating_unit LIMIT 1) WHERE operating_unit_id IS NULL;""")

operating_unit_id = env['operating.unit'].search([], limit=1)

users = env['res.users'].search([('operating_unit_ids', '=', False)])
users.write({
    'operating_unit_ids': [(4, operating_unit_id.id)],
    'assigned_operating_unit_ids': [(4, operating_unit_id.id)],
    'default_operating_unit_id': operating_unit_id.id
})

payments = env['account.payment'].search([('operating_unit_id', '=', False)])
payments.write({'operating_unit_id': operating_unit_id and operating_unit_id.id or False})

sales = env['sale.order'].search([('operating_unit_id', '=', False)])
sales.write({'operating_unit_id': operating_unit_id and operating_unit_id.id or False})

sales_lines = env['sale.order.line'].search([('operating_unit_id', '=', False)])
sales_lines.write({'operating_unit_id': operating_unit_id and operating_unit_id.id or False})

journals = env['account.journal'].search([('operating_unit_id', '=', False)])
journals.write({'operating_unit_id': operating_unit_id and operating_unit_id.id or False})

ams = env['account.move'].search([('operating_unit_id', '=', False)])
ams.write({'operating_unit_id': operating_unit_id and operating_unit_id.id or False})

amls = env['account.move.line'].search([('operating_unit_id', '=', False)])
amls.write({'operating_unit_id': operating_unit_id and operating_unit_id.id or False})

account_bank_statement_line = env['account.bank.statement.line'].search([('operating_unit_id', '=', False)])
account_bank_statement_line.write({'operating_unit_id': operating_unit_id and operating_unit_id.id or False})

analytic_accounts = env['account.analytic.account'].search([('operating_unit_id', '=', False)])
analytic_accounts.write({
    'operating_unit_ids': [(4, operating_unit_id.id)]
})

# deleted  dutch lang ,deleted language with code nl(archived)
env['res.lang'].with_context(lang='en_US').search([('name', '=', 'Nederlands'), ('code', '=', 'nl')], limit=1).unlink()

# Added project_id for sub tasks (same project_id as parent_id) with no project_id but parent_id
env.cr.execute(f"""UPDATE project_task pt
SET project_id = pt2.project_id
FROM project_task pt2
WHERE pt2.id = pt.parent_id
  AND pt.parent_id IS NOT NULL
  AND pt.project_id IS NULL
  AND pt2.project_id IS NOT NULL;""")

env.cr.execute(f"""update ir_model_data IMD set noupdate = true where imd.model = 'account.tax' and imd.name = '1_btw_21_d';""")

env.cr.execute("""
WITH dupes AS (
    SELECT
        user_id,
        company_id,
        (array_agg(id ORDER BY active DESC, id))[1] AS keep_id,
        array_agg(id ORDER BY active DESC, id) AS emp_ids
    FROM hr_employee
    WHERE user_id IS NOT NULL
    GROUP BY user_id, company_id
    HAVING count(*) > 1
),
to_delete AS (
    SELECT unnest(emp_ids[2:]) AS id
    FROM dupes
)
DELETE FROM hr_employee e
USING to_delete d
WHERE e.id = d.id
  AND e.active = false
RETURNING e.id, e.user_id, e.company_id;
""")


# Don't know  should we do this , do this with care

env.cr.execute("""UPDATE ir_model_data
SET name = replace(name, ' ', '_')
WHERE id = (SELECT id FROM ir_model_data WHERE name LIKE '% %');""")

env.cr.commit()
