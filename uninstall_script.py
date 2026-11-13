# Define your list or tuple of module technical names
modules_to_uninstall = ["sale_management", "account", "crm", "website", "stock", "project", "mrp", "hr", "mail", "contacts"]

# Find the modules in the database
modules = env["ir.module.module"].search([("name", "in", modules_to_uninstall)])

if modules:
    print(f"Found {len(modules)} modules to uninstall: {modules.mapped('name')}")

    # Mark the modules for uninstallation
    modules.button_immediate_uninstall()

    # Commit the changes to the database
    env.cr.commit()
    print("Uninstallation completed and database changes committed.")
else:
    print("No matching modules found to uninstall.")
