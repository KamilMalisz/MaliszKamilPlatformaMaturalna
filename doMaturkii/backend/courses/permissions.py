from rest_framework import permissions

class IsTeacherOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow teachers to create/edit courses.
    Students and anonymous users can only view courses.
    """
    
    def has_permission(self, request, view):
        print(f"DEBUG: IsTeacherOrReadOnly permission check")
        print(f"DEBUG: Method: {request.method}")
        print(f"DEBUG: User: {request.user}")
        print(f"DEBUG: User authenticated: {request.user.is_authenticated if request.user else 'None'}")
        if request.user and request.user.is_authenticated:
            print(f"DEBUG: User type: {getattr(request.user, 'user_type', 'NO USER_TYPE ATTRIBUTE')}")
        
        # Allow read permissions for any request (GET, HEAD, OPTIONS)
        if request.method in permissions.SAFE_METHODS:
            return True
        
        # Write permissions are only allowed to authenticated teachers and admins
        result = (request.user and
                request.user.is_authenticated and
                hasattr(request.user, 'user_type') and
                request.user.user_type in ['teacher', 'admin'])
        print(f"DEBUG: Permission result: {result}")
        return result

class IsTeacher(permissions.BasePermission):
    """
    Custom permission to only allow teachers and admins.
    """

    def has_permission(self, request, view):
        return (request.user and
                request.user.is_authenticated and
                hasattr(request.user, 'user_type') and
                request.user.user_type in ['teacher', 'admin'])

class IsCourseTeacherOrReadOnly(permissions.BasePermission):
    """
    Custom permission to only allow the course creator (teacher) to edit/delete their course.
    Admins can also edit/delete any course.
    """

    def has_object_permission(self, request, view, obj):
        # Read permissions for any request
        if request.method in permissions.SAFE_METHODS:
            return True

        # Admins can edit/delete any course
        if (request.user and
            request.user.is_authenticated and
            hasattr(request.user, 'user_type') and
            request.user.user_type == 'admin'):
            return True

        # Write permissions only to the teacher who created the course
        return obj.teacher == request.user