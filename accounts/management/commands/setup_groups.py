from django.contrib.auth.models import Group, Permission
from django.core.management.base import BaseCommand

from accounts.models import User

GROUP_PERMISSIONS = {
    "Viewers": [
        "accounts.can_view_dashboard",
    ],
    "Editors": [
        "accounts.can_view_dashboard",
        "accounts.can_publish_articles",
    ],
    "Moderators": [
        "accounts.can_view_dashboard",
        "accounts.can_publish_articles",
        "accounts.can_moderate_content",
    ],
}


class Command(BaseCommand):
    help = "Create default auth groups and assign custom permissions"

    def handle(self, *args, **options):
        for group_name, perm_keys in GROUP_PERMISSIONS.items():
            group, created = Group.objects.get_or_create(name=group_name)
            perms = []
            for key in perm_keys:
                app_label, codename = key.split(".", 1)
                try:
                    permission = Permission.objects.get(
                        content_type__app_label=app_label,
                        codename=codename,
                    )
                except Permission.DoesNotExist:
                    self.stderr.write(self.style.ERROR(f"Missing permission: {key}"))
                    continue
                perms.append(permission)

            group.permissions.set(perms)
            action = "Created" if created else "Updated"
            self.stdout.write(
                self.style.SUCCESS(f"{action} group '{group_name}' with {len(perms)} permission(s)")
            )

        role_to_group = {
            User.Role.USER: "Viewers",
            User.Role.EDITOR: "Editors",
            User.Role.MODERATOR: "Moderators",
        }
        synced = 0
        for user in User.objects.all():
            group_name = role_to_group.get(user.role)
            if not group_name:
                continue
            group = Group.objects.get(name=group_name)
            if not user.groups.filter(pk=group.pk).exists():
                user.groups.add(group)
                synced += 1

        self.stdout.write(self.style.SUCCESS(f"Synced groups for {synced} user(s)"))
