
# Plant_Research_Migration - **Step-by-Step Guide**

**References** :
https://gitlab.com/odoo-openupgrade-wizard/odoo-openupgrade-wizard

Path to modify : /src/env_13.0/src/OCA/account-financial-tools/account_spread_cost_revenue/migrations/13.0.1.0.0

## Step 1

![img.png](img.png)

1.1 ***update post-migration.py*** 

```# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from openupgradelib import openupgrade


@openupgrade.migrate()
def migrate(env, version):
    update_account_spread_invoice_relation(env.cr)
    rule_name = "account_spread_cost_revenue.account_spread_multi_company_rule"
    rule = env.ref(rule_name, raise_if_not_found=False)
    if rule:
        domain = "['|',('company_id','=',False),('company_id','in',company_ids)]"
        rule.write({"domain_force": domain})

    rule_name = "account_spread_cost_revenue.account_spread_template_multi_company_rule"
    rule = env.ref(rule_name, raise_if_not_found=False)
    if rule:
        domain = "['|',('company_id','=',False),('company_id','in',company_ids)]"
        rule.write({"domain_force": domain})

    rule_name = (
        "account_spread_cost_revenue.account_spread_template_auto_multi_company_rule"
    )
    rule = env.ref(rule_name, raise_if_not_found=False)
    if rule:
        domain = "['|',('company_id','=',False),('company_id','in',company_ids)]"
        rule.write({"domain_force": domain})


def update_account_spread_invoice_relation(cr):
    openupgrade.logged_query(
        cr,
        """
        UPDATE account_spread accs
        SET invoice_line_id = aml.id
        FROM account_move_line aml
        WHERE accs.{old_inv_line_id} = aml.old_invoice_line_id
        """.format(
            old_inv_line_id=openupgrade.get_legacy_name("invoice_line_id")
        ),
    )
    # Re-link the related invoice_id column to the corresponding account_move record
    openupgrade.logged_query(
        cr,
        """
        UPDATE account_spread accs
        SET invoice_id = aml.move_id
        FROM account_move_line aml
        WHERE accs.invoice_line_id = aml.id
        """
    )

```

1.2 ***update pre-migration.py*** 

```
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from openupgradelib import openupgrade

_rename_columns = {
    "res_company": [("auto_archive", "auto_archive_spread")],
    "account_spread": [("invoice_line_id", None),("invoice_id", None)],
}


@openupgrade.migrate()
def migrate(env, version):
    openupgrade.rename_columns(env.cr, _rename_columns)


```

# Step 2

While changing existing localization the RGS localization there can be issues due to the Journal entries in the existing database . To resolve this we need to comment out some `@api.constarints` in `account` base module.

1 . account/models/account_account.py

![img_4.png](img_4.png)

```
@api.constrains('account_type')
    def _check_account_type_unique_current_year_earning(self):
        result = self._read_group(
            domain=[('account_type', '=', 'equity_unaffected')],
            fields=['company_id', 'ids:array_agg(id)'],
            groupby=['company_id'],
        )
        for res in result:
            if res.get('company_id_count', 0) >= 2:
                account_unaffected_earnings = self.browse(res['ids'])
                # raise ValidationError(_('You cannot have more than one account with "Current Year Earnings" as type. (accounts: %s)', [a.code for a in account_unaffected_earnings]))
                
```

2 . 

![img_3.png](img_3.png)

```
@api.constrains('allowed_journal_ids')
    def _constrains_allowed_journal_ids(self):
        self.env['account.move.line'].flush_model(['account_id', 'journal_id'])
        self.flush_recordset(['allowed_journal_ids'])
        self._cr.execute("""
            SELECT aml.id
            FROM account_move_line aml
            WHERE aml.account_id in %s
            AND EXISTS (SELECT 1 FROM account_account_account_journal_rel WHERE account_account_id = aml.account_id)
            AND NOT EXISTS (SELECT 1 FROM account_account_account_journal_rel WHERE account_account_id = aml.account_id AND account_journal_id = aml.journal_id)
        """, [tuple(self.ids)])
        ids = self._cr.fetchall()
        # if ids:
        #     raise ValidationError(_('Some journal items already exist with this account but in other journals than the allowed ones.'))


```

3 . 
![img_5.png](img_5.png)

```

@api.constrains('code_prefix_start', 'code_prefix_end')
    def _constraint_prefix_overlap(self):
        self.flush_model()
        query = """
            SELECT other.id FROM account_group this
            JOIN account_group other
              ON char_length(other.code_prefix_start) = char_length(this.code_prefix_start)
             AND other.id != this.id
             AND other.company_id = this.company_id
             AND (
                other.code_prefix_start <= this.code_prefix_start AND this.code_prefix_start <= other.code_prefix_end
                OR
                other.code_prefix_start >= this.code_prefix_start AND this.code_prefix_end >= other.code_prefix_start
            )
            WHERE this.id IN %(ids)s
        """
        self.env.cr.execute(query, {'ids': tuple(self.ids)})
        res = self.env.cr.fetchall()
        # if res:
        #     raise ValidationError(_('Account Groups with the same granularity can\'t overlap'))

```

4 

![img_1.png](img_1.png)

```

    def _load(self, company):
        """ Installs this chart of accounts on the current company, replacing
        the existing one if it had already one defined. If some accounting entries
        had already been made, this function fails instead, triggering a UserError.

        Also, note that this function can only be run by someone with administration
        rights.
        """
        self.ensure_one()
        # do not use `request.env` here, it can cause deadlocks
        # Ensure everything is translated to the company's language, not the user's one.
        self = self.with_context(lang=company.partner_id.lang).with_company(company)
        if not self.env.is_admin():
            raise AccessError(_("Only administrators can load a chart of accounts"))

        existing_accounts = self.env['account.account'].search([('company_id', '=', company.id)])
        # if existing_accounts:
        #     # we tolerate switching from accounting package (localization module) as long as there isn't yet any accounting
        #     # entries created for the company.
        #     if self.existing_accounting(company):
        #         raise UserError(_('Could not install new chart of account as there are already accounting entries existing.'))
        #
        #     # delete accounting properties
        #     prop_values = ['account.account,%s' % (account_id,) for account_id in existing_accounts.ids]
        #     existing_journals = self.env['account.journal'].search([('company_id', '=', company.id)])
        #     if existing_journals:
        #         prop_values.extend(['account.journal,%s' % (journal_id,) for journal_id in existing_journals.ids])
        #     self.env['ir.property'].sudo().search(
        #         [('value_reference', 'in', prop_values)]
        #     ).unlink()
        #
        #     # delete account, journal, tax, fiscal position and reconciliation model
        #     models_to_delete = ['account.reconcile.model', 'account.fiscal.position', 'account.move.line', 'account.move', 'account.journal', 'account.tax', 'account.group']
        #     for model in models_to_delete:
        #         res = self.env[model].sudo().search([('company_id', '=', company.id)])
        #         if len(res):
        #             res.with_context(force_delete=True).unlink()
        #     existing_accounts.unlink()

        company.write({'currency_id': self.currency_id.id,
                       'anglo_saxon_accounting': self.use_anglo_saxon,
                       'account_storno': self.use_storno_accounting,
                       'bank_account_code_prefix': self.bank_account_code_prefix,
                       'cash_account_code_prefix': self.cash_account_code_prefix,
                       'transfer_account_code_prefix': self.transfer_account_code_prefix,
                       'chart_template_id': self.id
        })

        #set the coa currency to active
        self.currency_id.write({'active': True})

        # When we install the CoA of first company, set the currency to price types and pricelists
        if company.id == 1:
            for reference in ['product.list_price', 'product.standard_price', 'product.list0']:
                try:
                    tmp2 = self.env.ref(reference).write({'currency_id': self.currency_id.id})
                except ValueError:
                    pass

        # Set the fiscal country before generating taxes in case the company does not have a country_id set yet
        if self.country_id:
            # If this CoA is made for only one country, set it as the fiscal country of the company.
            company.account_fiscal_country_id = self.country_id
        elif not company.account_fiscal_country_id:
            company.account_fiscal_country_id = self.env.ref('base.us')

        # Install all the templates objects and generate the real objects
        acc_template_ref, taxes_ref = self._install_template(company, code_digits=self.code_digits)

        # Set default cash discount write-off accounts
        if not company.account_journal_early_pay_discount_loss_account_id:
            company.account_journal_early_pay_discount_loss_account_id = self._create_cash_discount_loss_account(
                company, self.code_digits)
        if not company.account_journal_early_pay_discount_gain_account_id:
            company.account_journal_early_pay_discount_gain_account_id = self._create_cash_discount_gain_account(
                company, self.code_digits)

        # Set default cash difference account on company
        if not company.account_journal_suspense_account_id:
            company.account_journal_suspense_account_id = self._create_liquidity_journal_suspense_account(company, self.code_digits)

        if not company.account_journal_payment_debit_account_id:
            company.account_journal_payment_debit_account_id = self.env['account.account'].create({
                'name': _("Outstanding Receipts"),
                'code': self.env['account.account']._search_new_account_code(company, self.code_digits, company.bank_account_code_prefix or ''),
                'reconcile': True,
                'account_type': 'asset_current',
                'company_id': company.id,
            })

        if not company.account_journal_payment_credit_account_id:
            company.account_journal_payment_credit_account_id = self.env['account.account'].create({
                'name': _("Outstanding Payments"),
                'code': self.env['account.account']._search_new_account_code(company, self.code_digits, company.bank_account_code_prefix or ''),
                'reconcile': True,
                'account_type': 'asset_current',
                'company_id': company.id,
            })

        if not company.default_cash_difference_expense_account_id:
            company.default_cash_difference_expense_account_id = self.env['account.account'].create({
                'name': _('Cash Difference Loss'),
                'code': self.env['account.account']._search_new_account_code(company, self.code_digits, '999'),
                'account_type': 'expense',
                'tag_ids': [(6, 0, self.env.ref('account.account_tag_investing').ids)],
                'company_id': company.id,
            })

        if not company.default_cash_difference_income_account_id:
            company.default_cash_difference_income_account_id = self.env['account.account'].create({
                'name': _('Cash Difference Gain'),
                'code': self.env['account.account']._search_new_account_code(company, self.code_digits, '999'),
                'account_type': 'income_other',
                'tag_ids': [(6, 0, self.env.ref('account.account_tag_investing').ids)],
                'company_id': company.id,
            })

        # Set the transfer account on the company
        company.transfer_account_id = self.env['account.account'].search([
            ('code', '=like', self.transfer_account_code_prefix + '%'), ('company_id', '=', company.id)], limit=1)

        # Create Bank journals
        self._create_bank_journals(company, acc_template_ref)

        # Create the current year earning account if it wasn't present in the CoA
        company.get_unaffected_earnings_account()

        # set the default taxes on the company
        company.account_sale_tax_id = self.env['account.tax'].search([('type_tax_use', 'in', ('sale', 'all')), ('company_id', '=', company.id)], limit=1).id
        company.account_purchase_tax_id = self.env['account.tax'].search([('type_tax_use', 'in', ('purchase', 'all')), ('company_id', '=', company.id)], limit=1).id

        return {}

```


5  


![img_2.png](img_2.png)


```

    def write(self, values):
        #restrict the closing of FY if there are still unposted entries
        self._validate_fiscalyear_lock(values)

        # Reflect the change on accounts
        for company in self:
            if values.get('bank_account_code_prefix'):
                new_bank_code = values.get('bank_account_code_prefix') or company.bank_account_code_prefix
                # company.reflect_code_prefix_change(company.bank_account_code_prefix, new_bank_code)

            if values.get('cash_account_code_prefix'):
                new_cash_code = values.get('cash_account_code_prefix') or company.cash_account_code_prefix
                # company.reflect_code_prefix_change(company.cash_account_code_prefix, new_cash_code)

            #forbid the change of currency_id if there are already some accounting entries existing
            if 'currency_id' in values and values['currency_id'] != company.currency_id.id:
                if self.env['account.move.line'].sudo().search([('company_id', '=', company.id)]):
                    raise UserError(_('You cannot change the currency of the company since some journal items already exist'))

        return super(ResCompany, self).write(values)

```

# Step 3
Refer  : https://pypi.org/project/odoo-openupgrade-wizard/

Create a virtual environment, activate it and install odoo-openupgrade-wizard using given below line :

```
pip install odoo-openupgrade-wizard
```

Using the given below commands take back up & restore from the servers or use suitable clients 

eg : DBeaver / Pg Admin
```
sudo -u postgres pg_dump -F c -b -v -f plant_research_backup.dump PlantResearch
sudo -u postgres pg_restore -d plant_research -v plant_research_backup.dump

```

Restore the Database to be migrated using below commands

Refer this link for more options : https://gitlab.com/odoo-openupgrade-wizard/odoo-openupgrade-wizard/#command-restoredb

**Instead of "odoo-openupgrade-wizard" you can use "oow"**

```
oow restoredb \
  --database plant_research \
  --database-path ./postgres_data/restore/backup.sql \
  --database-format p \
  --filestore-path ./postgres_data/restore/PlantResearch \
--filestore-format d

```

Now the db is restored in Postgres container in the given name "plant_research".

# Step 4

Refer : https://gitlab.com/odoo-openupgrade-wizard/odoo-openupgrade-wizard/#command-upgrade

Execute given below command


```

oow upgrade --database plant_research

```

This will execute migration of db "plant_research" through the different versions.

#### **Optional Arguments**

1. You can add --first-step 2 to start at the second step.
2. You can add --last-step 3 to end at the third step.

eg : Here 12.0 to 16.0

# Step 5 : optional

Refer : https://gitlab.com/odoo-openupgrade-wizard/odoo-openupgrade-wizard/#command-copydb

To take db copy

```
oow copydb --source plant_research --dest plant_research_v13.0

```


# Step 6

Refer : https://gitlab.com/odoo-openupgrade-wizard/odoo-openupgrade-wizard/#command-dumpdb

Taking Database backups

```
oow dumpdb\
    --database plant_research\
    --database-path ./postgres_data/backup/dump.sql\
    --database-format p \
    --filestore-path ./postgres_data/backup/filestore\
    --filestore-format d

```

# Step 7 : Pre-RGS mapping steps

Once migration is done at step 4 , here we need to perform some manual things.

1) Restore the database in CURQ 16 instance.

# **Master password is `Securitybreach@34`**

2) Install `l10n_nl_rgs_usability` module
3) We need to install RGS fiscal localization other than current one.

The field to change localization will be invisible since we have journal entries.

Remove attrs option from the view `res.config.settings.view.form.inherit.account` , there by you can again select another Fiscal Localisation module :
```
attrs="{'invisible': [('has_accounting_entries','!=',False)]}"
```
4) Remove SQL constrain  : `code_company_uniq`

 ```_sql_constraints = [
        ('code_company_uniq', 'unique (company_id, code)', 'Journal codes must be unique per company.'),
    ]
```
5) Do the ***step 2*** if it is not done in CURQ 16 instance.

6) Now install RGS localisation

7) Import the bank accounts from the account_import.xlsx  from sheet name `accounts to import` : there will be 4 accounts to import
   
![img_6.png](img_6.png)

# Step 8 : RGS mapping scripts

1) Run the scripts in ./scripts_rgs in the folders orders itself.Read those scripts carefully.

```
conn = psycopg2.connect(
    database="plant_research",
    user="odoo",
    password="root",
    host="localhost", # use ip of docker instance if postgres is in docker
    port="5432"
)
```
```
database = <name of the databse where you want to run the script>
user = <db user>
password = <db password>
host = <use ip of docker instance if postgres is in docker or localhost(127.0.0.1)>
port = <db port>
    
```
Use `docker inspect -f '{{.NetworkSettings.Networks.bridge.IPAddress}}' <container name / container id>` to get the IP.

2) Now you can revert back the **step 2** 
3) Install these modules :  account_install,container_install,crm_install,hr_install,l10n_nl_hr_install,project_install,sale_install
4) Now database is in CURQ 16 stage

# Step 9 : CURQ 16.0 to CURQ 18.0

1) Using CURQ upgrader upgrade CURQ 16.0 to CURQ 18.0

# Step 10 : Post-RGS mapping scripts

1) Run the scripts in folder ./scripts_post_rgs in the files order.
    steps in folder "1_delete_existing_records" first and then "2_other_corrections_by_ivo"

Use the below given command to run scripts in odoo shell , make sure  to use  `env.cr.commit()` at the end of code to reflect changes in database

```
docker compose exec -T odoo odoo shell -c /etc/odoo/odoo.conf -d <db_name> < <script path>

```
```
eg: docker compose exec -T odoo odoo shell -c /etc/odoo/odoo.conf -d plant_research < test.py
```