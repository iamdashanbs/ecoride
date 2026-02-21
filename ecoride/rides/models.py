from django.db import models
import uuid
from django.contrib.auth.models import AbstractUser
from django.utils import timezone

class User(AbstractUser):
    ROLE_CHOICES = (
        ('RIDER', 'Driver'),
        ('USER', 'Passenger'),
    )
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='USER')
    points = models.IntegerField(default=0, help_text="Gamification Leaderboard Points")
    avg_rating = models.FloatField(default=0.0)
    rating_count = models.IntegerField(default=0)
    
    # Emergency Contact
    emergency_contact_name = models.CharField(max_length=100, blank=True, null=True)
    emergency_contact_number = models.CharField(max_length=15, blank=True, null=True)
    
    # Profile Photo
    profile_photo = models.ImageField(upload_to='profile_pics/', blank=True, null=True)

    # Gender Preference System
    GENDER_CHOICES = (
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Other', 'Other'),
    )
    PREFERRED_GENDER_CHOICES = (
        ('Male', 'Male Only'),
        ('Female', 'Female Only'),
        ('Any', 'Any Gender'),
    )
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, default='Male')
    preferred_gender = models.CharField(max_length=10, choices=PREFERRED_GENDER_CHOICES, default='Any')


    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

class Wallet(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='wallet')
    balance = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)

    def __str__(self):
        return f"{self.user.username}'s Wallet: ₹{self.balance}"

class Transaction(models.Model):
    TYPE_CHOICES = (
        ('DEPOSIT', 'Deposit'),
        ('PAYMENT', 'Payment'),
        ('EARNING', 'Earning'),
        ('REFUND', 'Refund'),
    )
    wallet = models.ForeignKey(Wallet, on_delete=models.CASCADE, related_name='transactions')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    transaction_type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    status = models.CharField(max_length=20, default='SUCCESS') # PENDING, SUCCESS, FAILED
    order_id = models.CharField(max_length=100, unique=True, null=True, blank=True)
    related_user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='related_transactions')
    description = models.CharField(max_length=255, blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.transaction_type}: ₹{self.amount} - {self.timestamp}"

class Ride(models.Model):
    STATUS_CHOICES = (
        ('OPEN', 'Open'),
        ('FULL', 'Full'),
        ('STARTED', 'Started'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    )
    VEHICLE_TYPES = (
        ('Bike', 'Bike (1 seat)'),
        ('Scooter', 'Scooter (1 seat)'),
        ('Hatchback', 'Hatchback (4 seats)'),
        ('Sedan', 'Sedan (4 seats)'),
        ('SUV', 'SUV (6 seats)'),
        ('Van', 'Van (8 seats)'),
        ('Car', 'Car (Generic)'), # Keeping for legacy if needed or remove
    )
    SEAT_LIMITS = {
        'Bike': 1, 'Scooter': 1,
        'Hatchback': 4, 'Sedan': 4,
        'SUV': 6, 'Van': 8,
        'Car': 4
    }

    driver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='offered_rides', limit_choices_to={'role': 'RIDER'})
    start_location = models.CharField(max_length=255)
    end_location = models.CharField(max_length=255)
    start_lat = models.FloatField(null=True, blank=True)
    start_lng = models.FloatField(null=True, blank=True)
    end_lat = models.FloatField(null=True, blank=True)
    end_lng = models.FloatField(null=True, blank=True)
    
    # Live Tracking Fields
    current_lat = models.FloatField(null=True, blank=True)
    current_lng = models.FloatField(null=True, blank=True)
    last_updated = models.DateTimeField(auto_now=True)
    share_token = models.UUIDField(default=uuid.uuid4, null=True)
    
    departure_time = models.DateTimeField()
    available_seats = models.PositiveIntegerField(default=1)
    # Dynamic Pricing: This is the TOTAL cost for the trip, to be split among passengers
    total_trip_cost = models.DecimalField(max_digits=10, decimal_places=2, help_text="Total Cost for the Trip (to be split)")
    current_price_per_seat = models.DecimalField(max_digits=10, decimal_places=2, help_text="Current calculated price per person", default=0.00)
    vehicle_type = models.CharField(max_length=10, choices=VEHICLE_TYPES, default='Hatchback')
    vehicle_number = models.CharField(max_length=20, default='UNKNOWN')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='OPEN')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.start_location} to {self.end_location} by {self.driver.username}"

class RideRequest(models.Model):
    STATUS_CHOICES = (
        ('PENDING', 'Pending'),
        ('APPROVED', 'Approved'),
        ('REJECTED', 'Rejected'),
        ('CANCELLED', 'Cancelled'),

        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed'),
    )
    
    PICKUP_STATUS_CHOICES = (
        ('WAITING', 'Waiting'),
        ('ARRIVED', 'Driver Arrived'),
        ('PICKED_UP', 'Picked Up'),
        ('DROPPED_OFF', 'Dropped Off'),
    )
    
    ride = models.ForeignKey(Ride, on_delete=models.CASCADE, related_name='requests')
    passenger = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ride_requests')
    seats_needed = models.PositiveIntegerField(default=1)
    otp = models.CharField(max_length=4, blank=True, null=True)
    payment_method = models.CharField(max_length=10, choices=[('WALLET', 'UPI/Wallet'), ('CASH', 'Cash')], default='WALLET')

    pickup_lat = models.FloatField(null=True, blank=True)
    pickup_lng = models.FloatField(null=True, blank=True)
    pickup_location = models.CharField(max_length=255, blank=True, null=True)
    dropoff_lat = models.FloatField(null=True, blank=True)
    dropoff_lng = models.FloatField(null=True, blank=True)

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    pickup_status = models.CharField(max_length=20, choices=PICKUP_STATUS_CHOICES, default='WAITING')
    # Stores the price agreed upon/calculated at that moment
    offered_price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    payment_status = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.passenger.username} -> {self.ride}"

class Message(models.Model):
    ride = models.ForeignKey(Ride, on_delete=models.CASCADE, related_name='chat_messages')
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_messages')
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_messages', null=True, blank=True)
    content = models.TextField()
    is_read = models.BooleanField(default=False)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.sender.username}: {self.content[:20]}..."

class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    message = models.CharField(max_length=255)
    link = models.CharField(max_length=200, blank=True, null=True, help_text="URL to redirect to")
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Notification for {self.user.username}: {self.message}"

class Review(models.Model):
    ride = models.ForeignKey(Ride, on_delete=models.CASCADE, related_name='reviews')
    reviewer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='given_reviews')
    reviewee = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_reviews')
    rating = models.PositiveIntegerField(choices=[(i, str(i)) for i in range(1, 6)])
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.reviewer} -> {self.reviewee}: {self.rating} stars"

class SOSSignal(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sos_signals')
    location_lat = models.FloatField()
    location_lng = models.FloatField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"SOS by {self.user.username} at {self.timestamp}"

class PassengerRideRequest(models.Model):
    passenger = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reverse_ride_requests')
    source = models.CharField(max_length=255)
    destination = models.CharField(max_length=255)
    date_time = models.DateTimeField()
    seats_needed = models.PositiveIntegerField(default=1)
    estimated_cost = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Request: {self.passenger.username} | {self.source} -> {self.destination}"

class SearchLog(models.Model):
    latitude = models.FloatField()
    longitude = models.FloatField()
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Search at {self.latitude}, {self.longitude} on {self.timestamp}"
