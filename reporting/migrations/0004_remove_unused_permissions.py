from django.db import migrations


def remove_unused_permissions(apps, schema_editor):
    Permission = apps.get_model("auth", "Permission")
    core_models = [model._meta.model_name for model in apps.get_app_config("core").get_models()]
    Permission.objects.filter(
        content_type__app_label="core",
        codename__in=[f"add_{name}" for name in core_models],
    ).delete()
    Permission.objects.filter(
        content_type__app_label="reporting",
        content_type__model="auditlog",
        codename__in=["add_auditlog", "change_auditlog", "delete_auditlog"],
    ).delete()
    Permission.objects.filter(
        content_type__app_label="reporting",
        content_type__model="report",
        codename="view_report",
    ).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0002_alter_person_options_alter_personaddress_options_and_more"),
        ("reporting", "0003_alter_auditlog_options_alter_report_options"),
    ]

    operations = [
        migrations.RunPython(remove_unused_permissions, migrations.RunPython.noop),
    ]
