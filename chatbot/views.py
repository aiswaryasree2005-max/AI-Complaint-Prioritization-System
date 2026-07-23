from django.contrib import messages
from django.contrib.auth import login as auth_login, logout as auth_logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.views import LoginView
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .ai import analyze_complaint
from .forms import AdminNoteForm, ComplaintForm, LoginForm
from .models import Complaint


def is_admin(user):
    return user.is_authenticated and user.is_staff


# ---------------------------------------------------------------------------
# Public / general pages
# ---------------------------------------------------------------------------

def home(request):
    return render(request, 'home.html')


class CustomLoginView(LoginView):
    template_name = 'login.html'
    authentication_form = LoginForm

    def get_success_url(self):
        user = self.request.user
        if user.is_staff:
            return '/admin-dashboard/'
        return '/complaint/'


def logout_view(request):
    auth_logout(request)
    messages.success(request, 'You have been logged out.')
    return redirect('home')


# ---------------------------------------------------------------------------
# Complaint submission (user)
# ---------------------------------------------------------------------------

@login_required
def submit_complaint(request):
    if request.method == 'POST':
        form = ComplaintForm(request.POST)
        if form.is_valid():
            complaint_text = form.cleaned_data['complaint_text']

            ai_result = analyze_complaint(complaint_text)

            complaint = Complaint.objects.create(
                user=request.user,
                complaint_text=complaint_text,
                summary=ai_result['summary'],
                category=ai_result['category'],
                priority=ai_result['priority'],
                reason=ai_result['reason'],
                department=ai_result['department'],
                response_message=ai_result['response_message'],
                status=Complaint.Status.PENDING,
            )

            return redirect('complaint_result', pk=complaint.pk)
    else:
        form = ComplaintForm()

    return render(request, 'complaint.html', {'form': form})


@login_required
def complaint_result(request, pk):
    complaint = get_object_or_404(Complaint, pk=pk, user=request.user)
    return render(request, 'result.html', {'complaint': complaint})


# ---------------------------------------------------------------------------
# Admin dashboard
# ---------------------------------------------------------------------------

@user_passes_test(is_admin, login_url='login')
def admin_dashboard(request):
    complaints = Complaint.objects.all()

    stats = {
        'total': complaints.count(),
        'high': complaints.filter(priority=Complaint.Priority.HIGH).count(),
        'medium': complaints.filter(priority=Complaint.Priority.MEDIUM).count(),
        'low': complaints.filter(priority=Complaint.Priority.LOW).count(),
        'pending': complaints.filter(status=Complaint.Status.PENDING).count(),
        'resolved': complaints.filter(status=Complaint.Status.RESOLVED).count(),
    }

    # Simple filtering support via query params
    priority_filter = request.GET.get('priority')
    status_filter = request.GET.get('status')

    if priority_filter:
        complaints = complaints.filter(priority=priority_filter)
    if status_filter:
        complaints = complaints.filter(status=status_filter)

    context = {
        'stats': stats,
        'complaints': complaints,
        'priority_filter': priority_filter,
        'status_filter': status_filter,
    }
    return render(request, 'admin_dashboard.html', context)


@user_passes_test(is_admin, login_url='login')
def complaint_detail(request, pk):
    complaint = get_object_or_404(Complaint, pk=pk)

    if request.method == 'POST':
        note_form = AdminNoteForm(request.POST, instance=complaint)
        if note_form.is_valid():
            note_form.save()
            messages.success(request, 'Notes updated.')
            return redirect('complaint_detail', pk=complaint.pk)
    else:
        note_form = AdminNoteForm(instance=complaint)

    return render(request, 'complaint_detail.html', {
        'complaint': complaint,
        'note_form': note_form,
    })


@user_passes_test(is_admin, login_url='login')
@require_POST
def update_status(request, pk, new_status):
    complaint = get_object_or_404(Complaint, pk=pk)
    valid_statuses = dict(Complaint.Status.choices)
    if new_status in valid_statuses:
        complaint.status = new_status
        complaint.save(update_fields=['status', 'updated_at'])
        messages.success(request, f'Complaint #{complaint.pk} marked as {new_status}.')
    return redirect('complaint_detail', pk=complaint.pk)


@user_passes_test(is_admin, login_url='login')
@require_POST
def delete_complaint(request, pk):
    complaint = get_object_or_404(Complaint, pk=pk)
    complaint.delete()
    messages.success(request, 'Complaint deleted.')
    return redirect('admin_dashboard')
