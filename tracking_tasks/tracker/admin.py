from django.contrib import admin
from .models import Team, Project, Task, Subtask, TimeEntry, Tag

@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ('id','name','webhook_url')
    search_fields = ('name',)
    filter_horizontal = ('members',)

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('id','name','team','owner','created_at')
    search_fields = ('name','description','team__name','owner__username')

@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ('id','name','color')
    search_fields = ('name',)

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('id','title','project','status','estimate_minutes','due_date','created_at','completed_at')
    search_fields = ('title','project__name')
    list_filter = ('status','due_date','created_at')
    filter_horizontal = ('assignees','tags')

@admin.register(Subtask)
class SubtaskAdmin(admin.ModelAdmin):
    list_display = ('id','title','task','status','created_at','completed_at')
    search_fields = ('title','task__title')
    list_filter = ('status','created_at')

@admin.register(TimeEntry)
class TimeEntryAdmin(admin.ModelAdmin):
    list_display = ('id','task','user','minutes','is_pomodoro','started_at','created_at')
    search_fields = ('task__title','user__username')
    list_filter = ('is_pomodoro','started_at')
