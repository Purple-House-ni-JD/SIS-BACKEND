import re

from django.utils import timezone

from .models import InstructorProfile, StudentProfile

_ID_RE = re.compile(r"^(\d{4})(\d{7})$")


def next_institution_numeric_id(year=None):
    year = year or timezone.now().year
    year = int(year)
    prefix = str(year)
    candidates = []

    for sid in StudentProfile.objects.filter(student_id__startswith=prefix).values_list("student_id", flat=True):
        if _ID_RE.fullmatch(sid) and int(sid[:4]) == year:
            candidates.append(int(sid))

    for eid in InstructorProfile.objects.filter(employee_id__startswith=prefix).values_list("employee_id", flat=True):
        if _ID_RE.fullmatch(eid) and int(eid[:4]) == year:
            candidates.append(int(eid))

    floor = int(f"{year}0000000")
    return str(max(candidates, default=floor) + 1)
