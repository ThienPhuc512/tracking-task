from django.db.models import Sum, Q
from django.utils import timezone
from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema, OpenApiParameter
from django.core.mail import send_mail
from django.contrib.auth import get_user_model
from django.http import HttpResponse

from .models import Team, Project, Task, Subtask, TimeEntry, Tag
from .serializers import (
    RegisterSerializer, TeamSerializer, ProjectSerializer,
    TaskSerializer, SubtaskSerializer, TimeEntrySerializer,
    TagSerializer
)
from .utils import send_team_webhook

User = get_user_model()

class RegisterAPIView(APIView):
    permission_classes = [permissions.AllowAny]
    @extend_schema(request=RegisterSerializer, responses={201: None})
    def post(self, request):
        s = RegisterSerializer(data=request.data)
        if s.is_valid():
            s.save()
            return Response({"detail": "Đăng ký thành công!"}, status=status.HTTP_201_CREATED)
        return Response(s.errors, status=status.HTTP_400_BAD_REQUEST)

class IsAuthenticated(permissions.IsAuthenticated): pass

class TeamViewSet(viewsets.ModelViewSet):
    serializer_class = TeamSerializer
    permission_classes = [IsAuthenticated]
    queryset = Team.objects.all().prefetch_related('members')

class ProjectViewSet(viewsets.ModelViewSet):
    serializer_class = ProjectSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = Project.objects.select_related('team','owner')
        user = self.request.user
        if user.is_staff:
            return qs
        return qs.filter(team__members=user)

    def perform_create(self, serializer):
        return serializer.save()

class TaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = Task.objects.select_related('project','project__team').prefetch_related('assignees','tags')
        user = self.request.user
        if user.is_staff:
            return qs
        return qs.filter(Q(project__team__members=user) | Q(assignees=user)).distinct()

    def perform_create(self, serializer):
        task = serializer.save()
        # Email notify on create
        recipients = list(task.assignees.values_list('email', flat=True))
        if task.project.owner.email:
            recipients.append(task.project.owner.email)
        recipients = [r for r in recipients if r]
        if recipients:
            send_mail(
                subject=f"[Tracking] Task created: {task.title}",
                message=f"Task '{task.title}' has been created in project '{task.project.name}'.",
                from_email=None,
                recipient_list=recipients,
                fail_silently=True
            )
        # Team webhook
        send_team_webhook(task.project.team, f":sparkles: New task: *{task.title}* in project *{task.project.name}*")
        return task

    def perform_update(self, serializer):
        old = Task.objects.get(pk=self.kwargs['pk'])
        task = serializer.save()
        if old.status != 'done' and task.status == 'done':
            recipients = list(task.assignees.values_list('email', flat=True))
            if task.project.owner.email:
                recipients.append(task.project.owner.email)
            recipients = [r for r in recipients if r]
            if recipients:
                send_mail(
                    subject=f"[Tracking] Task completed: {task.title}",
                    message=f"Task '{task.title}' in project '{task.project.name}' has been completed.",
                    from_email=None,
                    recipient_list=recipients,
                    fail_silently=True
                )
            # Team webhook
            send_team_webhook(task.project.team, f":white_check_mark: Completed: *{task.title}* in project *{task.project.name}*")
        return task

class SubtaskViewSet(viewsets.ModelViewSet):
    serializer_class = SubtaskSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = Subtask.objects.select_related('task','task__project','task__project__team')
        user = self.request.user
        if user.is_staff:
            return qs
        return qs.filter(Q(task__project__team__members=user) | Q(task__assignees=user)).distinct()

class TimeEntryViewSet(viewsets.ModelViewSet):
    serializer_class = TimeEntrySerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = TimeEntry.objects.select_related('task','task__project','user')
        user = self.request.user
        if user.is_staff:
            return qs
        return qs.filter(Q(user=user) | Q(task__project__team__members=user)).distinct()

class TagViewSet(viewsets.ModelViewSet):
    serializer_class = TagSerializer
    permission_classes = [IsAuthenticated]
    queryset = Tag.objects.all()

class AnalyticsSummaryAPIView(APIView):
    permission_classes = [IsAuthenticated]
    @extend_schema(
        parameters=[
            OpenApiParameter(name='from', description='YYYY-MM-DD', required=False, type=str),
            OpenApiParameter(name='to', description='YYYY-MM-DD', required=False, type=str),
            OpenApiParameter(name='project', description='Project ID', required=False, type=int),
            OpenApiParameter(name='user', description='User ID', required=False, type=int),
            OpenApiParameter(name='tag', description='Tag ID', required=False, type=int),
        ]
    )
    def get(self, request):
        qs = TimeEntry.objects.all()
        date_from = request.query_params.get('from')
        date_to = request.query_params.get('to')
        project = request.query_params.get('project')
        user_id = request.query_params.get('user')
        tag = request.query_params.get('tag')

        if date_from:
            qs = qs.filter(started_at__date__gte=date_from)
        if date_to:
            qs = qs.filter(started_at__date__lte=date_to)
        if project:
            qs = qs.filter(task__project_id=project)
        if user_id:
            qs = qs.filter(user_id=user_id)
        if tag:
            qs = qs.filter(task__tags__id=tag)

        total_minutes = qs.aggregate(total=Sum('minutes'))['total'] or 0

        by_user = qs.values('user__id','user__username').annotate(minutes=Sum('minutes')).order_by('-minutes')[:20]
        by_project = qs.values('task__project_id','task__project__name').annotate(minutes=Sum('minutes')).order_by('-minutes')[:20]
        by_tag = qs.values('task__tags__id','task__tags__name').annotate(minutes=Sum('minutes')).order_by('-minutes')[:20]

        def norm(v): return [{
            "id": i.get('user__id') or i.get('task__project_id') or i.get('task__tags__id'),
            "name": i.get('user__username') or i.get('task__project__name') or i.get('task__tags__name'),
            "minutes": i['minutes']
        } for i in v if i.get('minutes')]

        return Response({
            "total_minutes": total_minutes,
            "by_user": norm(by_user),
            "by_project": norm(by_project),
            "by_tag": norm(by_tag),
        })

class BurndownAPIView(APIView):
    permission_classes = [IsAuthenticated]
    @extend_schema(parameters=[
        OpenApiParameter(name='project', description='Project ID', required=True, type=int),
        OpenApiParameter(name='days', description='Số ngày gần đây (mặc định 14)', required=False, type=int),
    ])
    def get(self, request):
        try:
            project_id = int(request.query_params.get('project'))
        except (TypeError, ValueError):
            return Response({"detail":"Missing project parameter"}, status=400)
        days = int(request.query_params.get('days', 14))

        project = Project.objects.get(pk=project_id)
        total_estimate = (project.tasks.aggregate(s=Sum('estimate_minutes'))['s'] or 0)

        end = timezone.now().date()
        start = end - timezone.timedelta(days=days-1)

        series = []
        cumulative = 0
        for n in range(days):
            d = start + timezone.timedelta(days=n)
            m = (TimeEntry.objects
                 .filter(task__project=project, started_at__date=d)
                 .aggregate(s=Sum('minutes'))['s'] or 0)
            cumulative += m
            remaining = max(total_estimate - cumulative, 0)
            series.append({"date": d.strftime("%Y-%m-%d"), "remaining_minutes": remaining})
        return Response({
            "project": {"id": project.id, "name": project.name},
            "total_estimate_minutes": total_estimate,
            "days": days,
            "series": series
        })

class CalendarICSView(APIView):
    permission_classes = [permissions.AllowAny]  # PUBLIC, no JWT
    @extend_schema(parameters=[
        OpenApiParameter(name='user', description='User ID để lấy due_date task', required=True, type=int),
        OpenApiParameter(name='days', description='Số ngày tương lai (mặc định 60)', required=False, type=int),
    ])
    def get(self, request):
        try:
            user_id = int(request.query_params.get('user'))
        except (TypeError, ValueError):
            return Response({"detail":"Missing user"}, status=400)
        days = int(request.query_params.get('days', 60))
        today = timezone.now().date()

        qs = (Task.objects
              .filter(assignees__id=user_id, due_date__isnull=False,
                      due_date__gte=today - timezone.timedelta(days=7),
                      due_date__lte=today + timezone.timedelta(days=days))
              .select_related('project','project__team')
              .order_by('due_date','id')
        )

        lines = [
            "BEGIN:VCALENDAR",
            "VERSION:2.0",
            "PRODID:-//UIT Demo//Tracking//EN",
        ]
        for t in qs:
            dt = t.due_date.strftime("%Y%m%d")
            uid = f"task-{t.id}@tracking.local"
            summary = f"{t.title} [{t.project.name}]"
            lines += [
                "BEGIN:VEVENT",
                f"UID:{uid}",
                f"DTSTART;VALUE=DATE:{dt}",
                f"DTEND;VALUE=DATE:{dt}",
                f"SUMMARY:{summary}",
                "END:VEVENT",
            ]
        lines.append("END:VCALENDAR")
        return HttpResponse("\r\n".join(lines), content_type="text/calendar")
