# # Delete Loonjournaal Journal
env['account.journal'].with_context(lang='en_US').search([('name', '=', 'Loonjournaal'), ('code', '=', 'Lonen')], limit=1).unlink()
#
# # Delete Activaboek Journal
env['account.journal'].with_context(lang='en_US').search([('name', '=', 'Activaboek'), ('code', '=', 'ACT')], limit=1).unlink()



records = env['account.account'].search([('referentiecode' ,'=' , '')])
for record in records:
    amls = env['account.move.line'].search([('account_id' ,'=' , record.id)])
    if amls:
        continue
    record.unlink()

removed = []
journals = env['account.journal'].search([('code', 'in', ['F','LF','MEM','EXCH','CSH2'])])
for j in journals:
    am = env['account.move'].search([('journal_id', '=', j.id)])
    if am:
        continue
    if not j.code in removed:
        print(j.name)
        removed.append(j.code)
        j.unlink()

# After RGS Mapping CoA 999999 is no longer needed

account_999999 = env['account.account'].search([('code', '=', '999999')], limit=1)
if account_999999:
    account_move_lines = env['account.move.line'].search([('account_id', '=', account_999999.id)], limit=1)
    account_moves = account_move_lines and account_move_lines.mapped('move_id')
    for am in account_moves:
        if am.state == 'draft' and am.amount_total == 0.00:
            am.unlink()
    account_999999.unlink()

# # Add new Bank suspense account
suspense_acc_1002016 = env['account.account'].search([('code', '=', '1002016')], limit=1)
if not suspense_acc_1002016:
    suspense_acc_1002016 = env['account.account'].with_context(mail_notrack=True).sudo().create({
        'code': '1002016',
        'name': 'Bank Suspense Account',
        'account_type': 'asset_current',
    })

# Update the Suspense Account other details for all Bank Journals
bank_journals = env['account.journal'].search([('type', '=', 'bank')])
for journal in bank_journals:
    if journal.name == 'Postbank':
        default_account_id = env['account.account'].search([('code', '=', '1002010.02')], limit=1)
        journal.with_context(lang='en_US',mail_notrack=True).sudo().write({
            'name': 'ING .544 (rc)',
            'code': 'ING01',
            'suspense_account_id': suspense_acc_1002016 and suspense_acc_1002016.id,
            'default_account_id': default_account_id and default_account_id.id
        })

        j_acc_moves = env['account.move'].with_context(active_test=False).search(
            [('journal_id', '=', journal.id), ('state', '!=', 'draft'), ('name', '!=', '/')])
        for jam in j_acc_moves:
            name_list = jam.name.split('/')
            name_list.pop(0)
            name = 'ING01/' + '/'.join(name_list)
            jam.with_context(mail_notrack=True).sudo().write({
                'name': name
            })
            jam.line_ids.with_context(mail_notrack=True).sudo().write({
                'move_name': name
            })
            jam.payment_ids.with_context(mail_notrack=True).sudo().write({
                'name': name,
                'payment_reference': name,
            })



    elif journal.name == 'Zakelijke spaarrekening':
        default_account_id = env['account.account'].search([('code', '=', '1002010.06')], limit=1)
        journal.with_context(lang='en_US',mail_notrack=True).sudo().write({
            'name': 'ING .544 (savings)',
            'code': 'ING02',
            'suspense_account_id': suspense_acc_1002016 and suspense_acc_1002016.id,
            'default_account_id': default_account_id and default_account_id.id
        })

        j_acc_moves = env['account.move'].with_context(active_test=False).search(
            [('journal_id', '=', journal.id), ('state', '!=', 'draft'), ('name', '!=', '/')])
        for jam in j_acc_moves:
            name_list = jam.name.split('/')
            name_list.pop(0)
            name = 'ING02/' + '/'.join(name_list)
            jam.with_context(mail_notrack=True).sudo().write({
                'name': name
            })
            jam.line_ids.with_context(mail_notrack=True).sudo().write({
                'move_name': name
            })
            jam.payment_ids.with_context(mail_notrack=True).sudo().write({
                'name': name,
                'payment_reference': name,
            })


    elif journal.name == 'Rabobank 177400145':
        default_account_id = env['account.account'].search([('code', '=', '1002010.03')], limit=1)
        journal.with_context(lang='en_US',mail_notrack=True).sudo().write({
            'name': 'Rabo .145',
            'code': 'RAB01',
            'suspense_account_id': suspense_acc_1002016 and suspense_acc_1002016.id,
            'default_account_id': default_account_id and default_account_id.id
        })

        j_acc_moves = env['account.move'].with_context(active_test=False).search(
            [('journal_id', '=', journal.id), ('state', '!=', 'draft'), ('name', '!=', '/')])
        for jam in j_acc_moves:
            name_list = jam.name.split('/')
            name_list.pop(0)
            name = 'RAB01/' + '/'.join(name_list)
            jam.with_context(mail_notrack=True).sudo().write({
                'name': name
            })
            jam.line_ids.with_context(mail_notrack=True).sudo().write({
                'move_name': name
            })
            jam.payment_ids.with_context(mail_notrack=True).sudo().write({
                'name': name,
                'payment_reference': name,
            })

    elif journal.name == 'Rabobank 177401109':
        default_account_id = env['account.account'].search([('code', '=', '1002010.04')], limit=1)
        journal.with_context(lang='en_US',mail_notrack=True).sudo().write({
            'name': 'Rabo .109',
            'code': 'RAB02',
            'suspense_account_id': suspense_acc_1002016 and suspense_acc_1002016.id,
            'default_account_id': default_account_id and default_account_id.id
        })

        j_acc_moves = env['account.move'].with_context(active_test=False).search(
            [('journal_id', '=', journal.id), ('state', '!=', 'draft'), ('name', '!=', '/')])
        for jam in j_acc_moves:
            name_list = jam.name.split('/')
            name_list.pop(0)
            name = 'RAB02/' + '/'.join(name_list)
            jam.with_context(mail_notrack=True).sudo().write({
                'name': name
            })
            jam.line_ids.with_context(mail_notrack=True).sudo().write({
                'move_name': name
            })
            jam.payment_ids.with_context(mail_notrack=True).sudo().write({
                'name': name,
                'payment_reference': name,
            })
#
# # # Fixing Issue of Journal difference btw account_payment and its journal
#
# records = env['account.payment'].sudo().search([])
# for rec in records:
#     rec.with_context(mail_notrack=True).sudo().write({
#         "journal_id": rec.payment_method_line_id.journal_id.id
#     })

env.cr.execute("""UPDATE account_payment AS ap
SET journal_id = apml.journal_id
FROM account_payment_method_line AS apml
WHERE ap.payment_method_line_id = apml.id
  AND ap.journal_id IS DISTINCT FROM apml.journal_id;""")

# Updating the Journal of Spread cost / Revenue
# Update the records directly so posted moves remain in their current state.



env.cr.execute("""
    SELECT id, code
    FROM account_journal
    WHERE code = 'ACCR'
    LIMIT 1
""")
journal_to_row = env.cr.fetchone()
journal_to = env['account.journal'].browse(journal_to_row[0]) if journal_to_row else env['account.journal']

if journal_to_row:
    journal_to_id, journal_to_code = journal_to_row

    # Update the journal on every move generated by the matching spreads,
    # then on all of those moves' lines.
    env.cr.execute("""
        UPDATE account_move AS move
        SET journal_id = %s
        WHERE move.id IN (
            SELECT DISTINCT spread_line.move_id
            FROM account_spread_line AS spread_line
            JOIN account_spread AS spread ON spread.id = spread_line.spread_id
            JOIN account_journal AS source_journal ON source_journal.id = spread.journal_id
            WHERE source_journal.code = %s
        )
    """, (journal_to_id, 'LF'))

    env.cr.execute("""
        UPDATE account_move_line AS move_line
        SET journal_id = %s
        WHERE move_line.move_id IN (
            SELECT DISTINCT spread_line.move_id
            FROM account_spread_line AS spread_line
            JOIN account_spread AS spread ON spread.id = spread_line.spread_id
            JOIN account_journal AS source_journal ON source_journal.id = spread.journal_id
            WHERE source_journal.code = %s
        )
    """, (journal_to_id, 'LF'))

    # Rename each linked invoice using the same prefix removal as the ORM
    # code, and update its linked invoice line description.
    env.cr.execute("""
        UPDATE account_move AS invoice
        SET journal_id = %s,
            name = %s || '/' || CASE
                WHEN strpos(invoice.name, '/') > 0
                    THEN regexp_replace(invoice.name, '^[^/]*/', '')
                ELSE ''
            END
        FROM account_spread AS spread
        JOIN account_journal AS source_journal
          ON source_journal.id = spread.journal_id
        WHERE spread.invoice_id = invoice.id
          AND source_journal.code = %s
    """, (journal_to_id, journal_to_code, 'LF'))

    env.cr.execute("""
        UPDATE account_move_line AS invoice_line
        SET name = invoice.name,
        move_name = invoice.name
        FROM account_spread AS spread
        JOIN account_journal AS source_journal
          ON source_journal.id = spread.journal_id
        JOIN account_move AS invoice ON invoice.id = spread.invoice_id
        WHERE spread.invoice_line_id = invoice_line.id
          AND source_journal.code = %s
    """, ('LF',))

    # Change the spread journal last, after its related records have been
    # selected using the original journal.
    env.cr.execute("""
        UPDATE account_spread AS spread
        SET journal_id = %s
        FROM account_journal AS source_journal
        WHERE spread.journal_id = source_journal.id
          AND source_journal.code = %s
    """, (journal_to_id, 'LF'))



# # Changing the Journal of entries with journal (Memoriaal) whose number starts with “Overloop ..” to Overlopende rekeningen


memoriaal_journal = env['account.journal'].with_context(lang='en_US').search([('name', '=', 'Memoriaal'), ('code', '=', 'MEM')], limit=1)
account_moves = env['account.move'].search([('journal_id', '=', memoriaal_journal.id), ('name', 'like', 'Overloop%')])
accounts = account_moves.line_ids.filtered(
    lambda line: line.display_type not in ('line_section', 'line_note')
).mapped('account_id')
for account in accounts:
    if account.allowed_journal_ids and journal_to not in account.allowed_journal_ids:
        # The constraint checks account_move_line directly, bypassing ORM
        # record rules. Add every journal currently used by this account and
        # the destination before the move, without invoking that constraint
        # against the legacy data we're repairing.
        env.cr.execute("""
            INSERT INTO account_account_account_journal_rel
                (account_account_id, account_journal_id)
            SELECT %s, used_journals.journal_id
            FROM (
                SELECT journal_id
                FROM account_move_line
                WHERE account_id = %s AND journal_id IS NOT NULL
                UNION
                SELECT %s
            ) AS used_journals
            WHERE NOT EXISTS (
                SELECT 1
                FROM account_account_account_journal_rel rel
                WHERE rel.account_account_id = %s
                  AND rel.account_journal_id = used_journals.journal_id
            )
        """, (account.id, account.id, journal_to.id, account.id))
        account.invalidate_recordset(['allowed_journal_ids'])

env.cr.execute("""UPDATE account_move SET journal_id = %s WHERE id IN %s""", (journal_to and journal_to.id ,tuple(account_moves.ids)))
env.cr.execute("""UPDATE account_move_line SET journal_id = %s WHERE move_id IN %s""", (journal_to and journal_to.id ,tuple(account_moves.ids)))

# account_moves.with_context(mail_notrack=True).sudo().button_draft()
# account_moves.with_context(mail_notrack=True).sudo().write({
#     'journal_id': journal_to and journal_to.id,
# })
# account_moves.with_context(mail_notrack=True).sudo().action_post()



env.cr.commit()
