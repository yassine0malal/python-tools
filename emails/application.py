from dotenv import load_dotenv
import os
import smtplib
import imaplib
import re
import email
# from email.message import EmailMessage
from email import encoders
from email.mime.base import MIMEBase
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

load_dotenv()

def send_email_with_attchement(from_email, name, password, to_email, subject, message, filename):
    #-----sedond method--------

    msg = MIMEMultipart()
    msg["From"] = name+'<'+from_email+">"
    msg["To"] = to_email
    msg["Subject"] = subject
    

    msg.attach(MIMEText(message,"plain"))

    with open(filename,"rb") as attachment:
        part = MIMEBase("application","octet-stream")
        part.set_payload(attachment.read())

        # encode to base64
        encoders.encode_base64(part)
        part.add_header("Content-Disposition",f"attachement; filename={filename}")
        msg.attach(part)
    try:
        # set up the SMTP  server
        # host and port , you can leave port empty as 465 is the default anyway 
        server = smtplib.SMTP_SSL("smtp.gmail.com",465)
        server.ehlo()
        server.login(from_email,password)
        server.sendmail(from_email,msg['To'],msg.as_string())
        server.close()
        return True
    except Exception as e:
        print("Something went wrong: "+ str(e))
        return False


# 2 other question
def filter_emails():
    mail = imaplib.IMAP4_SSL('imap.gmail.com')
    mail.login('malalyassin6@gmail.com', 'dicf blvj lauo hlwn')
    mail.select('inbox')
    result, data = mail.search(None, 'UNSEEN')
    email_ids= data[0].split()
    i=0
    for email_id in email_ids:
        if i==5 :break
        i=i+1
        print(email_id.decode())

# filter_emails()



# 3 other question
def get_email_body(msg):
    if msg.is_multipart():
        for part in msg.walk():
            if part.get_content_type() == "text/plain":
                return part.get_payload(decode=True).decode(errors="ignore")
    else:
        return msg.get_payload(decode=True).decode(errors="ignore")

def advanced_filter():
    mail = imaplib.IMAP4_SSL("imap.gmail.com")
    mail.login(os.getenv("EMAIL_ADDRESS"), os.getenv("EMAIL_PASSWORD"))
    mail.select("INBOX")

    result, data = mail.search(
        None,
        '(UNSEEN FROM "noreply@redditmail.com" SINCE 01-Jan-2024)'
    )

    print("Search result:", data)

    email_ids = data[0].split()
    print("Email IDs:", email_ids)

    for email_id in email_ids:
        print("\nFetching:", email_id)

        status, msg_data = mail.fetch(email_id, '(RFC822)')
        print("Fetch status:", status)

        msg = email.message_from_bytes(msg_data[0][1])

        subject = msg["Subject"] or ""
        print("Subject:", subject)

        body = get_email_body(msg) or ""
        print("Body preview:", body[:100])

        if re.search(r'examen|test|quiz', subject, re.IGNORECASE):
            print("✔ Sujet OK")

        if re.search(r'\d{2}/\d{2}/\d{4}', body):
            print("✔ Date OK")

        if re.search(r'examen|test|quiz', subject, re.IGNORECASE) and \
           re.search(r'\d{2}/\d{2}/\d{4}', body):
            print("E-mail correspondant trouvé")

    mail.logout()

# advanced_filter()
# 4 other question 
CATEGORIES = {
    "factures": {
        "keywords": ["facture", "invoice", "paiement"],
        "from": ["billing@", "facturation@"]
    },
    "personnel": {
        "keywords": ["cv", "recrutement", "entretien"],
        "from": ["hr@", "rh@"]
    },
    "projets": {
        "keywords": ["projet", "deadline", "rapport"],
        "from": []
    }
}
def get_category(subject, body, sender):
    text = f"{subject} {body}".lower()

    for category, rules in CATEGORIES.items():
        for keyword in rules["keywords"]:
            if keyword in text:
                return category

        for sender_rule in rules["from"]:
            if sender_rule in sender.lower():
                return category

    return "autres"
def create_mailbox_if_not_exists(mail, mailbox):
    mailboxes = mail.list()[1]
    mailbox_names = [m.decode() for m in mailboxes]

    if mailbox not in "".join(mailbox_names):
        mail.create(mailbox)
        print(f"Dossier créé : {mailbox}")

def move_email(mail, email_id, mailbox):
    mail.copy(email_id, mailbox)
    mail.store(email_id, '+FLAGS', '\\Deleted')
    mail.expunge()


def archive_by_category():
    mail = imaplib.IMAP4_SSL("imap.gmail.com")
    mail.login(os.getenv("EMAIL_ADDRESS"), os.getenv("EMAIL_PASSWORD"))
    mail.select("INBOX")

    result, data = mail.search(None, 'ALL')
    email_ids = data[0].split()

    for email_id in email_ids:
        status, msg_data = mail.fetch(email_id, '(RFC822)')
        msg = email.message_from_bytes(msg_data[0][1])

        subject = msg["Subject"] or ""
        sender = msg["From"] or ""
        body = get_email_body(msg) or ""

        category = get_category(subject, body, sender)

        create_mailbox_if_not_exists(mail, category)
        move_email(mail, email_id, category)

        print(f"Email archivé dans : {category}")

    mail.logout()
archive_by_category()