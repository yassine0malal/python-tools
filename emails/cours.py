import smtplib
from email.message import EmailMessage

email = input("SENDER EMAIL: ")
reciever_email = input("RECIEVER EMAIL: ")
subjet = input("SUBJECT: ")
message = input("MESSAGE: ")
text = f"Subject: {subjet}\n\n{message}"
server = smtplib.SMTP("smtp.gmail.com",587)
server.starttls()
server.login(email,"dicf blvj lauo hlwn")
server.sendmail(email,reciever_email,text)
print("Email has been sent to "+reciever_email)
