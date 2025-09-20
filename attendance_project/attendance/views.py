from django.shortcuts import render, redirect

# Create your views here.

from .models import Student, Attendance
from .forms import AttendanceForm
from datetime import date

def mark_attendance(request):
    students = Student.objects.all()
    today = date.today()

    if request.method == 'POST':
        form = AttendanceForm(request.POST, students=students)
        if form.is_valid():
            for student in students:
                is_present = form.cleaned_data.get(f'student_{student.id}', False)
                Attendance.objects.update_or_create(
                    student=student,
                    date=today,
                    defaults={'is_present': is_present}
                )
            return redirect('attendance_list')
    else:
        form = AttendanceForm(students=students)

    return render(request, 'attendance/mark_attendance.html', {'form': form})

def attendance_list(request):
    students = Student.objects.all()
    dates = Attendance.objects.values_list('date', flat=True).distinct().order_by('date')
    data = []

    for student in students:
        records = [Attendance.objects.filter(student=student, date=d).first() for d in dates]
        present_count = sum(1 for r in records if r and r.is_present)
        data.append({
            'student': student,
            'records': records,
            'present_count': present_count
        })

    return render(request, 'attendance/attendance_list.html', {
        'data': data,
        'dates': dates
    })


