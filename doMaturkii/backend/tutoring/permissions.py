from rest_framework import permissions


class IsTutorOrAdminOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow the tutoring announcement creator (tutor) to edit/delete their announcement.
    Admins can also edit/delete any announcement.
    """

    def has_object_permission(self, request, view, obj):
        # Read permissions for any request
        if request.method in permissions.SAFE_METHODS:
            return True

        # Admins can edit/delete any announcement
        if (request.user and
            request.user.is_authenticated and
            hasattr(request.user, 'user_type') and
            request.user.user_type == 'admin'):
            return True

        # Write permissions only to the tutor who created the announcement
        return obj.tutor == request.user
