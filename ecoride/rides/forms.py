from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import Ride, RideRequest, User, PassengerRideRequest

class RideForm(forms.ModelForm):
    class Meta:
        model = Ride
        fields = ['start_location', 'end_location', 'departure_time', 'vehicle_type', 'vehicle_number', 'available_seats', 'total_trip_cost', 'start_lat', 'start_lng', 'end_lat', 'end_lng']
        widgets = {
            'departure_time': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
            'start_location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Start Location'}),
            'end_location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Destination'}),
            'vehicle_type': forms.Select(attrs={'class': 'form-select'}),
            'vehicle_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'XX-00-XX-0000'}),
            'available_seats': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'total_trip_cost': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'placeholder': 'Total Trip Cost'}),
            'start_lat': forms.HiddenInput(),
            'start_lng': forms.HiddenInput(),
            'end_lat': forms.HiddenInput(),
            'end_lng': forms.HiddenInput(),
        }

    def clean(self):
        cleaned_data = super().clean()
        vehicle_type = cleaned_data.get('vehicle_type')
        available_seats = cleaned_data.get('available_seats')

        if vehicle_type and available_seats:
            limit = Ride.SEAT_LIMITS.get(vehicle_type)
            if limit and available_seats > limit:
                self.add_error('available_seats', f"{vehicle_type} can only have max {limit} seats.")
        
        return cleaned_data

class RideSearchForm(forms.Form):
    start_location = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'From'}))
    end_location = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'To'}))
    vehicle_type = forms.ChoiceField(choices=[('', 'All Vehicles')] + list(Ride.VEHICLE_TYPES), required=False, widget=forms.Select(attrs={'class': 'form-select'}))

class RideRequestForm(forms.ModelForm):
    class Meta:
        model = RideRequest
        fields = ['seats_needed', 'payment_method']
        widgets = {
            'seats_needed': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'value': 1}),
            'payment_method': forms.Select(attrs={'class': 'form-select'}),
        }

class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'role', 'gender', 'preferred_gender', 'email', 'profile_photo', 'emergency_contact_name', 'emergency_contact_number']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'role': forms.Select(attrs={'class': 'form-select'}),
            'gender': forms.Select(attrs={'class': 'form-select'}),
            'preferred_gender': forms.Select(attrs={'class': 'form-select'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'profile_photo': forms.FileInput(attrs={'class': 'form-control'}),
            'emergency_contact_name': forms.TextInput(attrs={'class': 'form-control'}),
            'emergency_contact_number': forms.TextInput(attrs={'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            if self.instance.role == 'RIDER':
                self.fields['preferred_gender'].label = "Passenger Preference (Who can ride with you?)"
            else:
                self.fields['preferred_gender'].label = "Driver Preference (Who do you want to ride with?)"

class UserCreationForm(UserCreationForm):
    class Meta:
        model = User
        fields = ('username', 'email', 'role', 'gender', 'preferred_gender')
        widgets = {
            'gender': forms.Select(attrs={'class': 'form-select'}),
            'preferred_gender': forms.Select(attrs={'class': 'form-select'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['preferred_gender'].initial = 'Any'

class PassengerRequestForm(forms.ModelForm):
    class Meta:
        model = PassengerRideRequest
        fields = ['source', 'destination', 'date_time', 'seats_needed', 'estimated_cost']
        widgets = {
            'source': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'From where?'}),
            'destination': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'To where?'}),
            'date_time': forms.DateTimeInput(attrs={'type': 'datetime-local', 'class': 'form-control'}),
            'seats_needed': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'estimated_cost': forms.HiddenInput(),
        }

