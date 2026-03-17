import tkinter as tk
from tkinter import messagebox
import json
import os

ARQUIVO_DADOS = "estoque_dados.json"
estoque = []
indice_editando = None

USUARIO_CORRETO = "thais"
SENHA_CORRETA = "1234"


def salvar_dados():
    with open(ARQUIVO_DADOS, "w", encoding="utf-8") as arquivo:
        json.dump(estoque, arquivo, ensure_ascii=False, indent=4)


def carregar_dados():
    estoque.clear()
    if os.path.exists(ARQUIVO_DADOS):
        with open(ARQUIVO_DADOS, "r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)
            estoque.extend(dados)


def formatar_moeda(valor):
    texto = f"{valor:,.2f}"
    texto = texto.replace(",", "X").replace(".", ",").replace("X", ".")
    return f"R$ {texto}"


def limpar_campos():
    global indice_editando
    indice_editando = None

    entry_nome.delete(0, tk.END)
    entry_quantidade.delete(0, tk.END)
    entry_preco.delete(0, tk.END)

    label_modo.config(text="Modo: Novo produto", fg="#1565c0")


def obter_produtos_filtrados():
    busca = entry_busca.get().strip().lower()

    if busca == "":
        return estoque

    return [produto for produto in estoque if busca in produto["nome"].lower()]


def atualizar_lista():
    lista.delete(0, tk.END)
    produtos = obter_produtos_filtrados()

    for produto in produtos:
        total = produto["quantidade"] * produto["preco"]
        texto = (
            f"{produto['nome']:<20} | "
            f"Qtd: {produto['quantidade']:<5} | "
            f"Preço: {formatar_moeda(produto['preco'])} | "
            f"Total: {formatar_moeda(total)}"
        )
        lista.insert(tk.END, texto)

    atualizar_resumo()


def atualizar_resumo():
    produtos = obter_produtos_filtrados()

    total_itens = sum(produto["quantidade"] for produto in produtos)
    valor_total = sum(produto["quantidade"] * produto["preco"] for produto in produtos)

    label_total_produtos.config(text=f"Produtos cadastrados: {len(produtos)}")
    label_total_itens.config(text=f"Total de itens: {total_itens}")
    label_valor_total.config(text=f"Valor total: {formatar_moeda(valor_total)}")


def adicionar_produto():
    nome = entry_nome.get().strip()
    quantidade_texto = entry_quantidade.get().strip()
    preco_texto = entry_preco.get().replace(".", "").replace(",", ".").strip()

    if nome == "" or quantidade_texto == "" or preco_texto == "":
        messagebox.showwarning("Aviso", "Preencha todos os campos.")
        return

    try:
        quantidade = int(quantidade_texto)
        preco = float(preco_texto)

        if quantidade < 0 or preco < 0:
            messagebox.showwarning("Aviso", "Digite valores válidos.")
            return

        estoque.append({
            "nome": nome,
            "quantidade": quantidade,
            "preco": preco
        })

        salvar_dados()
        atualizar_lista()
        limpar_campos()
        messagebox.showinfo("Sucesso", "Produto adicionado com sucesso!")

    except ValueError:
        messagebox.showerror("Erro", "Quantidade deve ser inteira e preço numérico.")


def encontrar_indice_real(texto_item):
    for i, produto in enumerate(estoque):
        total = produto["quantidade"] * produto["preco"]
        texto = (
            f"{produto['nome']:<20} | "
            f"Qtd: {produto['quantidade']:<5} | "
            f"Preço: {formatar_moeda(produto['preco'])} | "
            f"Total: {formatar_moeda(total)}"
        )
        if texto == texto_item:
            return i
    return None


def carregar_para_edicao():
    global indice_editando

    selecionado = lista.curselection()
    if not selecionado:
        messagebox.showwarning("Aviso", "Selecione um produto para editar.")
        return

    texto_item = lista.get(selecionado[0])
    indice_real = encontrar_indice_real(texto_item)

    if indice_real is None:
        messagebox.showerror("Erro", "Não foi possível localizar o produto.")
        return

    produto = estoque[indice_real]
    indice_editando = indice_real

    entry_nome.delete(0, tk.END)
    entry_nome.insert(0, produto["nome"])

    entry_quantidade.delete(0, tk.END)
    entry_quantidade.insert(0, str(produto["quantidade"]))

    entry_preco.delete(0, tk.END)
    entry_preco.insert(0, str(produto["preco"]).replace(".", ","))

    label_modo.config(text="Modo: Editando produto", fg="#6a1b9a")


def salvar_edicao():
    global indice_editando

    if indice_editando is None:
        messagebox.showwarning("Aviso", "Nenhum produto foi carregado para edição.")
        return

    nome = entry_nome.get().strip()
    quantidade_texto = entry_quantidade.get().strip()
    preco_texto = entry_preco.get().replace(".", "").replace(",", ".").strip()

    if nome == "" or quantidade_texto == "" or preco_texto == "":
        messagebox.showwarning("Aviso", "Preencha todos os campos.")
        return

    try:
        quantidade = int(quantidade_texto)
        preco = float(preco_texto)

        if quantidade < 0 or preco < 0:
            messagebox.showwarning("Aviso", "Digite valores válidos.")
            return

        estoque[indice_editando] = {
            "nome": nome,
            "quantidade": quantidade,
            "preco": preco
        }

        salvar_dados()
        atualizar_lista()
        limpar_campos()
        messagebox.showinfo("Sucesso", "Produto editado com sucesso!")

    except ValueError:
        messagebox.showerror("Erro", "Quantidade deve ser inteira e preço numérico.")


def remover_produto():
    selecionado = lista.curselection()
    if not selecionado:
        messagebox.showwarning("Aviso", "Selecione um produto para remover.")
        return

    texto_item = lista.get(selecionado[0])
    indice_real = encontrar_indice_real(texto_item)

    if indice_real is None:
        messagebox.showerror("Erro", "Não foi possível localizar o produto.")
        return

    resposta = messagebox.askyesno("Confirmar", "Deseja remover o produto selecionado?")
    if resposta:
        estoque.pop(indice_real)
        salvar_dados()
        atualizar_lista()
        limpar_campos()


def limpar_tudo():
    if not estoque:
        messagebox.showinfo("Informação", "Não há produtos para apagar.")
        return

    resposta = messagebox.askyesno("Confirmar", "Deseja apagar todos os produtos?")
    if resposta:
        estoque.clear()
        salvar_dados()
        atualizar_lista()
        limpar_campos()


def preencher_exemplo():
    entry_nome.delete(0, tk.END)
    entry_nome.insert(0, "Arroz")

    entry_quantidade.delete(0, tk.END)
    entry_quantidade.insert(0, "10")

    entry_preco.delete(0, tk.END)
    entry_preco.insert(0, "25,90")


def sair_do_sistema():
    resposta = messagebox.askyesno("Sair", "Deseja sair do sistema?")
    if resposta:
        janela_sistema.destroy()
        abrir_login()


def verificar_login():
    usuario = entry_usuario.get().strip()
    senha = entry_senha.get().strip()

    if usuario == USUARIO_CORRETO and senha == SENHA_CORRETA:
        janela_login.destroy()
        abrir_sistema()
    else:
        messagebox.showerror("Erro", "Usuário ou senha incorretos.")


def abrir_login():
    global janela_login, entry_usuario, entry_senha

    janela_login = tk.Tk()
    janela_login.title("Login - Sistema de Estoque")
    janela_login.geometry("420x320")
    janela_login.configure(bg="#eaf0f6")
    janela_login.resizable(False, False)

    frame_login = tk.Frame(janela_login, bg="white", bd=1, relief="solid")
    frame_login.place(relx=0.5, rely=0.5, anchor="center", width=320, height=230)

    titulo_login = tk.Label(
        frame_login,
        text="Acesso ao Sistema",
        font=("Arial", 18, "bold"),
        bg="white",
        fg="#1f2a44"
    )
    titulo_login.pack(pady=(20, 15))

    tk.Label(frame_login, text="Usuário", font=("Arial", 11, "bold"), bg="white").pack()
    entry_usuario = tk.Entry(frame_login, font=("Arial", 11), justify="center")
    entry_usuario.pack(pady=5)

    tk.Label(frame_login, text="Senha", font=("Arial", 11, "bold"), bg="white").pack(pady=(10, 0))
    entry_senha = tk.Entry(frame_login, font=("Arial", 11), justify="center", show="*")
    entry_senha.pack(pady=5)

    btn_entrar = tk.Button(
        frame_login,
        text="Entrar",
        font=("Arial", 11, "bold"),
        bg="#1565c0",
        fg="white",
        width=16,
        relief="flat",
        command=verificar_login
    )
    btn_entrar.pack(pady=18)

    janela_login.bind("<Return>", lambda event: verificar_login())
    janela_login.mainloop()


def abrir_sistema():
    global janela_sistema
    global entry_nome, entry_quantidade, entry_preco, entry_busca
    global lista
    global label_modo, label_total_produtos, label_total_itens, label_valor_total

    janela_sistema = tk.Tk()
    janela_sistema.title("Sistema de Estoque - Thais")
    janela_sistema.geometry("1200x700")
    janela_sistema.configure(bg="#f4f6fb")

    frame_menu = tk.Frame(janela_sistema, bg="#1f2a44", width=240)
    frame_menu.pack(side="left", fill="y")
    frame_menu.pack_propagate(False)

    titulo_menu = tk.Label(
        frame_menu,
        text="THAIS APP\nESTOQUE",
        font=("Arial", 18, "bold"),
        bg="#1f2a44",
        fg="white",
        justify="center"
    )
    titulo_menu.pack(pady=30)

    subtitulo_menu = tk.Label(
        frame_menu,
        text="Controle profissional",
        font=("Arial", 11),
        bg="#1f2a44",
        fg="#cfd8dc"
    )
    subtitulo_menu.pack(pady=5)

    tk.Button(
        frame_menu,
        text="Preencher Exemplo",
        font=("Arial", 11, "bold"),
        bg="#1565c0",
        fg="white",
        width=20,
        relief="flat",
        command=preencher_exemplo
    ).pack(pady=15)

    tk.Button(
        frame_menu,
        text="Limpar Campos",
        font=("Arial", 11, "bold"),
        bg="#546e7a",
        fg="white",
        width=20,
        relief="flat",
        command=limpar_campos
    ).pack(pady=10)

    tk.Button(
        frame_menu,
        text="Atualizar Painel",
        font=("Arial", 11, "bold"),
        bg="#00838f",
        fg="white",
        width=20,
        relief="flat",
        command=atualizar_lista
    ).pack(pady=10)

    tk.Button(
        frame_menu,
        text="Sair do Sistema",
        font=("Arial", 11, "bold"),
        bg="#c62828",
        fg="white",
        width=20,
        relief="flat",
        command=sair_do_sistema
    ).pack(pady=10)

    tk.Label(
        frame_menu,
        text="Python + Tkinter",
        font=("Arial", 10),
        bg="#1f2a44",
        fg="#90a4ae"
    ).pack(side="bottom", pady=20)

    frame_principal = tk.Frame(janela_sistema, bg="#f4f6fb")
    frame_principal.pack(side="right", fill="both", expand=True)

    tk.Label(
        frame_principal,
        text="Dashboard de Estoque",
        font=("Arial", 24, "bold"),
        bg="#f4f6fb",
        fg="#1f2a44"
    ).pack(pady=(20, 5))

    label_modo = tk.Label(
        frame_principal,
        text="Modo: Novo produto",
        font=("Arial", 11, "bold"),
        bg="#f4f6fb",
        fg="#1565c0"
    )
    label_modo.pack(pady=(0, 10))

    frame_cards = tk.Frame(frame_principal, bg="#f4f6fb")
    frame_cards.pack(padx=20, pady=10, fill="x")

    card_produtos = tk.Frame(frame_cards, bg="white", bd=1, relief="solid")
    card_produtos.grid(row=0, column=0, padx=10, sticky="nsew")

    card_itens = tk.Frame(frame_cards, bg="white", bd=1, relief="solid")
    card_itens.grid(row=0, column=1, padx=10, sticky="nsew")

    card_valor = tk.Frame(frame_cards, bg="white", bd=1, relief="solid")
    card_valor.grid(row=0, column=2, padx=10, sticky="nsew")

    frame_cards.columnconfigure(0, weight=1)
    frame_cards.columnconfigure(1, weight=1)
    frame_cards.columnconfigure(2, weight=1)

    tk.Label(card_produtos, text="Produtos", font=("Arial", 12, "bold"), bg="white", fg="#1f2a44").pack(pady=(15, 5))
    label_total_produtos = tk.Label(card_produtos, text="0", font=("Arial", 18, "bold"), bg="white", fg="#1f2a44")
    label_total_produtos.pack(pady=(0, 15))

    tk.Label(card_itens, text="Total de itens", font=("Arial", 12, "bold"), bg="white", fg="#2e7d32").pack(pady=(15, 5))
    label_total_itens = tk.Label(card_itens, text="0", font=("Arial", 18, "bold"), bg="white", fg="#2e7d32")
    label_total_itens.pack(pady=(0, 15))

    tk.Label(card_valor, text="Valor total", font=("Arial", 12, "bold"), bg="white", fg="#1565c0").pack(pady=(15, 5))
    label_valor_total = tk.Label(card_valor, text="R$ 0,00", font=("Arial", 18, "bold"), bg="white", fg="#1565c0")
    label_valor_total.pack(pady=(0, 15))

    frame_topo = tk.Frame(frame_principal, bg="#f4f6fb")
    frame_topo.pack(fill="x", padx=20, pady=10)

    frame_form = tk.Frame(frame_topo, bg="white", bd=1, relief="solid")
    frame_form.pack(side="left", fill="both", expand=True, padx=(0, 10))

    frame_busca = tk.Frame(frame_topo, bg="white", bd=1, relief="solid", width=260)
    frame_busca.pack(side="right", fill="y")
    frame_busca.pack_propagate(False)

    tk.Label(frame_form, text="Cadastro de produto", font=("Arial", 14, "bold"), bg="white", fg="#1f2a44").grid(
        row=0, column=0, columnspan=2, padx=15, pady=(15, 10), sticky="w"
    )

    tk.Label(frame_form, text="Nome", font=("Arial", 11, "bold"), bg="white").grid(row=1, column=0, padx=15, pady=8, sticky="e")
    entry_nome = tk.Entry(frame_form, font=("Arial", 11), width=30)
    entry_nome.grid(row=1, column=1, padx=15, pady=8, sticky="w")

    tk.Label(frame_form, text="Quantidade", font=("Arial", 11, "bold"), bg="white").grid(row=2, column=0, padx=15, pady=8, sticky="e")
    entry_quantidade = tk.Entry(frame_form, font=("Arial", 11), width=20)
    entry_quantidade.grid(row=2, column=1, padx=15, pady=8, sticky="w")

    tk.Label(frame_form, text="Preço", font=("Arial", 11, "bold"), bg="white").grid(row=3, column=0, padx=15, pady=8, sticky="e")
    entry_preco = tk.Entry(frame_form, font=("Arial", 11), width=20)
    entry_preco.grid(row=3, column=1, padx=15, pady=8, sticky="w")

    frame_botoes = tk.Frame(frame_form, bg="white")
    frame_botoes.grid(row=4, column=0, columnspan=2, pady=15)

    tk.Button(
        frame_botoes,
        text="Adicionar Produto",
        font=("Arial", 10, "bold"),
        bg="#2e7d32",
        fg="white",
        width=16,
        relief="flat",
        command=adicionar_produto
    ).grid(row=0, column=0, padx=5, pady=5)

    tk.Button(
        frame_botoes,
        text="Editar Selecionado",
        font=("Arial", 10, "bold"),
        bg="#6a1b9a",
        fg="white",
        width=16,
        relief="flat",
        command=carregar_para_edicao
    ).grid(row=0, column=1, padx=5, pady=5)

    tk.Button(
        frame_botoes,
        text="Salvar Edição",
        font=("Arial", 10, "bold"),
        bg="#00838f",
        fg="white",
        width=16,
        relief="flat",
        command=salvar_edicao
    ).grid(row=1, column=0, padx=5, pady=5)

    tk.Button(
        frame_botoes,
        text="Remover Produto",
        font=("Arial", 10, "bold"),
        bg="#c62828",
        fg="white",
        width=16,
        relief="flat",
        command=remover_produto
    ).grid(row=1, column=1, padx=5, pady=5)

    tk.Button(
        frame_botoes,
        text="Limpar Tudo",
        font=("Arial", 10, "bold"),
        bg="#ef6c00",
        fg="white",
        width=16,
        relief="flat",
        command=limpar_tudo
    ).grid(row=2, column=0, padx=5, pady=5)

    tk.Button(
        frame_botoes,
        text="Limpar Campos",
        font=("Arial", 10, "bold"),
        bg="#546e7a",
        fg="white",
        width=16,
        relief="flat",
        command=limpar_campos
    ).grid(row=2, column=1, padx=5, pady=5)

    tk.Label(frame_busca, text="Buscar produto", font=("Arial", 14, "bold"), bg="white", fg="#1f2a44").pack(pady=(15, 12))
    entry_busca = tk.Entry(frame_busca, font=("Arial", 11), width=20, justify="center")
    entry_busca.pack(pady=8)

    tk.Button(
        frame_busca,
        text="Buscar",
        font=("Arial", 10, "bold"),
        bg="#1565c0",
        fg="white",
        width=16,
        relief="flat",
        command=atualizar_lista
    ).pack(pady=8)

    tk.Button(
        frame_busca,
        text="Limpar Busca",
        font=("Arial", 10, "bold"),
        bg="#546e7a",
        fg="white",
        width=16,
        relief="flat",
        command=lambda: [entry_busca.delete(0, tk.END), atualizar_lista()]
    ).pack(pady=8)

    frame_lista = tk.Frame(frame_principal, bg="white", bd=1, relief="solid")
    frame_lista.pack(fill="both", expand=True, padx=20, pady=(0, 20))

    tk.Label(
        frame_lista,
        text="Produtos cadastrados",
        font=("Arial", 14, "bold"),
        bg="white",
        fg="#1f2a44"
    ).pack(anchor="w", padx=15, pady=(15, 10))

    scrollbar = tk.Scrollbar(frame_lista)
    scrollbar.pack(side="right", fill="y", pady=10, padx=(0, 10))

    lista = tk.Listbox(
        frame_lista,
        font=("Consolas", 11),
        bd=0,
        height=18,
        yscrollcommand=scrollbar.set
    )
    lista.pack(fill="both", expand=True, padx=15, pady=(0, 15))

    scrollbar.config(command=lista.yview)

    carregar_dados()
    atualizar_lista()

    janela_sistema.mainloop()


abrir_login()