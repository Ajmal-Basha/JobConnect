
"""
JobConnect - Email Delivery Service

Purpose:
    Handle outgoing application emails using SMTP.

Responsibilities:
    1. Validate SMTP configuration.
    2. Generate email verification URLs.
    3. Construct plain-text and HTML email messages.
    4. Establish secure SMTP connections.
    5. Authenticate with the SMTP server when credentials are configured.
    6. Send verification emails.
    7. Handle delivery failures safely.

Security:
    - SMTP passwords are never logged.
    - Verification tokens are never logged.
    - SMTP connections use TLS when configured.
"""

import logging
import smtplib
import ssl

from email.message import EmailMessage
from html import escape
from urllib.parse import urlencode

from app.core.config import settings


# =========================================================
# 1. LOGGER
# =========================================================

logger = logging.getLogger(__name__)


# =========================================================
# 2. CUSTOM EMAIL EXCEPTIONS
# =========================================================

class EmailServiceException(Exception):
    """Base exception for email service failures."""


class SMTPConfigurationException(EmailServiceException):
    """Raised when SMTP configuration is incomplete."""


class EmailDeliveryException(EmailServiceException):
    """Raised when an email cannot be delivered."""


# =========================================================
# 3. SMTP CONFIGURATION VALIDATION
# =========================================================

def validate_smtp_configuration() -> None:
    """
    Validate the SMTP configuration before sending an email.

    Required:
        - SMTP host
        - Sender email address

    Optional:
        - SMTP username and password

    SMTP authentication is performed only when credentials
    are configured.
    """

    if not settings.smtp_host:
        raise SMTPConfigurationException(
            "SMTP host is not configured."
        )

    if not settings.smtp_from_email:
        raise SMTPConfigurationException(
            "SMTP sender email address is not configured."
        )

    if bool(settings.smtp_username) != bool(settings.smtp_password):
        raise SMTPConfigurationException(
            "SMTP username and password must be configured together."
        )


# =========================================================
# 4. VERIFICATION URL GENERATION
# =========================================================

def build_verification_url(token: str) -> str:
    """
    Generate the frontend email verification URL.

    Example:
        http://localhost:5173/verify-email?token=<token>

    The frontend will later submit this token to the
    backend verification endpoint.
    """

    if not token or not token.strip():
        raise ValueError("Verification token cannot be empty.")

    query_string = urlencode({
        "token": token,
    })

    return (
        f"{settings.frontend_url.rstrip('/')}"
        f"/verify-email?{query_string}"
    )


# =========================================================
# 5. EMAIL MESSAGE CONSTRUCTION
# =========================================================

def create_verification_email(
    recipient_email: str,
    verification_token: str,
    full_name: str,
) -> EmailMessage:
    """
    Construct a multipart verification email.

    The email contains:
        1. Plain-text content.
        2. HTML content.

    Both versions contain the same verification URL.
    """

    verification_url = build_verification_url(
        verification_token
    )

    safe_name = escape(full_name.strip() or "User")

    message = EmailMessage()

    message["Subject"] = "Verify your JobConnect email address"
    message["From"] = str(settings.smtp_from_email)
    message["To"] = recipient_email

    # -----------------------------------------------------
    # Plain-text email
    # -----------------------------------------------------

    plain_text = f"""
Hello {full_name},

Welcome to JobConnect!

Thank you for creating your account.

Please verify your email address by opening the following link:

{verification_url}

If you did not create this account, you can ignore this email.

Regards,
JobConnect Team
"""

    message.set_content(plain_text.strip())

    # -----------------------------------------------------
    # HTML email
    # -----------------------------------------------------

    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Verify your JobConnect account</title>
    </head>

    <body style="
        margin: 0;
        padding: 30px;
        background-color: #f4f6f9;
        font-family: Arial, sans-serif;
    ">

        <div style="
            max-width: 560px;
            margin: auto;
            padding: 35px;
            background-color: #ffffff;
            border-radius: 10px;
        ">

            <h1 style="color: #2563eb;">
                JobConnect
            </h1>

            <h2>Hello {safe_name},</h2>

            <p>
                Welcome to JobConnect!
            </p>

            <p>
                Thank you for creating your account.
                Please verify your email address to activate
                your account.
            </p>

            <div style="margin: 30px 0;">

                <a href="{escape(verification_url, quote=True)}"
                   style="
                       display: inline-block;
                       padding: 14px 24px;
                       color: #ffffff;
                       background-color: #2563eb;
                       text-decoration: none;
                       border-radius: 6px;
                       font-weight: bold;
                   ">
                    Verify Email Address
                </a>

            </div>

            <p>
                If the button does not work, copy and paste
                the following URL into your browser:
            </p>

            <p style="word-break: break-all;">
                <a href="{escape(verification_url, quote=True)}">
                    {escape(verification_url)}
                </a>
            </p>

            <p>
                If you did not create this account,
                you can safely ignore this email.
            </p>

            <hr style="border: 0; border-top: 1px solid #eeeeee;">

            <p style="color: #777777; font-size: 12px;">
                Regards,<br>
                JobConnect Team
            </p>

        </div>

    </body>
    </html>
    """

    message.add_alternative(
        html_content,
        subtype="html",
    )

    return message


# =========================================================
# 6. SMTP EMAIL DELIVERY
# =========================================================

def send_verification_email(
    recipient_email: str,
    verification_token: str,
    full_name: str,
) -> None:
    """
    Send an email verification message using SMTP.

    Args:
        recipient_email:
            Destination email address.

        verification_token:
            Raw verification token. Never logged or stored
            by this service.

        full_name:
            Recipient's display name.

    Raises:
        SMTPConfigurationException:
            If required SMTP settings are missing.

        EmailDeliveryException:
            If the SMTP server rejects or cannot deliver
            the message.
    """

    validate_smtp_configuration()

    message = create_verification_email(
        recipient_email=recipient_email,
        verification_token=verification_token,
        full_name=full_name,
    )

    try:

        # -------------------------------------------------
        # Establish SMTP connection
        # -------------------------------------------------

        with smtplib.SMTP(
            host=settings.smtp_host,
            port=settings.smtp_port,
            timeout=10,
        ) as smtp:

            smtp.ehlo()

            # ---------------------------------------------
            # Enable TLS when configured
            # ---------------------------------------------

            if settings.smtp_use_tls:

                smtp.starttls(
                    context=ssl.create_default_context()
                )

                smtp.ehlo()

            # ---------------------------------------------
            # Authenticate when credentials are configured
            # ---------------------------------------------

            if settings.smtp_username and settings.smtp_password:

                smtp.login(
                    settings.smtp_username,
                    settings.smtp_password.get_secret_value(),
                )

            # ---------------------------------------------
            # Send email
            # ---------------------------------------------

            smtp.send_message(message)

        logger.info(
            "Verification email delivery accepted by SMTP server."
        )

    except (smtplib.SMTPException, OSError, TimeoutError) as exc:

        # Do not log exception text because SMTP responses
        # can contain sensitive server information.

        logger.error(
            "Verification email delivery failed. Error type: %s",
            type(exc).__name__,
        )

        raise EmailDeliveryException(
            "Unable to deliver the verification email."
        ) from exc
