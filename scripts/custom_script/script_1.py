import logging

_logger = logging.getLogger(__name__)
_logger.info("Executing post-migration.py script...")

env = env  # noqa: F821
# Define your list or tuple of module technical names



modules_to_uninstall = [
    # "partner_autocomplete",
    'project_team',  # Check needed or not ?  Not used in Curq
    'sale_timesheet_approval',  # Check needed or not ?  Not used in Curq
    'sale_timesheet_approval_sheet',  # Check needed or not ?  Not used in Curq
    'accounting_pdf_reports', # Check needed or not ? Not used in Curq
    'hr_timesheet_begin_end', # Check needed or not ? Not used in Curq
    'hr_timesheet_task_required', # Check needed or not ? Not used in Curq
    "account_bank_statement_import_camt_oca",
    "account_fiscal_year",
    'account_fiscal_year_config',
    'account_invoice_email_auto_attachment',
    'account_partner_default_account',
    'account_set_reconcilable',
    'account_type_menu',
    'auth_session_timeout',
    'bcreative_sale_sub_quote',
    'hr_timesheet_analysis',
    'hr_timesheet_custom_fields_timesheets',
    'hr_timesheet_role',
    'hr_timesheet_sheet_no_create',
    'hr_timesheet_sheet_policy_direct_manager',
    'hr_timesheet_sheet_role',
    'hr_timesheet_sheet_total',
    # 'l10n_nl_bank',
    'partner_bank_field_partner',
    'plantresearch_invoice_layout',
    'plantresearch_timesheet',
    'project_task_sub_kanban',
    'project_timeline',
    'project_timeline_task_dependency',
    "report_background",
    "web_decimal_numpad_dot",
    "web_export_view",
    "web_widget_list_group",
    "web_widget_color"]

# Find the modules in the database
modules = env["ir.module.module"].search([("name", "in", modules_to_uninstall)])

if modules:
    # Mark the modules for uninstallation
    modules.button_immediate_uninstall()
else:
    print("No matching modules found to uninstall.")

env.cr.commit()
