from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import Group

from .models import Usuario


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):

    model = Usuario

    list_display = (
        "username",
        "email",
        "first_name",
        "last_name",
        "is_staff",
        "is_active",
    )

    search_fields = (
        "username",
        "email",
        "first_name",
        "last_name",
    )

    list_filter = (
        "is_active",
        "is_staff",
        "is_superuser",
        "groups",
    )

    # No permitir registros desde Django Admin.

    def has_add_permission(self, request):

        return False

    # No permitir cambios directos.

    def has_change_permission(
        self,
        request,
        obj=None
    ):

        return False

    # No permitir eliminaciones físicas.

    def has_delete_permission(
        self,
        request,
        obj=None
    ):

        return False

    # Deshabilitar acciones masivas.

    def get_actions(self, request):

        return {}


# Los roles se administran mediante crear_roles
# y los servicios de la aplicación.

if admin.site.is_registered(Group):

    admin.site.unregister(Group)
