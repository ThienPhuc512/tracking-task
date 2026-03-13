from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Team, Project, Task, Subtask, TimeEntry, Tag

User = get_user_model()

class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=6)
    class Meta:
        model = User
        fields = ("username", "email", "password")
        extra_kwargs = {'email': {'required': False, 'allow_blank': True}}
    def create(self, validated_data):
        return User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email', ''),
            password=validated_data['password']
        )

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ("id", "username", "email")

class TeamSerializer(serializers.ModelSerializer):
    members = UserSerializer(many=True, read_only=True)
    member_ids = serializers.PrimaryKeyRelatedField(
        many=True, write_only=True, queryset=User.objects.all(), source='members'
    )
    webhook_url = serializers.URLField(required=False, allow_blank=True)
    class Meta:
        model = Team
        fields = ("id", "name", "members", "member_ids", "webhook_url")

class TagSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tag
        fields = ("id", "name", "color")

class ProjectSerializer(serializers.ModelSerializer):
    team = serializers.PrimaryKeyRelatedField(queryset=Team.objects.all())
    owner = UserSerializer(read_only=True)
    owner_id = serializers.PrimaryKeyRelatedField(write_only=True, queryset=User.objects.all(), source='owner')
    class Meta:
        model = Project
        fields = ("id", "team", "name", "description", "owner", "owner_id", "created_at")

class TaskSerializer(serializers.ModelSerializer):
    project = serializers.PrimaryKeyRelatedField(queryset=Project.objects.all())
    assignees = UserSerializer(many=True, read_only=True)
    assignee_ids = serializers.PrimaryKeyRelatedField(
        many=True, write_only=True, queryset=User.objects.all(), source='assignees', required=False
    )
    tags = TagSerializer(many=True, read_only=True)
    tag_ids = serializers.PrimaryKeyRelatedField(
        many=True, write_only=True, queryset=Tag.objects.all(), source='tags', required=False
    )
    class Meta:
        model = Task
        fields = (
            "id","project","title","description","status",
            "assignees","assignee_ids",
            "estimate_minutes","due_date",
            "tags","tag_ids",
            "created_at","completed_at"
        )

class SubtaskSerializer(serializers.ModelSerializer):
    task = serializers.PrimaryKeyRelatedField(queryset=Task.objects.all())
    class Meta:
        model = Subtask
        fields = ("id","task","title","status","created_at","completed_at")

class TimeEntrySerializer(serializers.ModelSerializer):
    task = serializers.PrimaryKeyRelatedField(queryset=Task.objects.all())
    user = UserSerializer(read_only=True)
    user_id = serializers.PrimaryKeyRelatedField(write_only=True, queryset=User.objects.all(), source='user')
    class Meta:
        model = TimeEntry
        fields = ("id","task","user","user_id","minutes","is_pomodoro","started_at","created_at")
