import tkinter as tk
from tkinter import filedialog, messagebox
from datetime import datetime
import pandas as pd
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from PyPDF2 import PdfReader, PdfWriter
from io import BytesIO
import os
from reportlab.platypus import Paragraph
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm

def draw_paragrafo_justificado(canvas, texto, x, y, largura):
    styles = getSampleStyleSheet()
    style = styles["Normal"]
    style.fontSize = 10
    style.leading = 14
    style.alignment = 4  # JUSTIFY

    paragrafo = Paragraph(texto, style)
    paragrafo.wrapOn(canvas, largura, 100)
    paragrafo.drawOn(canvas, x, y)


def quebra_texto(texto, max_caracteres):
    palavras = texto.split()
    linhas = []
    linha = ""
    for palavra in palavras:
        if len(linha + " " + palavra) <= max_caracteres:
            linha += " " + palavra if linha else palavra
        else:
            linhas.append(linha)
            linha = palavra
    if linha:
        linhas.append(linha)
    return linhas


def gerar_pdf(nome_do_paciente, encaminhamento, resumo_clinico, profissional_reconhecimento, data):
    os.makedirs("laudos_gerados", exist_ok=True)
    packet = BytesIO()
    can = canvas.Canvas(packet, pagesize=A4)

    # Preenchimento dos campos
    can.drawString(70, 668, nome_do_paciente)  #nome    
    
    linhas = quebra_texto(encaminhamento, 80)  # 80 é a quantidade máxima de caracteres por linha (ajuste conforme a fonte e largura da caixa)
    y = 563  # altura inicial da primeira linha (ajuste se quiser mais acima ou abaixo)
    for linha in linhas:
        can.drawString(70, y, linha)
        y -= 10  # altura entre linhas (espaçamento vertical)
    
    can.drawString(485, 760, data.strftime("%d/%m/%Y"))   #data
    
    # AVANÇA PARA A PÁGINA 2
    can.showPage()
    # === Página 2 ===
    linhas = quebra_texto(resumo_clinico, 80)  # 80 é a quantidade máxima de caracteres por linha (ajuste conforme a fonte e largura da caixa)
    y = 683  # altura inicial da primeira linha (ajuste se quiser mais acima ou abaixo)

    for linha in linhas:
        can.drawString(60, y, linha)
        y -= 10  # altura entre linhas (espaçamento vertical)

    can.drawString(200, 570, profissional_reconhecimento) #responsavel pelo reconhecimento
    
    can.save()
    packet.seek(0)


    #PDF
    modelo = PdfReader("Contra Referencia.pdf")
    pdf_dados = PdfReader(packet)

    saida = PdfWriter()

    # Mescla a 1ª página com os dados preenchidos
    pagina0 = modelo.pages[0]
    pagina0.merge_page(pdf_dados.pages[0])
    saida.add_page(pagina0)

    # Mescla a 2ª página do PDF com a 2ª página preenchida
    if len(modelo.pages) > 1 and len(pdf_dados.pages) > 1:
        pagina1 = modelo.pages[1]
        pagina1.merge_page(pdf_dados.pages[1])
        saida.add_page(pagina1)

    # Adiciona páginas extras do modelo (se houver)
    for i in range(2, len(modelo.pages)):
        saida.add_page(modelo.pages[i])



    saida_nome = f"laudos_gerados/{nome_do_paciente.replace(' ', '_')}.pdf"
    with open(saida_nome, "wb") as f:
        saida.write(f)
    messagebox.showinfo("PDF Gerado", f"Salvo como:\n{saida_nome}")

# === GUI ===
app = tk.Tk()
app.title("Gerador de Laudos Contra Referência")

tk.Label(app, text="Nome").pack()
entry_nome_do_paciente = tk.Entry(app, width=50)
entry_nome_do_paciente.pack()

tk.Label(app, text="Motivo do Encaminhamento").pack()
entry_encaminhamento = tk.Entry(app, width=50)
entry_encaminhamento.pack()

tk.Label(app, text="Resumo Clínico").pack()
entry_resumo_clinico = tk.Entry(app, width=50)
entry_resumo_clinico.pack()

tk.Label(app, text="Responsável pelo Reconhecimento").pack()
entry_profissional_reconhecimento = tk.Entry(app, width=50)
entry_profissional_reconhecimento.pack()

tk.Label(app, text="Data da Solicitação (dd/mm/aaaa)").pack()
entry_data = tk.Entry(app, width=20)
entry_data.pack()

def ao_gerar():
    try:
        data = datetime.strptime(entry_data.get(), "%d/%m/%Y")
        gerar_pdf(
            entry_nome_do_paciente.get(),            
            entry_encaminhamento.get(),            
            entry_resumo_clinico.get(),
            entry_profissional_reconhecimento.get(),
            data
        )
    except Exception as e:
        messagebox.showerror("Erro", str(e))

tk.Button(app, text="Gerar PDF", command=ao_gerar, bg="green", fg="white").pack(pady=10)

app.mainloop()
