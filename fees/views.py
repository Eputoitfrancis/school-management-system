from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum
from students.models import Student
from .models import FeeStructure, FeePayment

@login_required
def fee_structure_list(request):
    structures = FeeStructure.objects.all().order_by('class_name', 'year', 'term')
    if request.method == 'POST':
        if request.user.role != 'admin':
            messages.error(request, 'Only admins can set fee structures.')
            return redirect('fee_structure_list')
        FeeStructure.objects.update_or_create(
            class_name=request.POST['class_name'],
            term=request.POST['term'],
            year=request.POST['year'],
            defaults={'amount': request.POST['amount']}
        )
        messages.success(request, 'Fee structure saved.')
        return redirect('fee_structure_list')
    return render(request, 'fees/fee_structure_list.html', {'structures': structures})


@login_required
def fee_overview(request):
    students = Student.objects.filter(is_active=True)

    query = request.GET.get('q', '')
    class_filter = request.GET.get('class_name', '')
    balance_filter = request.GET.get('balance', '')

    if query:
        students = students.filter(
            first_name__icontains=query
        ) | students.filter(
            last_name__icontains=query
        )

    if class_filter:
        students = students.filter(class_name__icontains=class_filter)

    classes = Student.objects.filter(is_active=True).values_list('class_name', flat=True).distinct().order_by('class_name')

    data = []
    for student in students:
        expected = FeeStructure.objects.filter(class_name=student.class_name).aggregate(total=Sum('amount'))['total'] or 0
        paid = FeePayment.objects.filter(student=student).aggregate(total=Sum('amount_paid'))['total'] or 0
        balance = expected - paid
        if balance_filter == 'defaulters' and balance <= 0:
            continue
        if balance_filter == 'cleared' and balance > 0:
            continue
        data.append({
            'student': student,
            'expected': expected,
            'paid': paid,
            'balance': balance,
        })

    return render(request, 'fees/fee_overview.html', {
        'data': data,
        'query': query,
        'class_filter': class_filter,
        'balance_filter': balance_filter,
        'classes': classes,
    })


@login_required
def student_fee_detail(request, student_id):
    student = get_object_or_404(Student, pk=student_id)
    payments = FeePayment.objects.filter(student=student)
    expected = FeeStructure.objects.filter(class_name=student.class_name).aggregate(total=Sum('amount'))['total'] or 0
    paid = payments.aggregate(total=Sum('amount_paid'))['total'] or 0
    balance = expected - paid

    if request.method == 'POST':
        if request.user.role != 'admin':
            messages.error(request, 'Only admins can record payments.')
            return redirect('student_fee_detail', student_id=student.id)
        FeePayment.objects.create(
            student=student,
            term=request.POST['term'],
            year=request.POST['year'],
            amount_paid=request.POST['amount_paid'],
            method=request.POST['method'],
            recorded_by=request.user.username,
            notes=request.POST.get('notes', ''),
        )
        messages.success(request, 'Payment recorded.')
        return redirect('student_fee_detail', student_id=student.id)

    return render(request, 'fees/student_fee_detail.html', {
        'student': student,
        'payments': payments,
        'expected': expected,
        'paid': paid,
        'balance': balance,
    })