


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

env.cr.commit()