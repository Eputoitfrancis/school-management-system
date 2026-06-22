from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from students.models import Student
from .models import Attendance

@login_required
def take_attendance(request):
    today = timezone.now().date()
    students = Student.objects.filter(is_active=True)

    if request.method == 'POST':
        for student in students:
            status = request.POST.get(f'status_{student.id}', 'present')
            Attendance.objects.update_or_create(
                student=student,
                date=today,
                defaults={'status': status, 'taken_by': request.user.username}
            )
        messages.success(request, f'Attendance recorded for {today}.')
        return redirect('take_attendance')

    existing = {a.student_id: a.status for a in Attendance.objects.filter(date=today)}
    return render(request, 'attendance/take_attendance.html', {
        'students': students,
        'today': today,
        'existing': existing,
    })

@login_required
def attendance_history(request):
    records = Attendance.objects.select_related('student').all()

    query = request.GET.get('q', '')
    status_filter = request.GET.get('status', '')
    date_filter = request.GET.get('date', '')
    class_filter = request.GET.get('class_name', '')

    if query:
        records = records.filter(
            student__first_name__icontains=query
        ) | records.filter(
            student__last_name__icontains=query
        )

    if status_filter:
        records = records.filter(status=status_filter)

    if date_filter:
        records = records.filter(date=date_filter)

    if class_filter:
        records = records.filter(student__class_name__icontains=class_filter)

    classes = Student.objects.filter(is_active=True).values_list('class_name', flat=True).distinct().order_by('class_name')

    return render(request, 'attendance/attendance_history.html', {
        'records': records[:200],
        'query': query,
        'status_filter': status_filter,
        'date_filter': date_filter,
        'class_filter': class_filter,
        'classes': classes,
    })