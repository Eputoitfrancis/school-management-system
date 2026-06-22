from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from students.models import Student
from .models import Subject, Grade

@login_required
def subject_list(request):
    subjects = Subject.objects.all()
    if request.method == 'POST':
        if request.user.role != 'admin':
            messages.error(request, 'Only admins can add subjects.')
            return redirect('subject_list')
        Subject.objects.create(
            name=request.POST['name'],
            code=request.POST['code'],
        )
        messages.success(request, 'Subject added.')
        return redirect('subject_list')
    return render(request, 'grades/subject_list.html', {'subjects': subjects})

@login_required
def enter_grades(request):
    students = Student.objects.filter(is_active=True)
    subjects = Subject.objects.all()

    if request.method == 'POST':
        term = request.POST['term']
        year = request.POST['year']
        subject_id = request.POST['subject']
        subject = get_object_or_404(Subject, pk=subject_id)

        for student in students:
            score = request.POST.get(f'score_{student.id}', '')
            if score:
                Grade.objects.update_or_create(
                    student=student,
                    subject=subject,
                    term=term,
                    year=year,
                    defaults={'score': score, 'recorded_by': request.user.username}
                )
        messages.success(request, 'Grades saved successfully.')
        return redirect('enter_grades')

    return render(request, 'grades/enter_grades.html', {'students': students, 'subjects': subjects})

@login_required
def report_card(request, student_id):
    student = get_object_or_404(Student, pk=student_id)
    grades = Grade.objects.filter(student=student)
    return render(request, 'grades/report_card.html', {'student': student, 'grades': grades})

@login_required
def report_card_list(request):
    students = Student.objects.filter(is_active=True)
    return render(request, 'grades/report_card_list.html', {'students': students})