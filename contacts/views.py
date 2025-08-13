# contacts/views.py
from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, DetailView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.http import JsonResponse
from .models import Contact
from .forms import ContactForm, FeedbackForm

class ContactListView(LoginRequiredMixin, ListView):
    model = Contact
    template_name = 'contacts/contact_list.html'
    context_object_name = 'contacts'

    def get_queryset(self):
        return Contact.objects.filter(owner=self.request.user).order_by('-created_at')

class ContactCreateView(LoginRequiredMixin, CreateView):
    model = Contact
    form_class = ContactForm
    template_name = 'contacts/contact_form.html'
    success_url = reverse_lazy('contacts:contact_list')

    def form_valid(self, form):
        # set owner
        form.instance.owner = self.request.user
        response = super().form_valid(form)  # saves instance
        # notify admin
        try:
            subject = f"New Contact added by {self.request.user.username}"
            msg = (
                f"User: {self.request.user.username}\n"
                f"Contact Name: {form.instance.name}\n"
                f"Contact Email: {form.instance.email}\n"
                f"Phone: {form.instance.phone}\n"
                f"Notes: {form.instance.notes}\n"
            )
            send_mail(subject, msg, settings.DEFAULT_FROM_EMAIL, [settings.ADMIN_EMAIL], fail_silently=False)
            messages.success(self.request, "Contact saved and admin notified by email.")
        except Exception as e:
            messages.warning(self.request, f"Contact saved but admin notification failed: {e}")
        return response

class ContactDetailView(LoginRequiredMixin, DetailView):
    model = Contact
    template_name = 'contacts/contact_detail.html'
    context_object_name = 'contact'

    def get_queryset(self):
        return Contact.objects.filter(owner=self.request.user)

@login_required
def feedback_view(request):
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            data = form.cleaned_data
            subject = f"[User Feedback] {data['subject']}"
            message = f"From: {data['name']} <{data['email']}>\n\n{data['message']}"
            try:
                send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [settings.ADMIN_EMAIL], fail_silently=False)
                messages.success(request, "Feedback sent to admin. Thank you!")
                return redirect('contacts:contact_list')
            except Exception as e:
                messages.error(request, f"Failed to send feedback: {e}")
    else:
        form = FeedbackForm()
    return render(request, 'contacts/feedback.html', {'form': form})

@login_required
def contacts_json(request):
    qs = Contact.objects.filter(owner=request.user).values('id','name','email','phone','address','notes','created_at')
    # created_at is datetime; Django will auto-serialize naive datetimes; to be safe, convert to string:
    data = []
    for item in qs:
        item['created_at'] = item['created_at'].isoformat()
        data.append(item)
    return JsonResponse(data, safe=False)
