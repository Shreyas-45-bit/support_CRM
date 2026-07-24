from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.mail import send_mail
from django.core.paginator import Paginator
from django.db.models import Q, Count
from .models import Ticket, Comment
from .forms import TicketForm, TicketStatusForm, CommentForm


def generate_ticket_id():
    """
    Auto-generate a unique ticket ID like TKT-0001, TKT-0002, etc.
    """
    last_ticket = Ticket.objects.order_by('-id').first()

    if last_ticket and last_ticket.ticket_id.startswith('TKT-'):
        last_number = int(last_ticket.ticket_id.split('-')[1])
        new_number = last_number + 1
    else:
        new_number = 1

    return f'TKT-{new_number:04d}'


def create_ticket(request):
    """
    Handle the Create Ticket page.
    GET  → Show an empty form
    POST → Validate data, generate ticket ID, save to database
    """
    if request.method == 'POST':
        form = TicketForm(request.POST)

        if form.is_valid():
            ticket = form.save(commit=False)
            ticket.ticket_id = generate_ticket_id()
            ticket.save()

            # --- NEW: SEND EMAIL NOTIFICATION ---
            subject = f"Ticket Created: {ticket.ticket_id}"
            message = f"Hello {ticket.customer_name},\n\nWe have received your support request: '{ticket.subject}'.\nOur team will review it shortly.\n\nTicket ID: {ticket.ticket_id}\n\nThanks,\nSupport Team"
            
            send_mail(
                subject,
                message,
                None, # Uses DEFAULT_FROM_EMAIL from settings
                [ticket.customer_email],
                fail_silently=True,
            )

            messages.success(
                request,
                f'Ticket {ticket.ticket_id} created successfully!'
            )
            return redirect('ticket_list')
    else:
        form = TicketForm()

    return render(request, 'create_ticket.html', {'form': form})


def ticket_list(request):
    """
    Show all tickets with search and filter support.

    Query Parameters:
        search - Search term to match against name, email, subject, ticket_id
        status - Filter by ticket status (Open, In Progress, Closed)
    """
    # Start with ALL tickets
    tickets = Ticket.objects.all()

    # --- SEARCH ---
    # Read 'search' from URL query string: /?search=john
    search_query = request.GET.get('search', '').strip()

    if search_query:
        tickets = tickets.filter(
            Q(customer_name__icontains=search_query) |
            Q(customer_email__icontains=search_query) |
            Q(subject__icontains=search_query) |
            Q(ticket_id__icontains=search_query)
        )

    # --- FILTER BY STATUS ---
    # Read 'status' from URL query string: /?status=Open
    status_filter = request.GET.get('status', '').strip()

    if status_filter:
        tickets = tickets.filter(status=status_filter)

    # Order by newest first
    tickets = tickets.order_by('-created_at')

    # --- NEW: PAGINATION ---
    # Show 5 tickets per page
    paginator = Paginator(tickets, 5)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Pass search/filter values back to template
    # so the form retains what the user typed/selected
    context = {
        'tickets': page_obj,  # Using page_obj instead of the raw queryset
        'search_query': search_query,
        'status_filter': status_filter,
        'ticket_count': paginator.count, # Total count across all pages
    }

    return render(request, 'ticket_list.html', context)


def ticket_detail(request, pk):
    """
    Show full ticket details, its comments, and allow updates.
    """
    # Fetch the ticket or return 404 error
    ticket = get_object_or_404(Ticket, ticket_id=pk)
    
    # Fetch all comments for this ticket, newest first
    comments = ticket.comments.all().order_by('-created_at')

    if request.method == 'POST':
        if not request.user.is_authenticated:
            messages.error(request, "You must be logged in as an Agent to update tickets.")
            return redirect('ticket_detail', pk=ticket.ticket_id)

        # We check WHICH form was submitted by checking button names
        if 'update_status' in request.POST:
            status_form = TicketStatusForm(request.POST, instance=ticket)
            if status_form.is_valid():
                status_form.save()
                messages.success(request, 'Ticket status updated!')
                return redirect('ticket_detail', pk=ticket.ticket_id)
                
        elif 'add_comment' in request.POST:
            comment_form = CommentForm(request.POST)
            if comment_form.is_valid():
                # Save but don't commit to DB yet
                new_comment = comment_form.save(commit=False)
                # Link the comment to this specific ticket
                new_comment.ticket = ticket
                # Now save to DB
                new_comment.save()
                messages.success(request, 'Comment added successfully!')
                return redirect('ticket_detail', pk=ticket.ticket_id)

    # GET request handling
    status_form = TicketStatusForm(instance=ticket)
    comment_form = CommentForm()

    context = {
        'ticket': ticket,
        'comments': comments,
        'status_form': status_form,
        'comment_form': comment_form,
    }
    return render(request, 'ticket_detail.html', context)


def dashboard(request):
    """
    Show statistics for the CRM system.
    """
    total_tickets = Ticket.objects.count()
    open_tickets = Ticket.objects.filter(status='Open').count()
    in_progress_tickets = Ticket.objects.filter(status='In Progress').count()
    closed_tickets = Ticket.objects.filter(status='Closed').count()
    
    context = {
        'total': total_tickets,
        'open': open_tickets,
        'in_progress': in_progress_tickets,
        'closed': closed_tickets,
    }
    
    return render(request, 'dashboard.html', context)