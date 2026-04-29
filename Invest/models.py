from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver
import logging

logger = logging.getLogger(__name__)


class Profile(models.Model):
    """
    User profile model
    Extends Django User with additional profile information
    """
    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        help_text="One-to-one relationship with User"
    )
    profile_image = models.ImageField(
        null=True,
        blank=True,
        upload_to="image/",
        help_text="User's profile picture"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "User Profile"
        verbose_name_plural = "User Profiles"
    
    def __str__(self):
        return f"{self.user.username}'s Profile"
    
    def delete(self, *args, **kwargs):
        """Delete profile image when deleting profile"""
        if self.profile_image:
            self.profile_image.delete()
        super().delete(*args, **kwargs)


@receiver(post_save, sender=User)
def create_user_profile(sender, instance, created, **kwargs):
    """
    Signal receiver - creates profile when new user is created
    """
    if created:
        try:
            Profile.objects.create(user=instance)
            logger.info(f"Profile created for user: {instance.username}")
        except Exception as e:
            logger.error(f"Error creating profile for {instance.username}: {str(e)}")


@receiver(post_save, sender=User)
def save_user_profile(sender, instance, **kwargs):
    """
    Signal receiver - saves profile when user is saved
    """
    try:
        if hasattr(instance, 'profile'):
            instance.profile.save()
    except Profile.DoesNotExist:
        # If profile doesn't exist, create it
        Profile.objects.create(user=instance)
        logger.warning(f"Profile recreated for user: {instance.username}")
    except Exception as e:
        logger.error(f"Error saving profile for {instance.username}: {str(e)}")