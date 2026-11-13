DELETE FROM ir_model_relation
WHERE model = (
    SELECT res_id
    FROM ir_model_data
    WHERE module = 'hr_holidays'
      AND name = 'model_hr_holidays_summary_dept'
      AND model = 'ir.model'
);

DELETE FROM ir_model_relation
WHERE model IN (
    SELECT res_id
    FROM ir_model_data
    WHERE module = 'account_financial_report'
      AND name IN ('model_aged_partner_balance_wizard','model_report_trial_balance_account','model_report_trial_balance','model_report_open_items','model_report_journal_ledger','model_report_general_ledger','model_report_aged_partner_balance')
      AND model = 'ir.model'
);


DELETE FROM ir_model_relation
WHERE model IN (
    SELECT res_id
    FROM ir_model_data
    WHERE module = 'sale_timesheet'
      AND name IN ('model_project_task_assign_sale')
      AND model = 'ir.model'
);

--UPDATE ir_attachment SET store_fname = '' WHERE res_model= 'account.invoice.import.wizard' AND store_fname IS NULL;

DELETE FROM ir_attachment WHERE res_model = 'account.invoice.import.wizard' AND store_fname IS NULL AND db_datas IS NULL;


UPDATE res_company SET timesheet_sheet_review_policy = 'hr_manager';
UPDATE res_config_settings SET timesheet_sheet_review_policy = 'hr_manager';

UPDATE hr_timesheet_sheet SET review_policy = 'hr_manager' WHERE review_policy = 'direct_manager';



