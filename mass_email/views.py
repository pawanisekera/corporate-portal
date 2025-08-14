from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils import timezone
from .models import MassEmail, EmailAttachment, EmailQueue
from .forms import MassEmailForm
from accounts.models import UserMessage
import os

@login_required
def email_list(request):
    """List all mass emails"""
    if not request.user.is_staff:
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('user_dashboard')
    
    emails = MassEmail.objects.all()
    
    # Filter by status
    status = request.GET.get('status')
    if status:
        emails = emails.filter(status=status)
    
    # Filter by recipient type
    recipient_type = request.GET.get('recipient_type')
    if recipient_type:
        emails = emails.filter(recipient_type=recipient_type)
    
    # Filter by sent by
    sent_by = request.GET.get('sent_by')
    if sent_by:
        emails = emails.filter(sent_by_id=sent_by)
    
    context = {
        'emails': emails,
        'status': status,
        'recipient_type': recipient_type,
        'sent_by': sent_by,
        'users': User.objects.all().order_by('username'),
    }
    return render(request, 'mass_email/email_list.html', context)

@login_required
def compose_email(request):
    """Compose a new mass email"""
    if not request.user.is_staff:
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('user_dashboard')
    
    if request.method == 'POST':
        form = MassEmailForm(request.POST)
        if form.is_valid():
            email = form.save(commit=False)
            email.sent_by = request.user  # FIXED: was email.created_by
            email.save()
            form.save_m2m()  # Save many-to-many relationships
            
            messages.success(request, 'Email created successfully!')
            return redirect('email_detail', email_id=email.id)
    else:
        form = MassEmailForm()
    
    context = {
        'form': form,
    }
    return render(request, 'mass_email/compose_email.html', context)

@login_required
def email_detail(request, email_id):
    """View email details"""
    if not request.user.is_staff:
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('user_dashboard')
    
    email = get_object_or_404(MassEmail, id=email_id)
    
    context = {
        'email': email,
        'attachments': email.attachments.all(),
        'queue_items': email.queue_items.all()[:10],  # Show first 10 queue items
    }
    return render(request, 'mass_email/email_detail.html', context)

@login_required
def edit_email(request, email_id):
    """Edit an email"""
    if not request.user.is_staff:
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('user_dashboard')
    
    email = get_object_or_404(MassEmail, id=email_id)
    
    if request.method == 'POST':
        form = MassEmailForm(request.POST, instance=email)
        if form.is_valid():
            form.save()
            messages.success(request, 'Email updated successfully!')
            return redirect('email_detail', email_id=email.id)
    else:
        form = MassEmailForm(instance=email)
    
    context = {
        'form': form,
        'email': email,
    }
    return render(request, 'mass_email/edit_email.html', context)

@login_required
@require_POST
def delete_email(request, email_id):
    """Delete a mass email"""
    if not request.user.is_staff:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'success': False, 'message': 'Access denied'})
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('email_list')
    
    email = get_object_or_404(MassEmail, id=email_id)
    subject = email.subject
    email.delete()
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': True, 'message': f'Email "{subject}" deleted successfully'})
    else:
        messages.success(request, f'Email "{subject}" deleted successfully')
        return redirect('email_list')

@login_required
@require_POST
def send_email(request, email_id):
    """Send a mass email"""
    if not request.user.is_staff:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'success': False, 'message': 'Access denied'})
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('email_list')
    
    email = get_object_or_404(MassEmail, id=email_id)
    
    if email.status != 'draft':
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'success': False, 'message': 'Only draft emails can be sent'})
        messages.error(request, 'Only draft emails can be sent.')
        return redirect('email_detail', email_id=email.id)
    
    # Get recipients
    recipients = email.get_recipients()
    email.total_recipients = recipients.count()
    email.status = 'queued'
    email.save()
    
    # Create queue items
    for recipient in recipients:
        EmailQueue.objects.create(
            email=email,
            recipient=recipient,
            status='pending'
        )
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True, 
            'message': f'Email queued for {email.total_recipients} recipients'
        })
    else:
        messages.success(request, f'Email queued for {email.total_recipients} recipients')
        return redirect('email_detail', email_id=email.id)

@login_required
@require_POST
def cancel_email(request, email_id):
    """Cancel a queued email"""
    if not request.user.is_staff:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'success': False, 'message': 'Access denied'})
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('email_list')
    
    email = get_object_or_404(MassEmail, id=email_id)
    
    if email.status != 'queued':
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'success': False, 'message': 'Only queued emails can be cancelled'})
        messages.error(request, 'Only queued emails can be cancelled.')
        return redirect('email_detail', email_id=email.id)
    
    # Cancel the email
    email.status = 'cancelled'
    email.save()
    
    # Cancel all pending queue items
    EmailQueue.objects.filter(email=email, status='pending').update(status='cancelled')
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True, 
            'message': f'Email "{email.subject}" cancelled successfully'
        })
    else:
        messages.success(request, f'Email "{email.subject}" cancelled successfully')
        return redirect('email_detail', email_id=email.id)

@login_required
def email_queue(request):
    """View email queue"""
    if not request.user.is_staff:
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('user_dashboard')
    
    queue_items = EmailQueue.objects.all()
    
    # Filter by status
    status = request.GET.get('status')
    if status:
        queue_items = queue_items.filter(status=status)
    
    context = {
        'queue_items': queue_items,
        'status': status,
    }
    return render(request, 'mass_email/email_queue.html', context)

@login_required
@require_POST
def retry_email(request, queue_id):
    """Retry a failed email"""
    if not request.user.is_staff:
        return JsonResponse({'success': False, 'message': 'Access denied'})
    
    queue_item = get_object_or_404(EmailQueue, id=queue_id)
    
    if queue_item.can_retry:
        queue_item.status = 'retrying'
        queue_item.retry_count += 1
        queue_item.save()
        return JsonResponse({'success': True, 'message': 'Email queued for retry'})
    else:
        return JsonResponse({'success': False, 'message': 'Email cannot be retried'})

@login_required
@require_POST
def process_emails(request):
    """Process queued emails - send them"""
    if not request.user.is_staff:
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('email_list')
    
    # Get pending queue items
    pending_items = EmailQueue.objects.filter(status='pending')
    
    if not pending_items.exists():
        messages.warning(request, 'No pending emails to process')
        return redirect('email_list')
    
    processed_count = 0
    failed_count = 0
    
    for queue_item in pending_items[:10]:  # Process 10 at a time
        try:
            email = queue_item.email
            recipient = queue_item.recipient
            
            # Update status to sending
            queue_item.status = 'sending'
            queue_item.save()
            
            # Prepare email content
            subject = email.subject
            message = email.content
            
            # Add recipient-specific content
            message = f"Hello {recipient.username},\n\n{message}\n\nBest regards,\nCorporate Team"
            
            # Send the email
            send_mail(
                subject=subject,
                message=message,
                from_email='noreply@corporate.com',
                recipient_list=[recipient.email],
                fail_silently=False,
            )
            
            # Mark as sent
            queue_item.status = 'sent'
            queue_item.sent_at = timezone.now()
            queue_item.save()
            
            # Create user message for the recipient
            UserMessage.objects.create(
                recipient=recipient,
                subject=email.subject,
                content=email.content,
                message_type='mass_email'
            )
            
            # Update email stats
            email.sent_count += 1
            email.save()
            
            processed_count += 1
            
        except Exception as e:
            # Mark as failed
            queue_item.status = 'failed'
            queue_item.error_message = str(e)
            queue_item.save()
            
            # Update email stats
            email.failed_count += 1
            email.save()
            
            failed_count += 1
    
    # Update email status if all items are processed
    # Get all emails that were processed
    processed_emails = set()
    for queue_item in pending_items[:10]:
        processed_emails.add(queue_item.email)
    
    for email in processed_emails:
        total_items = EmailQueue.objects.filter(email=email).count()
        sent_items = EmailQueue.objects.filter(email=email, status='sent').count()
        failed_items = EmailQueue.objects.filter(email=email, status='failed').count()
        
        if sent_items + failed_items >= total_items:
            if failed_items == 0:
                email.status = 'completed'
            else:
                email.status = 'failed'
            email.save()
    
    if failed_count > 0:
        messages.warning(request, f'Processed {processed_count} emails, {failed_count} failed')
    else:
        messages.success(request, f'Successfully processed {processed_count} emails')
    
    return redirect('email_list')
