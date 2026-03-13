from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from rest_framework.routers import DefaultRouter
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView, SpectacularRedocView
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from tracker import views as tv

router = DefaultRouter()
router.register(r'teams', tv.TeamViewSet, basename='team')
router.register(r'projects', tv.ProjectViewSet, basename='project')
router.register(r'tasks', tv.TaskViewSet, basename='task')
router.register(r'subtasks', tv.SubtaskViewSet, basename='subtask')
router.register(r'time-entries', tv.TimeEntryViewSet, basename='timeentry')
router.register(r'tags', tv.TagViewSet, basename='tag')

urlpatterns = [
    # Redirect root -> Swagger
    path('', RedirectView.as_view(url='/api/schema/swagger-ui/', permanent=False)),

    path('admin/', admin.site.urls),

    # Auth
    path('api/auth/login/', TokenObtainPairView.as_view(), name='token_login'),
    path('api/auth/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/auth/register/', tv.RegisterAPIView.as_view(), name='auth_register'),

    # API
    path('api/', include(router.urls)),

    # Analytics
    path('api/analytics/summary/', tv.AnalyticsSummaryAPIView.as_view(), name='analytics_summary'),
    path('api/analytics/burndown/', tv.BurndownAPIView.as_view(), name='analytics_burndown'),

    # ICS calendar (public, no JWT)
    path('api/calendar/ics/', tv.CalendarICSView.as_view(), name='calendar_ics'),

    # OpenAPI
    path('api/schema/', SpectacularAPIView.as_view(), name='schema'),
    path('api/schema/swagger-ui/', SpectacularSwaggerView.as_view(url_name='schema'), name='swagger-ui'),
    path('api/schema/redoc/', SpectacularRedocView.as_view(url_name='schema'), name='redoc'),
]
