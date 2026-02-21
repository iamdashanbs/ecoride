from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('add-ride/', views.add_ride, name='add_ride'),
    path('offer-ride/', views.offer_ride, name='offer_ride'), # Alias
    path('search-rides/', views.search_rides, name='search_rides'),
    path('find-ride/', views.find_ride, name='find_ride'), # Alias
    path('manage-requests/', views.manage_requests, name='manage_requests'),
    path('approve-request/<int:request_id>/', views.approve_ride_request, name='approve_ride_request'),
    path('reject-request/<int:request_id>/', views.reject_ride_request, name='reject_ride_request'),
    path('bulk-approve-requests/', views.bulk_approve_requests, name='bulk_approve_requests'),
    path('start-ride/<int:request_id>/', views.start_ride, name='start_ride'),
    path('api/calculate-fare/', views.calculate_fare_api, name='calculate_fare_api'),
    
    # New Features
    path('chat/<int:ride_id>/', views.ride_chat, name='ride_chat'),
    path('api/check-messages/', views.check_new_messages, name='check_new_messages'),
    path('api/mark-message-read/<int:message_id>/', views.mark_message_read, name='mark_message_read'),
    path('inbox/', views.inbox, name='inbox'),
    
    # path('leaderboard/', views.leaderboard, name='leaderboard'), # Removed
    path('my-rides/', views.my_rides, name='my_rides'), # Point to the dedicated view
    
    # Manage Rides (Driver)
    path('manage-rides/', views.manage_rides, name='manage_rides'),
    path('ride/edit/<int:ride_id>/', views.edit_ride, name='edit_ride'),
    path('ride/delete/<int:ride_id>/', views.delete_ride, name='delete_ride'),
    
    # Manage Requests (Passenger)
    path('my-requests/', views.my_requests, name='my_requests'),
    path('request/edit/<int:request_id>/', views.edit_request, name='edit_request'),
    path('request/delete/<int:request_id>/', views.delete_request, name='delete_request'),


    path('dashboard/', views.dashboard, name='dashboard'), # New alias avoiding duplicate path issues if any
    path('complete-ride/<int:ride_id>/', views.complete_ride, name='complete_ride'),
    path('ongoing/', views.ongoing_ride, name='ongoing_ride'),
    path('cancel-ride/<int:ride_id>/', views.cancel_ride, name='cancel_ride'),
    path('cancel-passenger-ride/<int:request_id>/', views.cancel_passenger_ride, name='cancel_passenger_ride'),

    path('trigger-sos/', views.trigger_sos, name='trigger_sos'),
    
    # Live Tracking & Safety
    # path('driver/active/<int:ride_id>/', views.active_ride_dashboard, name='active_ride_dashboard'), # Deprecated
    path('driver/journey/<int:ride_id>/', views.driver_journey_view, name='active_ride_dashboard'), # Point OLD name to NEW view for compatibility
    path('api/driver-arrived/', views.driver_arrived_api, name='driver_arrived_api'),
    path('api/verify-otp/', views.verify_ride_otp, name='verify_ride_otp'),
    path('api/update-driver-location/', views.update_driver_location, name='update_driver_location'),
    path('api/complete-ride/', views.complete_ride_api, name='complete_ride_api'),
    
    path('api/live/update/<int:ride_id>/', views.update_live_location, name='update_live_location'),
    path('api/live/track/<int:ride_id>/', views.get_live_location, name='get_live_location'),
    path('api/update-location/', views.update_location, name='update_location'), # Legacy
    path('api/ride-status/<int:ride_id>/', views.get_ride_status, name='get_ride_status'),
    path('track/<uuid:token>/', views.public_track_ride, name='public_track_ride'),
    path('api/heatmap-data/', views.get_heatmap_data, name='get_heatmap_data'),
    path('driver/map/', views.driver_map_view, name='driver_map'),
    
    # Profile
    path('profile/', views.profile_view, name='profile'),
    path('profile/edit/', views.edit_profile_view, name='edit_profile'),

    
    # Auth
    path('signup/', views.SignUpView.as_view(), name='signup'),
    
    # Core Workflows

    path('request-ride/<int:ride_id>/', views.request_ride, name='request_ride'),

    path('confirm-payment/<int:request_id>/', views.confirm_payment, name='confirm_payment'),
    path('ride-completion/<int:ride_id>/', views.ride_completion, name='ride_completion'),
    path('rate-passenger/<int:ride_id>/', views.rate_passenger, name='rate_passenger'),
    # Payment Flows
    path('add-funds/', views.initiate_payment_view, name='add_funds'),
    path('payment/callback/', views.payment_callback_view, name='payment_callback'),

]
