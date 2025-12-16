from celery import shared_task
from .models import Loan
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
import logging


logger = logging.Logger(__name__)

@shared_task
def send_loan_notification(loan_id):
    try:
        loan = Loan.objects.get(id=loan_id)
        member_email = loan.member.user.email
        book_title = loan.book.title
        send_mail(
            subject='Book Loaned Successfully',
            message=f'Hello {loan.member.user.username},\n\nYou have successfully loaned "{book_title}".\nPlease return it by the due date.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[member_email],
            fail_silently=False,
        )
    except Loan.DoesNotExist:
        pass


# this task schedules and sends mails to members with overdue loans
@shared_task
def check_overdue_loans():
    today = timezone.now().date()

    overdue_loans = Loan.objects.select_related('member__user', 'book').filter(due_date__lt=today, is_returned=False)

    if not overdue_loans.exists():
        logger.info("No overdue loans found")
        return
    
    for loan in overdue_loans:
        member_email = loan.member.user.email
        book_title = loan.book.title
        username = loan.member.user.username


        try:
            # send email reminder
            send_mail(
                subject="Overdue Book Loan Reminder",
                message=(
                    f"Hello {username}, \n\n"
                    f"You borrowed \"{book_title}\", and it was due on {loan.due_date}. \n"
                    "Please return the book as soon as possible to avoid penalties. \n\n"
                    "Thank you."
                ),
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[member_email],
                fail_silently=False
            )

            logger.info(f"Loan Overdue email reminder sent to {member_email}")

        except Exception as e:
            logger.error(f"Failed to end overdue remainder to {member_email}: {e}")

