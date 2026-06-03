from django.db import models
from django.conf import settings

class Conversation(models.Model):
    """A conversation thread between users about a listing."""
    listing = models.ForeignKey('listings.Listing', on_delete=models.CASCADE,
                                 related_name='conversations')
    created_at = models.DateTimeField(auto_now_add=True)

    def get_last_message(self):
        """Return the most recent message in the conversation."""
        return self.messages.order_by('-sent_at').first()

    def get_unread_count(self, user):
        """Return number of unread messages for a given user."""
        return self.messages.filter(is_read=False).exclude(sender=user).count()

    def get_other_participant(self, user):
        """Return the other participant (not the given user)."""
        return self.participants.exclude(user=user).select_related('user').first()

    def __str__(self):
        return f"Conversation #{self.pk}"

class ConversationParticipant(models.Model):
    """Many-to-many relationship between User and Conversation."""
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE,
                                      related_name='participants')
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                              related_name='conversations')
    joined_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=True)

    class Meta:
        unique_together = ('conversation', 'user')

    def __str__(self):
        return f"{self.user.email} in {self.conversation}"

class Message(models.Model):
    """A single message within a conversation."""
    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE,
                                      related_name='messages')
    sender = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                related_name='sent_messages')
    content = models.TextField()
    sent_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ['sent_at']

    def mark_as_read(self):
        """Mark this message as read."""
        self.is_read = True
        self.save()

    def __str__(self):
        return f"Message from {self.sender.email} at {self.sent_at}"