from dotenv import load_dotenv
import os
import imaplib
import email
import re
import smtplib
from email.message import EmailMessage

KEYWORD = "facture"
load_dotenv()

def send_alert(subject, sender):
    msg = EmailMessage()
    msg["From"] = "noreply@redditmail.com"
    msg["To"] = os.getenv("EMAIL_ADDRESS")
    msg["Subject"] = "Alerte : mot-clé détecté"

    msg.set_content(
        f"Un e-mail contenant le mot-clé a été détecté.\n\n"
        f"Expéditeur : {sender}\n"
        f"Sujet : {subject}"
    )

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(os.getenv("EMAIL_ADDRESS"), os.getenv("EMAIL_PASSWORD"))
        server.send_message(msg)

def get_email_body(msg):
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "text/plain":
                return part.get_payload(decode=True).decode(errors="ignore")
    else:
        return msg.get_payload(decode=True).decode(errors="ignore")
    return ""


def alert_system():
    mail = imaplib.IMAP4_SSL("imap.gmail.com")
    mail.login(os.getenv("EMAIL_ADDRESS"), os.getenv("EMAIL_PASSWORD"))
    mail.select("INBOX")

    result, data = mail.search(None, "ALL")  
    email_ids = data[0].split()

    print("Nombre d'emails trouvés :", len(email_ids))

    for email_id in email_ids:
        print("\nAnalyse email ID:", email_id)

        status, msg_data = mail.fetch(email_id, "(RFC822)")
        msg = email.message_from_bytes(msg_data[0][1])

        subject = msg["Subject"] or ""
        sender = msg["From"] or ""
        body = get_email_body(msg)

        print("Sujet :", subject)
        print("Contenu (100 premiers chars) :", body[:100])

        if re.search(KEYWORD, subject + body, re.IGNORECASE):
            print("Mot-clé détecté !")
            send_alert(subject, sender)

    mail.logout()
alert_system()