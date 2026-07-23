from django.conf import settings
from django.db import models


class Complaint(models.Model):
    """A single complaint submitted by a user, enriched with AI analysis."""

    class Priority(models.TextChoices):
        HIGH = 'High', 'High'
        MEDIUM = 'Medium', 'Medium'
        LOW = 'Low', 'Low'

    class Status(models.TextChoices):
        PENDING = 'Pending', 'Pending'
        IN_PROGRESS = 'In Progress', 'In Progress'
        RESOLVED = 'Resolved', 'Resolved'

    # --- Ownership -----------------------------------------------------
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='complaints',
        null=True,
        blank=True,
    )

    # --- Original submission --------------------------------------------
    complaint_text = models.TextField(help_text='The raw complaint text submitted by the user.')

    # --- AI-generated fields --------------------------------------------
    summary = models.CharField(max_length=500, blank=True)
    category = models.CharField(max_length=100, blank=True)
    priority = models.CharField(
        max_length=10,
        choices=Priority.choices,
        blank=True,
    )
    reason = models.TextField(blank=True)
    department = models.CharField(max_length=100, blank=True)
    response_message = models.TextField(blank=True)

    # --- Workflow ---------------------------------------------------------
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )
    admin_notes = models.TextField(blank=True, null=True)

    # --- Timestamps ------------------------------------------------------
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Complaint #{self.id} - {self.category or "Uncategorized"} ({self.priority or "Unrated"})'

    @property
    def priority_badge_class(self):
        """Bootstrap color class helper for templates."""
        return {
            self.Priority.HIGH: 'bg-danger',
            self.Priority.MEDIUM: 'bg-warning text-dark',
            self.Priority.LOW: 'bg-success',
        }.get(self.priority, 'bg-secondary')
