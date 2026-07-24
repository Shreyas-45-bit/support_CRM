from django import forms
from .models import Ticket, Comment


class TicketForm(forms.ModelForm):
    """
    Django ModelForm for the Ticket model.
    Automatically generates form fields from the model.
    """

    class Meta:
        model = Ticket  # Which model to create the form for

        # Only these fields will appear in the form.
        # We EXCLUDE: ticket_id (auto-generated), status (default: Open),
        #             created_at and updated_at (auto timestamps)
        fields = [
            'customer_name',
            'customer_email',
            'subject',
            'description',
        ]

        # Custom labels shown next to each field
        labels = {
            'customer_name': 'Customer Name',
            'customer_email': 'Customer Email',
            'subject': 'Subject',
            'description': 'Description',
        }

        # Add Bootstrap CSS classes to make the form look good
        widgets = {
            'customer_name': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Enter customer name'
                }
            ),
            'customer_email': forms.EmailInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Enter customer email'
                }
            ),
            'subject': forms.TextInput(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Enter ticket subject'
                }
            ),
            'description': forms.Textarea(
                attrs={
                    'class': 'form-control',
                    'placeholder': 'Describe the issue in detail',
                    'rows': 5
                }
            ),
        }


class TicketStatusForm(forms.ModelForm):
    """Form to ONLY update the status of a ticket."""
    class Meta:
        model = Ticket
        fields = ['status']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-select'})
        }


class CommentForm(forms.ModelForm):
    """Form to add a new comment."""
    class Meta:
        model = Comment
        fields = ['content']
        labels = {
            'content': 'Add a Note/Comment'
        }
        widgets = {
            'content': forms.Textarea(
                attrs={
                    'class': 'form-control', 
                    'rows': 3, 
                    'placeholder': 'Type your comment here...'
                }
            )
        }

