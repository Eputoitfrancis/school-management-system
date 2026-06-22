from django.db import models
from students.models import Student

class Subject(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20, unique=True)

    def __str__(self):
        return self.name


class Grade(models.Model):
    TERM_CHOICES = (
        ('term1', 'Term 1'),
        ('term2', 'Term 2'),
        ('term3', 'Term 3'),
    )

    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    term = models.CharField(max_length=10, choices=TERM_CHOICES)
    year = models.IntegerField()
    score = models.DecimalField(max_digits=5, decimal_places=2)
    remarks = models.CharField(max_length=100, blank=True, null=True)
    recorded_by = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        unique_together = ['student', 'subject', 'term', 'year']
        ordering = ['student', 'subject']

    def __str__(self):
        return f"{self.student} - {self.subject} - {self.term} {self.year}: {self.score}"

    def grade_letter(self):
        """Simple A-F scale, used for primary classes by default."""
        if self.score >= 80:
            return 'A'
        elif self.score >= 70:
            return 'B'
        elif self.score >= 60:
            return 'C'
        elif self.score >= 50:
            return 'D'
        else:
            return 'F'

    def uneb_division(self):
        """UNEB-style D1-D9/U scale, commonly used for PLE and O-Level."""
        score = self.score
        if score >= 90:
            return 'D1'
        elif score >= 80:
            return 'D2'
        elif score >= 70:
            return 'C3'
        elif score >= 65:
            return 'C4'
        elif score >= 60:
            return 'C5'
        elif score >= 55:
            return 'C6'
        elif score >= 50:
            return 'P7'
        elif score >= 40:
            return 'P8'
        elif score >= 30:
            return 'F9'
        else:
            return 'U'

    def grade_display(self):
        """Picks the grading style based on the student's class level."""
        class_name = self.student.class_name.upper()
        if class_name.startswith('P'):  # Primary classes e.g. P1-P7
            return self.uneb_division()
        else:  # Secondary or others
            return self.grade_letter()