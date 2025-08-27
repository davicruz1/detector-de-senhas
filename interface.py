import tkinter as tk
from tkinter import messagebox
from detector import analyze_password, build_tips

def verificar():
    senha = entrada.get()
    if not senha:
        messagebox.showwarning("Aviso", "Digite uma senha!")
        return

    resultado = analyze_password(senha)
    dicas = build_tips(senha, resultado)

    # Exibir resultado
    lbl_resultado.config(
        text=f"[{resultado['label']}] {resultado['emoji']}\n\n"
             f"Pontuação: {resultado['adjusted']} / 5"
    )

    # Exibir dicas
    txt_dicas.delete("1.0", tk.END)
    if dicas:
        for d in dicas:
            txt_dicas.insert(tk.END, f"• {d}\n")
    else:
        txt_dicas.insert(tk.END, "Boa! Sua senha parece forte. ✅")

# Janela principal
root = tk.Tk()
root.title("Detector de Senhas Fracas")
root.geometry("400x300")

# Entrada da senha
tk.Label(root, text="Digite a senha:").pack(pady=5)
entrada = tk.Entry(root, show="*", width=30)
entrada.pack(pady=5)

# Botão
tk.Button(root, text="Verificar", command=verificar).pack(pady=5)

# Resultado
lbl_resultado = tk.Label(root, text="", font=("Arial", 12, "bold"))
lbl_resultado.pack(pady=5)

# Caixa de dicas
txt_dicas = tk.Text(root, height=8, width=45)
txt_dicas.pack(pady=5)

root.mainloop()
