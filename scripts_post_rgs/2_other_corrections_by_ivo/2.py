from odoo import Command
from odoo.exceptions import UserError


"""Remove the unwanted repartiotion lines from the taxes"""

xml_ids = ['1_btw_21_d','1_btw_21_buy', '1_btw_0' , '1_btw_0_d' , '1_btw_9_buy', '1_btw_X0_producten','1_btw_X1']
for xml_id in xml_ids:
    env.cr.execute(
        f'''select id from account_tax t
        where t.id = (select imd.res_id from ir_model_data imd where imd.model = 'account.tax' and imd.module ='account' and imd.name = %(name)s);''' , {'name': xml_id})
    tax_id = env.cr.dictfetchone()['id']
    if tax_id:
        tax_obj = env['account.tax'].browse(tax_id)

    env.cr.execute(
        f'''select atrl.id from account_tax_repartition_line atrl where atrl.tax_id = {tax_id} and atrl.document_type = 'invoice' and atrl.repartition_type = 'tax' order by id asc limit 1;''')
    tax_repartition_line_from = env.cr.dictfetchone()['id']

    env.cr.execute(
        f'''select atrl.id from account_tax_repartition_line atrl where atrl.tax_id = {tax_id} and atrl.document_type = 'invoice' and atrl.repartition_type = 'tax' order by id desc limit 1;''')

    tax_repartition_line_to = env.cr.dictfetchone()['id']

    env.cr.execute(
        f'''select atrl.id from account_tax_repartition_line atrl where atrl.tax_id = {tax_id} and atrl.document_type = 'invoice' and atrl.repartition_type = 'tax' order by id desc limit 1;''')

    env.cr.execute(f"""update account_move_line set tax_repartition_line_id = {tax_repartition_line_to} where tax_repartition_line_id = {tax_repartition_line_from};""")


    env.cr.execute(
        f'''select atrl.id from account_tax_repartition_line atrl where atrl.tax_id = {tax_id} and atrl.document_type = 'refund' and atrl.repartition_type = 'tax' order by id asc limit 1;''')
    tax_repartition_line_from = env.cr.dictfetchone()['id']


    env.cr.execute(
        f'''select atrl.id from account_tax_repartition_line atrl where atrl.tax_id = {tax_id} and atrl.document_type = 'refund' and atrl.repartition_type = 'tax' order by id desc limit 1;''')

    tax_repartition_line_to = env.cr.dictfetchone()['id']


    env.cr.execute(f"""update account_move_line set tax_repartition_line_id = {tax_repartition_line_to} where tax_repartition_line_id = {tax_repartition_line_from};""")

    # This line removes the old repartition lines
    # env.cr.execute("""
    #     DELETE FROM account_tax_repartition_line
    #     WHERE id IN (
    #         SELECT id
    #         FROM account_tax_repartition_line
    #         WHERE tax_id = %s
    #         ORDER BY id ASC
    #         LIMIT 4
    #     )
    # """, (tax_id,))


# Reactivating a 2591 Vervolgproject Cannazym (1591) analytic account
project_plan = env.ref('analytic.analytic_plan_projects')
env['account.analytic.account'].with_context(lang='en_US',active_test=False).search([('name', '=', '2591 Vervolgproject Cannazym (1591)'), ('plan_id', '=', project_plan.id)], limit=1).toggle_active()

# Keep the XML IDs in one consistently named variable. A missing XML ID must
# stop the cleanup: otherwise a misspelled list could make every tax look unused.
XML_IDS_OF_TAXES_NEEDED = [
    'account.1_btw_21', 'account.1_btw_21_incl', 'account.1_btw_21_buy',
    'account.1_btw_21_d', 'account.1_btw_21_d_incl', 'account.1_btw_21_buy_incl',
    'account.1_btw_0', 'account.1_btw_9', 'account.1_btw_9_incl',
    'account.1_btw_0_d', 'account.1_btw_9_d', 'account.1_btw_9_d_incl',
    'account.1_btw_9_buy', 'account.1_btw_9_buy_incl', 'account.1_btw_verk_0',
    'account.1_btw_verk_0_d', 'account.1_btw_ink_0', 'account.1_btw_ink_1',
    'account.1_btw_I_9', 'account.1_btw_I_21', 'account.1_btw_X0_producten',
    'account.1_btw_X0_diensten', 'account.1_btw_E1_9', 'account.1_btw_E2',
    'account.1_btw_X1', 'account.1_btw_X3', 'account.1_btw_X10',
]

taxes = env['account.tax']
missing_tax_xmlids = []

for xmlid in XML_IDS_OF_TAXES_NEEDED:
    record = env.ref(xmlid, raise_if_not_found=False)
    if record and record._name == 'account.tax':
        taxes |= record
    else:
        missing_tax_xmlids.append(xmlid)

if missing_tax_xmlids:
    raise UserError(
        'Cannot clean up taxes because these XML IDs were not found as account.tax: '
        + ', '.join(missing_tax_xmlids)
    )

taxes_not_needed = env['account.tax'].with_context(active_test=False).search([
    ('id', 'not in', taxes.ids),
])

skipped_tax_deletions = []
for tax in taxes_not_needed:
    try:
        # A failed unlink (for example, a tax still used by a fiscal position)
        # aborts PostgreSQL's current transaction unless it is rolled back to a
        # savepoint. Keep one blocked tax from breaking subsequent deletions.
        with env.cr.savepoint():
            tax.unlink()
    except Exception as error:
        constraint_name = getattr(
            getattr(error, 'diag', None), 'constraint_name', None
        )
        is_fiscal_position_mapping_fk = (
            constraint_name is not None
            and constraint_name.startswith('account_fiscal_position_tax_')
            and constraint_name.endswith('_fkey')
        ) or (
            'account_fiscal_position_tax_' in str(error)
            and '_fkey' in str(error)
        )

        if not is_fiscal_position_mapping_fk:
            skipped_tax_deletions.append((tax.id, tax.display_name, str(error)))
            continue

        try:
            # Remove fiscal-position mappings that refer to this tax as either
            # the source or destination, then retry the tax deletion.
            with env.cr.savepoint():
                mappings = env['account.fiscal.position.tax'].search([
                    '|',
                    ('tax_src_id', '=', tax.id),
                    ('tax_dest_id', '=', tax.id),
                ])
                mappings.unlink()
                tax.unlink()
        except Exception as retry_error:
            skipped_tax_deletions.append((
                tax.id,
                tax.display_name,
                f'{retry_error} (initial deletion error: {error})',
            ))

if skipped_tax_deletions:
    print('Taxes kept because deletion failed:')
    for tax_id, tax_name, error in skipped_tax_deletions:
        print(f'  tax {tax_id} ({tax_name}): {error}')




# Taxes which are not needed and still not deleted.

Taxes = env['account.tax'].search([])
metadata = Taxes.get_metadata()
TARGET_TAX_IDS = [
    item['id'] for item in metadata
    if item['xmlid'] not in XML_IDS_OF_TAXES_NEEDED
]


account_move_lines = env['account.move.line']

tax_lines = account_move_lines.search([
    '&',
    ('move_id.state', '=', 'posted'),
    '|',
    ('tax_line_id', 'in', TARGET_TAX_IDS),
    ('tax_repartition_line_id.tax_id', 'in', TARGET_TAX_IDS),
])
moves = tax_lines.mapped('move_id')

# Resetting moves removes their reconciliations, so save each complete matching
# group and reconcile those groups again after reposting.
reconciled_lines = moves.line_ids.filtered(
    lambda line: line.matched_debit_ids or line.matched_credit_ids
)
matching_numbers = {
    number for number in reconciled_lines.mapped('matching_number')
    if number
}
reconciliation_groups = [
    account_move_lines.search([('matching_number', '=', number)])
    for number in matching_numbers
]


if moves:
    moves.button_draft()

    # Add the target moves' journals directly to each restricted account used
    # by their lines. Do this immediately before posting, then refresh the ORM
    # cache so the posting constraint sees the updated allowed journals.
    lines_with_disallowed_journal = moves.line_ids.filtered(
        lambda line: line.account_id.allowed_journal_ids
        and line.move_id.journal_id not in line.account_id.allowed_journal_ids
    )
    for account in lines_with_disallowed_journal.mapped('account_id'):
        journal_ids_to_add = lines_with_disallowed_journal.filtered(
            lambda line: line.account_id == account
        ).mapped('move_id.journal_id').ids
        if journal_ids_to_add:
            env.cr.execute("""
                INSERT INTO account_account_account_journal_rel
                    (account_account_id, account_journal_id)
                SELECT %s, target_journal.id
                FROM account_journal AS target_journal
                WHERE target_journal.id = ANY(%s)
                  AND NOT EXISTS (
                      SELECT 1
                      FROM account_account_account_journal_rel AS relation
                      WHERE relation.account_account_id = %s
                        AND relation.account_journal_id = target_journal.id
                  )
            """, (account.id, journal_ids_to_add, account.id))
            account.invalidate_recordset(['allowed_journal_ids'])

    moves.action_post()

    for lines in reconciliation_groups:
        posted_lines = lines.filtered(lambda line: line.parent_state == 'posted')
        if posted_lines:
            posted_lines.reconcile()

env.cr.commit()
