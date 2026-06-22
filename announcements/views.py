from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from accounts.models import CustomUser
from .models import Announcement, DirectMessage

@login_required
def announcement_list(request):
    if request.user.role == 'admin':
        announcements = Announcement.objects.all()
    else:
        announcements = Announcement.objects.filter(audience__in=['all', 'teachers'])

    if request.method == 'POST':
        if request.user.role != 'admin':
            messages.error(request, 'Only admins can post announcements.')
            return redirect('announcement_list')
        Announcement.objects.create(
            title=request.POST['title'],
            message=request.POST['message'],
            audience=request.POST['audience'],
            posted_by=request.user,
        )
        messages.success(request, 'Announcement posted.')
        return redirect('announcement_list')

    return render(request, 'announcements/announcement_list.html', {'announcements': announcements})


@login_required
def inbox(request):
    messages_qs = DirectMessage.objects.filter(
        Q(sender=request.user) | Q(recipient=request.user)
    )
    # mark messages sent to this user as read
    DirectMessage.objects.filter(recipient=request.user, is_read=False).update(is_read=True)

    users = CustomUser.objects.exclude(id=request.user.id)

    if request.method == 'POST':
        recipient = get_object_or_404(CustomUser, pk=request.POST['recipient'])
        DirectMessage.objects.create(
            sender=request.user,
            recipient=recipient,
            body=request.POST['body'],
        )
        messages.success(request, 'Message sent.')
        return redirect('inbox')

    return render(request, 'announcements/inbox.html', {
        'messages_list': messages_qs,
        'users': users,
    })