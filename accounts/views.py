from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from .models import CustomUser

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            if user.role == 'admin':
                return redirect('admin_dashboard')
            else:
                return redirect('teacher_dashboard')
        else:
            messages.error(request, 'Invalid username or password')
    return render(request, 'accounts/login.html')

def logout_view(request):
    logout(request)
    return redirect('login')

@login_required
def admin_dashboard(request):
    total_students = 0
    try:
        from students.models import Student
        total_students = Student.objects.filter(is_active=True).count()
    except:
        pass
    total_teachers = CustomUser.objects.filter(role='teacher').count()
    return render(request, 'accounts/admin_dashboard.html', {
        'total_students': total_students,
        'total_teachers': total_teachers,
    })

@login_required
def teacher_dashboard(request):
    return render(request, 'accounts/teacher_dashboard.html')

@login_required
def teacher_list(request):
    if request.user.role != 'admin':
        messages.error(request, 'Access denied.')
        return redirect('teacher_dashboard')
    teachers = CustomUser.objects.filter(role='teacher')
    return render(request, 'accounts/teacher_list.html', {'teachers': teachers})

@login_required
def teacher_add(request):
    if request.user.role != 'admin':
        messages.error(request, 'Access denied.')
        return redirect('teacher_dashboard')
    if request.method == 'POST':
        username = request.POST['username']
        first_name = request.POST['first_name']
        last_name = request.POST['last_name']
        email = request.POST.get('email', '')
        phone = request.POST.get('phone', '')
        password = request.POST['password']
        if CustomUser.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists.')
            return redirect('teacher_add')
        user = CustomUser.objects.create_user(
            username=username,
            first_name=first_name,
            last_name=last_name,
            email=email,
            password=password,
            role='teacher',
            phone=phone,
        )
        messages.success(request, f'Teacher {username} added successfully.')
        return redirect('teacher_list')
    return render(request, 'accounts/teacher_add.html')

@login_required
def teacher_edit(request, pk):
    if request.user.role != 'admin':
        messages.error(request, 'Access denied.')
        return redirect('teacher_dashboard')
    teacher = get_object_or_404(CustomUser, pk=pk, role='teacher')
    if request.method == 'POST':
        teacher.first_name = request.POST['first_name']
        teacher.last_name = request.POST['last_name']
        teacher.email = request.POST.get('email', '')
        teacher.phone = request.POST.get('phone', '')
        if request.POST.get('password'):
            teacher.set_password(request.POST['password'])
        teacher.save()
        messages.success(request, 'Teacher updated successfully.')
        return redirect('teacher_list')
    return render(request, 'accounts/teacher_edit.html', {'teacher': teacher})

@login_required
def teacher_delete(request, pk):
    if request.user.role != 'admin':
        messages.error(request, 'Access denied.')
        return redirect('teacher_dashboard')
    teacher = get_object_or_404(CustomUser, pk=pk, role='teacher')
    teacher.delete()
    messages.success(request, 'Teacher removed successfully.')
    return redirect('teacher_list')