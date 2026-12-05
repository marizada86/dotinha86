import django.db.models.deletion
import django.utils.timezone
from django.conf import settings
from django.db import migrations, models


def create_panel_groups(apps, schema_editor):
    database = schema_editor.connection.alias
    groups = apps.get_model("auth", "Group").objects.using(database)
    permissions = apps.get_model("auth", "Permission").objects.using(database)
    types = apps.get_model("contenttypes", "ContentType").objects.using(database)
    moderation = (("chatreport", "view_chatreport", "Can view chat report"),
                  ("chatreport", "change_chatreport", "Can change chat report"))
    operations = (("pilotoperation", "view_pilotoperation", "Can view pilot operation"),)
    accounts = (("accountrolechange", "manage_panel_accounts", "Can manage Dotinha86 panel account roles"),)
    for name, grants in (("Dotinha86 · Admin", accounts + moderation + operations),
                         ("Dotinha86 · Moderador", moderation), ("Dotinha86 · Operador", operations)):
        group, _ = groups.get_or_create(name=name)
        for model, codename, label in grants:
            content_type, _ = types.get_or_create(app_label="game", model=model)
            permission, _ = permissions.get_or_create(content_type=content_type, codename=codename, defaults={"name": label})
            group.permissions.add(permission)


class Migration(migrations.Migration):
    dependencies = [
        ("game", "0045_pilotoperation"),
        ("auth", "0012_alter_user_first_name_max_length"),
    ]

    operations = [
        migrations.CreateModel(
            name="AccountRoleChange",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("before", models.JSONField()),
                ("after", models.JSONField()),
                ("reason", models.CharField(max_length=200)),
                ("created", models.DateTimeField(default=django.utils.timezone.now)),
                ("actor", models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL,
                                            related_name="panel_role_changes", to=settings.AUTH_USER_MODEL)),
                ("target", models.ForeignKey(null=True, on_delete=django.db.models.deletion.SET_NULL,
                                             related_name="role_changes", to="game.player")),
            ],
            options={"default_permissions": (), "permissions": [("manage_panel_accounts", "Can manage Dotinha86 panel account roles")]},
        ),
        migrations.RunPython(create_panel_groups, migrations.RunPython.noop),
    ]
