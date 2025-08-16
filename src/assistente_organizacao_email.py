import imaplib
import email
from email.header import decode_header
import os
import re
import datetime
import tkinter as tk
from tkinter import messagebox
import webbrowser

def decodificar_assunto(subject_header):
    try:
        subject, encoding = decode_header(subject_header)[0]
        if isinstance(subject, bytes):
            return subject.decode(encoding if encoding else 'utf-8', errors='replace')
        else:
            return subject
    except Exception:
        return subject_header

def clean_text(text):
    return re.sub(r'[\\/*?:"<>|]', "", text)

def salvar_anexos(msg, pasta_destino):
    if not os.path.isdir(pasta_destino):
        os.makedirs(pasta_destino)
    for part in msg.walk():
        if part.get_content_maintype() == 'multipart':
            continue
        if part.get('Content-Disposition') is None:
            continue
        filename = part.get_filename()
        if filename:
            filename = decode_header(filename)[0][0]
            if isinstance(filename, bytes):
                filename = filename.decode(errors='replace')
            filename = clean_text(filename)
            filepath = os.path.join(pasta_destino, filename)
            with open(filepath, "wb") as f:
                f.write(part.get_payload(decode=True))
            print(f"Salvo: {filepath}")

def processar_pasta(mail, pasta, data_desde, codigo_item):
    status, select_data = mail.select(pasta)
    if status != 'OK':
        print(f"Erro ao selecionar a pasta {pasta}: {select_data}")
        return 0

    data_str = data_desde.strftime("%d-%b-%Y")
    status, data = mail.search(None, f'(SINCE {data_str})')
    if status != 'OK':
        print(f"Erro na busca na pasta {pasta}: {data}")
        return 0

    mail_ids = data[0].split()
    total_emails = len(mail_ids)
    print(f"Pasta '{pasta}': total emails desde {data_str}: {total_emails}")

    encontrados = 0
    for i, mail_id in enumerate(mail_ids, 1):
        status, msg_data = mail.fetch(mail_id, '(RFC822)')
        if status != 'OK':
            print(f"Erro ao buscar email id {mail_id.decode()}")
            continue
        for response_part in msg_data:
            if isinstance(response_part, tuple):
                msg = email.message_from_bytes(response_part[1])
                subject = decodificar_assunto(msg["Subject"])
                if codigo_item.upper() in subject.upper():
                    encontrados += 1
                    print(f"[{pasta}] ({i}/{total_emails}) Encontrado: {subject}")
                    pasta_destino = clean_text(codigo_item)
                    salvar_anexos(msg, pasta_destino)
                else:
                    print(f"[{pasta}] ({i}/{total_emails}) Processado")
    return encontrados

def open_web_link():
    webbrowser.open_new("https://support.google.com/accounts/answer/185833?hl=pt-BR")



def baixar_emails():
    EMAIL = email_entry.get()
    PASSWORD = password_entry.get()
    CODIGO_ITEM = codigo_entry.get()
    IMAP_SERVER = "imap.gmail.com"
    IMAP_PORT = 993

    try:
        mail = imaplib.IMAP4_SSL(IMAP_SERVER, IMAP_PORT)
        mail.login(EMAIL, PASSWORD)
        hoje = datetime.datetime.now()
        dois_dias_atras = hoje - datetime.timedelta(days=2)
        total_encontrados = 0
        total_encontrados += processar_pasta(mail, "INBOX", dois_dias_atras, CODIGO_ITEM)
        total_encontrados += processar_pasta(mail, '"[Gmail]/E-mails enviados"', dois_dias_atras, CODIGO_ITEM)
        mail.logout()
        messagebox.showinfo("Concluído", f"Total de emails encontrados com código {CODIGO_ITEM}: {total_encontrados}")
    except Exception as e:
        messagebox.showerror("Erro", str(e))

# --- Tkinter GUI ---
root = tk.Tk()
root.title("Baixar Email")
root.geometry("400x300")
root.config(bg="#f0f0f0")

tk.Label(root, text="Email (Gmail):", bg="#f0f0f0").pack(pady=(10,0))
email_entry = tk.Entry(root, width=40)
email_entry.pack()

tk.Label(root, text="Senha de APP (não a senha normal!)\n Caso ainda não tenha criado sua Senha de APP acesse pelo botão abaixo  :", bg="#f0f0f0").pack(pady=(10,0))
password_entry = tk.Entry(root, show="*", width=40)
password_entry.pack()

link_button = tk.Button(root, text="Criar senha de APP", command=open_web_link, bg="#2196F3", fg="white")
link_button.pack(pady=5)

tk.Label(root, text="Código para pesquisar:", bg="#f0f0f0").pack(pady=(10,0))
codigo_entry = tk.Entry(root, width=40)
codigo_entry.pack()

baixar_btn = tk.Button(root, text="Baixar Emails", command=baixar_emails, bg="#4CAF50", fg="white")
baixar_btn.pack(pady=20)

root.mainloop()


