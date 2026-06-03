from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages as django_messages
from django.http import HttpResponseForbidden
from .models import Conversation, ConversationParticipant, Message
from listings.models import Listing


@login_required
def inbox(request):
    """Display all conversations for the current user."""
    conversations = Conversation.objects.filter(
        participants__user=request.user
    ).select_related('listing').prefetch_related(
        'participants__user', 'messages__sender'
    ).order_by('-created_at')

    conv_data = []
    for conv in conversations:
        other = conv.get_other_participant(request.user)
        unread = conv.get_unread_count(request.user)
        last_msg = conv.get_last_message()
        conv_data.append({
            'conversation': conv,
            'other': other,
            'unread': unread,
            'last_msg': last_msg,
        })

    return render(request, 'messaging/inbox.html', {'conv_data': conv_data})


@login_required
def start_conversation(request, listing_pk):
    """Start or resume a conversation with the listing owner."""
    listing = get_object_or_404(Listing, pk=listing_pk)

    if listing.owner == request.user:
        django_messages.error(request, "Vous ne pouvez pas vous contacter vous-même.")
        return redirect('listings:detail', pk=listing_pk)

    
    existing = None
    for conv in Conversation.objects.filter(listing=listing):
        if conv.participants.filter(user=request.user).exists():
            existing = conv
            break

    if existing:
        return redirect('messaging:conversation', pk=existing.pk)

    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        if not content:
            django_messages.error(request, 'Le message ne peut pas être vide.')
            return render(request, 'messaging/new_message.html', {'listing': listing})

        if len(content) > 2000:
            django_messages.error(request, 'Le message ne doit pas dépasser 2000 caractères.')
            return render(request, 'messaging/new_message.html', {'listing': listing})

    
        conv = Conversation.objects.create(listing=listing)
        ConversationParticipant.objects.create(conversation=conv, user=request.user)
        ConversationParticipant.objects.create(conversation=conv, user=listing.owner)
        Message.objects.create(
            conversation=conv,
            sender=request.user,
            content=content,
            is_read=False
        )

        django_messages.success(request, 'Message envoyé !')
        return redirect('messaging:conversation', pk=conv.pk)

    return render(request, 'messaging/new_message.html', {'listing': listing})


@login_required
def conversation_detail(request, pk):
    """Display and handle a conversation thread."""
    conversation = get_object_or_404(Conversation, pk=pk)


    if not conversation.participants.filter(user=request.user).exists():
        return HttpResponseForbidden("Vous n'avez pas accès à cette conversation.")

  
    conversation.messages.exclude(sender=request.user).update(is_read=True)

    if request.method == 'POST':
        content = request.POST.get('content', '').strip()
        if not content:
            pass  
        elif len(content) > 2000:
            django_messages.error(request, 'Le message ne doit pas dépasser 2000 caractères.')
        else:
            Message.objects.create(
                conversation=conversation,
                sender=request.user,
                content=content,
                is_read=False
            )
        return redirect('messaging:conversation', pk=pk)

    other = conversation.get_other_participant(request.user)
    conv_messages = conversation.messages.select_related('sender').order_by('sent_at')

    return render(request, 'messaging/conversation.html', {
        'conversation': conversation,
        'conv_messages': conv_messages,
        'other': other,
    })
