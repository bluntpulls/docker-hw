from django.contrib.auth.models import Group
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import User

ROLE_TO_GROUP = {
    User.Role.USER: "Viewers",
    User.Role.EDITOR: "Editors",
    User.Role.MODERATOR: "Moderators",
}


@receiver(post_save, sender=User)
def assign_group_by_role(sender, instance, created, **kwargs):
    group_name = ROLE_TO_GROUP.get(instance.role)
    if not group_name:
        return
    try:
        group = Group.objects.get(name=group_name)
    except Group.DoesNotExist:
        return

    role_groups = Group.objects.filter(name__in=ROLE_TO_GROUP.values())
    instance.groups.remove(*role_groups)
    instance.groups.add(group)
