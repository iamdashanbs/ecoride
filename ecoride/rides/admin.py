from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User, Wallet, Transaction, Ride, RideRequest, Message, Notification

# 1. Custom User Admin
@admin.register(User)
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'role', 'points', 'is_staff')
    list_filter = ('role', 'is_staff', 'is_superuser')
    fieldsets = UserAdmin.fieldsets + (
        ('EcoRide Extra Info', {'fields': ('role', 'points')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('EcoRide Extra Info', {'fields': ('role', 'points')}),
    )

# 2. Wallet Admin
@admin.register(Wallet)
class WalletAdmin(admin.ModelAdmin):
    list_display = ('user', 'balance')
    search_fields = ('user__username',)

# 3. Transaction Admin
@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('wallet', 'transaction_type', 'amount', 'timestamp')
    list_filter = ('transaction_type', 'timestamp')
    search_fields = ('wallet__user__username',)

# 4. Ride Admin
@admin.register(Ride)
class RideAdmin(admin.ModelAdmin):
    list_display = ('driver', 'start_location', 'end_location', 'vehicle_type', 'total_trip_cost', 'current_price_per_seat', 'status', 'departure_time')
    list_filter = ('status', 'vehicle_type', 'departure_time')
    search_fields = ('start_location', 'end_location', 'driver__username')
    date_hierarchy = 'departure_time'

# 5. Ride Request Admin
@admin.register(RideRequest)
class RideRequestAdmin(admin.ModelAdmin):
    list_display = ('passenger', 'ride', 'seats_needed', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('passenger__username', 'ride__start_location')
    actions = ['approve_requests', 'reject_requests']

    def approve_requests(self, request, queryset):
        queryset.update(status='APPROVED')
    approve_requests.short_description = "Mark selected requests as Approved"

    def reject_requests(self, request, queryset):
        queryset.update(status='REJECTED')
    reject_requests.short_description = "Mark selected requests as Rejected"

# 6. Message Admin
@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('sender', 'ride', 'content_preview', 'timestamp')
    search_fields = ('sender__username', 'content')

    def content_preview(self, obj):
        return obj.content[:50] + "..." if len(obj.content) > 50 else obj.content
    content_preview.short_description = "Message"

# 7. Notification Admin
@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'message', 'is_read', 'created_at')
    list_filter = ('is_read', 'created_at')
    search_fields = ('user__username', 'message')