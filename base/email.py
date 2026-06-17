from django.conf import settings
from django.core.mail import send_mail, EmailMessage
import os
from base.helper import save_pdf


def send_account_activation_email(email,email_token):
    try:
        subject = "Verify your email"
        message = f"Click on the link to verify your email: {settings.DOMAIN}/account/activate/{email_token}"
        email_from = settings.EMAIL_HOST_USER
        send_mail(subject,message,email_from,[email],fail_silently=False)
    except Exception as e:
        print(e)


def send_invoice_email(email, cart):
    try:
        # 1. Render HTML context and generate invoice PDF
        params = {'cart': cart}
        file_name, success = save_pdf(params)
        
        if not success:
            print("Failed to generate PDF for invoice email.")
            return False
            
        # 2. Construct the absolute file path
        file_path = os.path.join(str(settings.BASE_DIR), 'public', 'static', f"{file_name}.pdf")
        
        # 3. Build EmailMessage
        subject = f"Order Confirmed - Invoice #{cart.razorpay_order_id}"
        body = f"Hi {cart.user.first_name or cart.user.username},\n\nThank you for shopping with us! Your payment was successful.\n\nPlease find your order invoice attached to this email.\n\nOrder ID: {cart.razorpay_order_id}\n\nRegards,\nShopease Team"
        email_from = settings.EMAIL_HOST_USER
        
        email_msg = EmailMessage(
            subject=subject,
            body=body,
            from_email=email_from,
            to=[email]
        )
        
        # 4. Attach PDF file
        email_msg.attach_file(file_path)
        
        # 5. Send the email
        email_msg.send(fail_silently=False)
        print(f"Invoice email successfully sent to {email}")
        return True
    except Exception as e:
        print(f"Error in sending invoice email: {e}")
        return False