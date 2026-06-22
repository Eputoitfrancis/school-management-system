from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Student

@login_required
def student_list(request):
    students = Student.objects.filter(is_active=True)
    query = request.GET.get('q', '')
    class_filter = request.GET.get('class_name', '')

    if query:
        students = students.filter(first_name__icontains=query) | students.filter(last_name__icontains=query) | students.filter(parent_name__icontains=query) | students.filter(parent_phone__icontains=query)

    if class_filter:
        students = students.filter(class_name__icontains=class_filter)

    classes = Student.objects.filter(is_active=True).values_list('class_name', flat=True).distinct().order_by('class_name')

    return render(request, 'students/student_list.html', {
        'students': students,
        'query': query,
        'class_filter': class_filter,
        'classes': classes,
    })

@login_required
def student_add(request):
    if request.user.role != 'admin':
        messages.error(request, 'You do not have permission to add students.')
        return redirect('student_list')
    if request.method == 'POST':
        Student.objects.create(
            first_name=request.POST['first_name'],
            last_name=request.POST['last_name'],
            date_of_birth=request.POST['date_of_birth'],
            gender=request.POST['gender'],
            class_name=request.POST['class_name'],
            parent_name=request.POST['parent_name'],
            parent_phone=request.POST['parent_phone'],
            parent_email=request.POST.get('parent_email', ''),
            address=request.POST.get('address', ''),
        )
        messages.success(request, 'Student added successfully.')
        return redirect('student_list')
    return render(request, 'students/student_add.html')

@login_required
def student_detail(request, pk):
    student = get_object_or_404(Student, pk=pk)
    return render(request, 'students/student_detail.html', {'student': student})

@login_required
def student_delete(request, pk):
    if request.user.role != 'admin':
        messages.error(request, 'You do not have permission to delete students.')
        return redirect('student_list')
    student = get_object_or_404(Student, pk=pk)
    student.is_active = False
    student.save()
    messages.success(request, 'Student removed successfully.')
    return redirect('student_list')