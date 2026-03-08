from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (
    CustomUser, ClientProfile, Project, ProjectImage,
    Quotation, Inquiry, ProjectUpdate
)


class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'role', 'is_staff', 'date_joined')
    list_filter = ('role', 'is_staff', 'is_active')
    fieldsets = UserAdmin.fieldsets + (
        ('Role Information', {'fields': ('role', 'phone', 'address', 'profile_picture')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Role Information', {'fields': ('role', 'phone', 'address')}),
    )


class ClientProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'company_name', 'gst_number', 'preferred_contact_method')
    search_fields = ('user__username', 'company_name')


class ProjectImageInline(admin.TabularInline):
    model = ProjectImage
    extra = 1


class ProjectUpdateInline(admin.TabularInline):
    model = ProjectUpdate
    extra = 0
    readonly_fields = ('created_at',)


class ProjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'client', 'assigned_engineer', 'status', 'progress_percentage', 'start_date', 'expected_end_date')
    list_filter = ('status', 'start_date', 'expected_end_date')
    search_fields = ('name', 'client__username', 'location')
    inlines = [ProjectImageInline, ProjectUpdateInline]
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description', 'client', 'assigned_engineer')
        }),
        ('Location & Dates', {
            'fields': ('location', 'start_date', 'expected_end_date', 'actual_end_date')
        }),
        ('Progress Tracking', {
            'fields': ('status', 'progress_percentage', 'last_updated_by')
        }),
        ('Budget Information', {
            'fields': ('estimated_budget', 'actual_cost')
        }),
        ('Metadata', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


class QuotationAdmin(admin.ModelAdmin):
    list_display = ('id', 'client', 'title', 'estimated_amount', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('client__username', 'title', 'description')


class InquiryAdmin(admin.ModelAdmin):
    list_display = ('name', 'email', 'subject', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('name', 'email', 'subject', 'message')
    readonly_fields = ('created_at',)


class ProjectUpdateAdmin(admin.ModelAdmin):
    list_display = ('project', 'updated_by', 'new_status', 'new_progress', 'email_sent', 'created_at')
    list_filter = ('email_sent', 'created_at')
    readonly_fields = ('created_at',)


admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(ClientProfile, ClientProfileAdmin)
admin.site.register(Project, ProjectAdmin)
admin.site.register(Quotation, QuotationAdmin)
admin.site.register(Inquiry, InquiryAdmin)
admin.site.register(ProjectUpdate, ProjectUpdateAdmin)