from rest_framework import permissions

class BaseRolePermission(permissions.BasePermission):
    """
    Base class for role-based permissions.
    Expects a `required_roles` attribute on subclasses.
    """
    required_roles = []

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return request.user.role in self.required_roles

class IsStudent(BaseRolePermission):
    required_roles = ['STUDENT', 'CONTRIBUTOR', 'MODERATOR', 'TEACHER', 'ADMIN']

class IsContributor(BaseRolePermission):
    required_roles = ['CONTRIBUTOR', 'MODERATOR', 'TEACHER', 'ADMIN']

class IsModerator(BaseRolePermission):
    required_roles = ['MODERATOR', 'TEACHER', 'ADMIN']

class IsAdmin(BaseRolePermission):
    required_roles = ['ADMIN']

class IsTeacher(permissions.BasePermission):
    """
    Allows access only to authenticated users with the 'TEACHER' role.
    """
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.role == 'TEACHER')
