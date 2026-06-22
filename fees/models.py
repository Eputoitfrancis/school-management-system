from django.db import models
from students.models import Student

class FeeStructure(models.Model):
    TERM_CHOICES = (
        ('term1', 'Term 1'),
        ('term2', 'Term 2'),
        ('term3', 'Term 3'),
    )
    class_name = models.CharField(max_length=50, help_text="e.g. P3, S2")
    term = models.CharField(max_length=10, choices=TERM_CHOICES)
    year = models.IntegerField()
    amount = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        unique_together = ['class_name', 'term', 'year']

    def __str__(self):
        return f"{self.class_name} - {self.term} {self.year}: {self.amount}"


class FeePayment(models.Model):
    METHOD_CHOICES = (
        ('cash', 'Cash'),
        ('mobile_money', 'Mobile Money'),
        ('bank', 'Bank Transfer'),
    )
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    term = models.CharField(max_length=10, choices=FeeStructure.TERM_CHOICES)
    year = models.IntegerField()
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2)
    method = models.CharField(max_length=20, choices=METHOD_CHOICES, default='cash')
    date_paid = models.DateField(auto_now_add=True)
    recorded_by = models.CharField(max_length=100, blank=True, null=True)
    notes = models.CharField(max_length=200, blank=True, null=True)

    class Meta:
        ordering = ['-date_paid']

    def __str__(self):
        return f"{self.student} - {self.term} {self.year}: {self.amount_paid}"