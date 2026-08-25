import os
import uuid
from werkzeug.utils import secure_filename
from flask import current_app
from backend.models import db, Resume, Notification


def allowed_file(filename):
    """Checks if file has .pdf extension."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in current_app.config.get('ALLOWED_EXTENSIONS', {'pdf'})


def is_valid_pdf_stream(stream):
    """
    Validates PDF header bytes (%PDF-) to prevent malicious file uploads disguised as PDF.
    """
    header = stream.read(5)
    stream.seek(0)  # Reset stream position after reading
    return header.startswith(b'%PDF-')


def save_student_resume(user, file):
    """
    Securely saves a student's PDF resume, validates format and size, and updates the Resume model.
    """
    if not file or not file.filename:
        return False, "No file selected for upload."

    original_name = secure_filename(file.filename)
    if not original_name:
        original_name = "resume.pdf"

    if not allowed_file(original_name):
        return False, "Invalid file format. Only PDF documents (.pdf) are allowed."

    # Validate PDF content header
    if not is_valid_pdf_stream(file.stream):
        return False, "Invalid file content. The uploaded file is not a valid PDF document."

    # Check file size
    file.seek(0, os.SEEK_END)
    file_size = file.tell()
    file.seek(0)

    max_size = current_app.config.get('MAX_CONTENT_LENGTH', 5 * 1024 * 1024)
    if file_size > max_size:
        return False, f"File size ({file_size / (1024*1024):.1f} MB) exceeds maximum allowed limit of {max_size / (1024*1024):.0f} MB."

    if file_size == 0:
        return False, "The uploaded file is empty."

    # Prepare upload directory
    upload_dir = current_app.config.get('UPLOAD_FOLDER')
    os.makedirs(upload_dir, exist_ok=True)

    # Generate secure unique filename
    unique_filename = f"resume_user_{user.id}_{uuid.uuid4().hex[:8]}.pdf"
    file_path = os.path.join(upload_dir, unique_filename)

    # Delete existing old resume file if present
    if user.resume:
        try:
            if os.path.exists(user.resume.file_path):
                os.remove(user.resume.file_path)
        except Exception:
            pass

    # Save new file to disk
    file.save(file_path)

    # Update or create Resume record
    if user.resume:
        user.resume.filename = unique_filename
        user.resume.original_name = original_name
        user.resume.file_path = file_path
        user.resume.file_size = file_size
        user.resume.mime_type = 'application/pdf'
    else:
        resume = Resume(
            user_id=user.id,
            filename=unique_filename,
            original_name=original_name,
            file_path=file_path,
            file_size=file_size,
            mime_type='application/pdf'
        )
        db.session.add(resume)

    # Create notification for student
    notif = Notification(
        user_id=user.id,
        title="Resume Uploaded",
        message=f"Your resume '{original_name}' was successfully uploaded and verified.",
        type="success",
        link="/student/resume"
    )
    db.session.add(notif)
    db.session.commit()

    return True, "Resume uploaded and verified successfully!"


def delete_student_resume(user):
    """Deletes a student's resume file and database record."""
    if not user.resume:
        return False, "No resume found to delete."

    try:
        if os.path.exists(user.resume.file_path):
            os.remove(user.resume.file_path)
    except Exception:
        pass

    db.session.delete(user.resume)
    db.session.commit()
    return True, "Resume deleted successfully."


def get_student_resume_path(requesting_user, target_user_id):
    """
    Enforces authorization rules before returning the physical file path:
    - Admins can download any student resume
    - Students can ONLY download their own resume
    """
    if requesting_user.role != 'admin' and requesting_user.id != target_user_id:
        return None, "Unauthorized access to requested document."

    target_resume = Resume.query.filter_by(user_id=target_user_id).first()
    if not target_resume or not os.path.exists(target_resume.file_path):
        return None, "Resume file not found on server."

    return target_resume, None
