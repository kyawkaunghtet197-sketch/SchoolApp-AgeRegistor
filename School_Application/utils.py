from datetime import datetime

def calculate_age(dob, ref_date):
    # ref_date is d.m.yyyy string
    target_date = datetime.strptime(ref_date, '%d.%m.%Y').date()
    age = target_date.year - dob.year - ((target_date.month, target_date.day) < (dob.month, dob.day))
    return age