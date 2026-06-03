from messaging.models import Message, ConversationParticipant


def unread_messages(request):
    """Inject unread message count into every template context."""
    if request.user.is_authenticated:
        participant_ids = ConversationParticipant.objects.filter(
            user=request.user
        ).values_list('conversation_id', flat=True)

        count = Message.objects.filter(
            conversation_id__in=participant_ids,
            is_read=False
        ).exclude(sender=request.user).count()

        return {'unread_messages_count': count}
    return {'unread_messages_count': 0}
