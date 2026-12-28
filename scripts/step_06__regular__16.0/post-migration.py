import base64
import logging
import os

_logger = logging.getLogger(__name__)
_logger.info("Executing post-migration.py script...")

env = env  # noqa: F821

# ---------------------------------------------------------------------------
# Fix: Restore missing payment provider images after migration.
#
# The payment_provider_data.xml ships all provider images with noupdate="1",
# so they are never refreshed during an upgrade.  After an OpenUpgrade run the
# image_128 column ends up NULL for most providers.  We reload every icon
# directly from the module's static/description/icon.png file.
# ---------------------------------------------------------------------------

# Map: XML-id suffix  ->  module that owns the icon file
PROVIDER_ICON_MAP = {
    "payment_provider_adyen":            "payment_adyen",
    "payment_provider_aps":              "payment_aps",
    "payment_provider_asiapay":          "payment_asiapay",
    "payment_provider_authorize":        "payment_authorize",
    "payment_provider_buckaroo":         "payment_buckaroo",
    "payment_provider_demo":             "payment_demo",
    "payment_provider_flutterwave":      "payment_flutterwave",
    "payment_provider_mercado_pago":     "payment_mercado_pago",
    "payment_provider_mollie":           "payment_mollie",
    "payment_provider_paypal":           "payment_paypal",
    "payment_provider_razorpay":         "payment_razorpay",
    "payment_provider_sips":             "payment_sips",
    "payment_provider_stripe":           "payment_stripe",
    # Wire Transfer & SEPA use icons from other modules
    "payment_provider_transfer":         "payment_custom",
    "payment_provider_sepa_direct_debit": None,   # uses base module icon (handled below)
    # Other providers that may exist
    "payment_provider_ogone":            "payment_ogone",
    "payment_provider_payulatam":        "payment_payulatam",
    "payment_provider_payumoney":        "payment_payumoney",
    "payment_provider_worldline":        "payment_worldline",
    "payment_provider_alipay":           "payment_alipay",
}

# Special-case: SEPA Direct Debit uses an icon from the base module
SEPA_ICON_RELATIVE = "base/static/img/icons/payment_sepa_direct_debit.png"


def _find_module_path(env, module_name):
    """Return the filesystem path of an installed Odoo module, or None."""
    import importlib
    try:
        # Try the standard odoo.addons namespace
        spec = importlib.util.find_spec(f"odoo.addons.{module_name}")
        if spec and spec.submodule_search_locations:
            return list(spec.submodule_search_locations)[0]
    except (ModuleNotFoundError, ValueError):
        pass
    # Fallback: walk addons paths known to the registry
    for addons_path in env["ir.module.module"]._get_modules_path():
        candidate = os.path.join(addons_path, module_name)
        if os.path.isdir(candidate):
            return candidate
    return None


def _read_icon_b64(module_path, icon_subpath="static/description/icon.png"):
    """Read an icon file and return its base64-encoded bytes, or None."""
    full_path = os.path.join(module_path, icon_subpath)
    if not os.path.isfile(full_path):
        # Try .svg fallback
        svg_path = full_path.replace(".png", ".svg")
        if os.path.isfile(svg_path):
            full_path = svg_path
        else:
            return None
    with open(full_path, "rb") as f:
        return base64.b64encode(f.read())


updated = 0
skipped = 0
missing = 0

for xml_id_suffix, module_name in PROVIDER_ICON_MAP.items():
    full_xml_id = f"payment.{xml_id_suffix}"

    provider = env.ref(full_xml_id, raise_if_not_found=False)
    if not provider:
        _logger.debug("Provider %s not found in this database – skipping.", full_xml_id)
        skipped += 1
        continue

    # Only patch providers whose image is missing/empty
    if provider.image_128:
        _logger.debug("Provider %s already has an image – skipping.", provider.name)
        skipped += 1
        continue

    # ----- Resolve module path -----
    if module_name is None:
        # SEPA special case: icon lives in `base`
        base_path = _find_module_path(env, "base")
        if not base_path:
            _logger.warning("Cannot locate 'base' module path for SEPA icon.")
            missing += 1
            continue
        icon_b64 = _read_icon_b64(base_path, SEPA_ICON_RELATIVE.replace("base/", ""))
    else:
        mod_path = _find_module_path(env, module_name)
        if not mod_path:
            _logger.warning("Module path not found for '%s' – cannot restore icon.", module_name)
            missing += 1
            continue
        icon_b64 = _read_icon_b64(mod_path)

    if not icon_b64:
        _logger.warning("Icon file not found for provider '%s' (module: %s).", provider.name, module_name)
        missing += 1
        continue

    provider.sudo().write({"image_128": icon_b64})
    _logger.info("Restored icon for payment provider: %s", provider.name)
    updated += 1

_logger.info(
    "Payment provider icon restore complete – updated: %d, already had image: %d, missing files: %d",
    updated, skipped, missing,
)

def unlink_modules(env):
    # Find the modules in the database
    modules = env["ir.module.module"].search([('state', "=", 'to upgrade')])

    if modules:
        print(f"Found {len(modules)} modules to uninstall: {modules.mapped('name')}")

        # Mark the modules for uninstallation
        modules.button_immediate_uninstall()

        # Commit the changes to the database
        env.cr.commit()
        print("Uninstallation completed and database changes committed.")
    else:
        print("No matching modules found to uninstall.")

unlink_modules(env)


# Drop the 2 constrains (account_journal_default_credit_account_id_fkey , account_journal_default_debit_account_id_fkey) directly from db.
env.cr.execute("ALTER TABLE public.account_journal DROP CONSTRAINT account_journal_default_credit_account_id_fkey")
env.cr.execute("ALTER TABLE public.account_journal DROP CONSTRAINT account_journal_default_debit_account_id_fkey")

env.cr.commit()
