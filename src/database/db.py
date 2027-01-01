from src.database.config import supabase

import bcrypt
import hashlib
import secrets

from uuid import UUID



# PASSWORD HELPERS


def hash_pass(pwd):

    return bcrypt.hashpw(
        pwd.encode(),
        bcrypt.gensalt()
    ).decode()


def check_pass(pwd, hashed):

    return bcrypt.checkpw(
        pwd.encode(),
        hashed.encode()
    )



# TEACHER AUTHENTICATION


def check_username_exists(username):

    response = (
        supabase.table("teachers")
        .select("username")
        .eq("username", username)
        .execute()
    )

    return len(response.data) > 0


def create_teacher(username, password, name):

    data = {
        "username": username,
        "password": hash_pass(password),
        "name": name
    }

    response = (
        supabase.table("teachers")
        .insert(data)
        .execute()
    )

    return response.data


def teacher_login(username, password):

    response = (
        supabase.table("teachers")
        .select("*")
        .eq("username", username)
        .execute()
    )

    if response.data:

        teacher = response.data[0]

        if check_pass(password, teacher["password"]):

            return teacher

    return None



# TEACHER ACCOUNT RECOVERY


def _recovery_code_hash(code):

    return hashlib.sha256(
        code.encode("utf-8")
    ).hexdigest()


def generate_teacher_recovery_code(
    teacher_id,
    username,
    password
):

    if not password or len(password.encode("utf-8")) > 72:

        return None

    teacher = teacher_login(username, password)

    if not teacher or teacher["teacher_id"] != teacher_id:

        return None

    code = secrets.token_urlsafe(32)

    response = (
        supabase.table("teachers")
        .update({
            "recovery_code_hash": _recovery_code_hash(code)
        })
        .eq("teacher_id", teacher_id)
        .eq("password", teacher["password"])
        .execute()
    )

    return code if response.data else None


def recover_teacher_account(code, new_password=None):

    code = code.strip()

    if len(code) != 43:

        return None

    if new_password is not None:

        if (
            len(new_password) < 12
            or len(new_password.encode("utf-8")) > 72
        ):

            raise ValueError("Invalid password length.")

    replacement = secrets.token_urlsafe(32)

    changes = {
        "recovery_code_hash": _recovery_code_hash(replacement)
    }

    if new_password is not None:

        changes["password"] = hash_pass(new_password)

    response = (
        supabase.table("teachers")
        .update(changes)
        .eq("recovery_code_hash", _recovery_code_hash(code))
        .execute()
    )

    if not response.data:

        return None

    return response.data[0]["username"], replacement



# STUDENT MANAGEMENT


def get_all_students():

    response = (
        supabase.table("students")
        .select("*")
        .execute()
    )

    return response.data


def create_student(
    new_name,
    face_embedding=None,
    voice_embedding=None
):

    data = {
        "name": new_name,
        "face_embedding": face_embedding,
        "voice_embedding": voice_embedding
    }

    response = (
        supabase.table("students")
        .insert(data)
        .execute()
    )

    return response.data



# SUBJECT MANAGEMENT


def check_subject_code_exists(subject_code):

    subject_code = subject_code.strip().upper()

    response = (
        supabase.table("subjects")
        .select("subject_id")
        .eq("subject_code", subject_code)
        .execute()
    )

    return bool(response.data)


def create_subject(subject_code, name, section, teacher_id):

    subject_code = subject_code.strip().upper()

    if not subject_code:

        raise ValueError("Subject code cannot be empty.")

    if check_subject_code_exists(subject_code):

        raise ValueError("This subject code already exists.")

    data = {
        "subject_code": subject_code,
        "name": name,
        "section": section,
        "teacher_id": teacher_id
    }

    response = (
        supabase.table("subjects")
        .insert(data)
        .execute()
    )

    return response.data


def get_teacher_subjects(teacher_id):

    response = (
        supabase.table("subjects")
        .select("*, subject_students(count), attendance_logs(timestamp)")
        .eq("teacher_id", teacher_id)
        .execute()
    )

    subjects = response.data

    for sub in subjects:

        sub["total_students"] = (
            sub.get("subject_students", [{}])[0].get("count", 0)
            if sub.get("subject_students")
            else 0
        )

        attendance = sub.get("attendance_logs", [])

        unique_sessions = len(
            set(log["timestamp"] for log in attendance)
        )

        sub["total_classes"] = unique_sessions

        sub.pop("subject_students", None)
        sub.pop("attendance_logs", None)

    return subjects


def get_enrolled_students_for_subject(subject_id):

    response = (
        supabase.table("subject_students")
        .select("students(student_id,name)")
        .eq("subject_id", subject_id)
        .execute()
    )

    return response.data or []



# INVITATION LINK AND QR CODE ENROLLMENT


def get_subject_by_invite_token(invite_token):

    try:

        invite_token = str(UUID(invite_token))

    except (ValueError, TypeError, AttributeError):

        return None

    response = (
        supabase.table("subjects")
        .select("subject_id, name, subject_code")
        .eq("invite_token", invite_token)
        .execute()
    )

    if response.data:

        return response.data[0]

    return None


def is_student_enrolled(student_id, subject_id):

    response = (
        supabase.table("subject_students")
        .select("student_id")
        .eq("student_id", student_id)
        .eq("subject_id", subject_id)
        .execute()
    )

    return bool(response.data)


def enroll_student_to_subject(student_id, subject_id):

    if is_student_enrolled(student_id, subject_id):

        return None

    data = {
        "student_id": student_id,
        "subject_id": subject_id
    }

    response = (
        supabase.table("subject_students")
        .insert(data)
        .execute()
    )

    return response.data


def unenroll_student_to_subject(student_id, subject_id):

    response = (
        supabase.table("subject_students")
        .delete()
        .eq("student_id", student_id)
        .eq("subject_id", subject_id)
        .execute()
    )

    return response.data


def get_student_subjects(student_id):

    response = (
        supabase.table("subject_students")
        .select(
            "*, subjects(subject_id,name,subject_code,section,teacher_id)"
        )
        .eq("student_id", student_id)
        .execute()
    )

    return response.data



# ATTENDANCE MANAGEMENT


def get_student_attendance(student_id):

    response = (
        supabase.table("attendance_logs")
        .select(
            "*, subjects(subject_id,name,subject_code,section,teacher_id)"
        )
        .eq("student_id", student_id)
        .execute()
    )

    return response.data


def create_attendance(logs):

    response = (
        supabase.table("attendance_logs")
        .insert(logs)
        .execute()
    )

    return response.data


def get_attendance_for_teacher(teacher_id):

    response = (
        supabase.table("attendance_logs")
        .select("*, subjects!inner(*)")
        .eq("subjects.teacher_id", teacher_id)
        .execute()
    )

    return response.data