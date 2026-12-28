-- I just updated the administrator's password to 'admin'.You can change as you wish. or kept commented if you don't want to change it.

UPDATE res_users SET login = 'admin', password = 'admin'  where id = 2;

-- Fix: Set noupdate=True for all company-generated account records from l10n_nl
-- These records (pattern: <company_id>_<template_id>) are auto-generated and should
-- never be cleaned up by _process_end


UPDATE ir_model_data
SET noupdate = True
WHERE module = 'l10n_nl'
  AND model = 'account.account'
  AND noupdate = False;

