from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import RideRequest
from .utils import recalculate_ride_costs

@receiver(post_save, sender=RideRequest)
def update_ride_cost_on_request_change(sender, instance, **kwargs):
    if instance.status in ['APPROVED', 'CANCELLED', 'REJECTED']:
        recalculate_ride_costs(instance.ride)
