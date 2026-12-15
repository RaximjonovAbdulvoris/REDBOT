"""One office, one explicit set of destinations."""
from bot.config import ARCHIVE_GROUP, BRAND_GROUP, DRIVER_GROUPS
import os
TASHKENT = "tashkent"
NAMANGAN = "namangan"  # Import compatibility; never offered to users.
REGION_NAMES = {TASHKENT: "Toshkent shahri"}

def get_region(context):
    context.user_data["region"] = TASHKENT
    return TASHKENT

def region_name(region):
    return REGION_NAMES[TASHKENT]

def clear_application(context):
    context.user_data.clear()
    context.user_data["region"] = TASHKENT

def driver_groups(region):
    return [x for x in DRIVER_GROUPS if x] if region == TASHKENT else []

def application_group(region, kind):
    if region != TASHKENT:
        return ""
    return BRAND_GROUP if kind == "brand" else os.environ.get("SPECTRE_GROUP", "").strip() if kind == "spectre" else ""

def archive_group(region):
    return ARCHIVE_GROUP if region == TASHKENT else ""
