"""Interface gráfica do Programa Ringo (tkinter)."""

import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime
from typing import Any, Callable, Dict, List, Optional

from gerenciador_dados import GerenciadorDados


def formatar_moeda(valor: float) -> str:
    """Formata valor como moeda brasileira."""
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def formatar_valor_transacao(valor: float) -> str:
    """Formata valor de transação com sinal explícito."""
    sinal = "+" if valor >= 0 else "-"
    return f"{sinal}{formatar_moeda(abs(valor))}"


def formatar_linha_historico(transacao: Dict[str, Any]) -> str:
    """Monta linha legível para o histórico do aluno."""
    data = datetime.fromisoformat(transacao["data_hora"])
    data_fmt = data.strftime("%d/%m %H:%M")
    valor_fmt = formatar_valor_transacao(transacao["valor"])
    saldo_fmt = formatar_moeda(transacao["saldo_resultante"])
    return f"{data_fmt} | {transacao['descricao']} | {valor_fmt} | Saldo: {saldo_fmt}"


class ModalNovoAluno(tk.Toplevel):
    """Janela modal para cadastro de novo aluno."""

    def __init__(
        self,
        master: tk.Misc,
        gerenciador: GerenciadorDados,
        ao_confirmar: Callable[[str], None],
    ) -> None:
        super().__init__(master)
        self.gerenciador = gerenciador
        self.ao_confirmar = ao_confirmar

        self.title("Novo Aluno")
        self.resizable(False, False)
        self.transient(master)
        self.grab_set()

        ttk.Label(self, text="Nome:").grid(row=0, column=0, padx=10, pady=(12, 4), sticky="w")
        self.campo_nome = ttk.Entry(self, width=32)
        self.campo_nome.grid(row=1, column=0, padx=10, pady=(0, 8))
        self.campo_nome.focus_set()

        botoes = ttk.Frame(self)
        botoes.grid(row=2, column=0, pady=(0, 12))
        ttk.Button(botoes, text="Confirmar", command=self._confirmar).pack(side="left", padx=6)
        ttk.Button(botoes, text="Cancelar", command=self.destroy).pack(side="left", padx=6)

        self.bind("<Return>", lambda _e: self._confirmar())
        self.campo_nome.bind("<Return>", lambda _e: self._confirmar())

    def _confirmar(self) -> None:
        """Valida e persiste o novo aluno."""
        nome = self.campo_nome.get()
        ok, mensagem = self.gerenciador.adicionar_aluno(nome)
        if not ok:
            messagebox.showwarning("Cadastro", mensagem, parent=self)
            return
        self.ao_confirmar(nome.strip())
        self.destroy()


class ModalLimparHistorico(tk.Toplevel):
    """Janela de confirmação para limpar histórico de todos os alunos."""

    def __init__(self, master: tk.Misc) -> None:
        super().__init__(master)
        self.confirmado = False
        self.zerar_saldos = False

        self.title("Limpar histórico")
        self.resizable(False, False)
        self.transient(master)
        self.grab_set()

        ttk.Label(
            self,
            text="Deseja limpar o histórico de transações de todos os alunos?",
            wraplength=360,
        ).pack(anchor="w", padx=16, pady=(16, 8))

        self.var_zerar_saldos = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            self,
            text="Limpar o saldo atual dos alunos também",
            variable=self.var_zerar_saldos,
        ).pack(anchor="w", padx=16, pady=(0, 12))

        botoes = ttk.Frame(self)
        botoes.pack(pady=(0, 16))
        ttk.Button(botoes, text="Confirmar", command=self._confirmar).pack(side="left", padx=6)
        ttk.Button(botoes, text="Cancelar", command=self.destroy).pack(side="left", padx=6)

    def _confirmar(self) -> None:
        """Confirma a operação com a opção de zerar saldos."""
        self.confirmado = True
        self.zerar_saldos = self.var_zerar_saldos.get()
        self.destroy()


class ModalGerenciarAcoes(tk.Toplevel):
    """Janela modal para listar, cadastrar e remover ações de saldo."""

    def __init__(
        self,
        master: tk.Misc,
        gerenciador: GerenciadorDados,
        ao_alterar: Callable[[], None],
    ) -> None:
        super().__init__(master)
        self.gerenciador = gerenciador
        self.ao_alterar = ao_alterar

        self.title("Gerenciar Ações")
        self.geometry("520x420")
        self.minsize(480, 380)
        self.transient(master)
        self.grab_set()

        ttk.Label(self, text="Ações cadastradas").pack(anchor="w", padx=12, pady=(12, 4))

        frame_lista = ttk.Frame(self)
        frame_lista.pack(fill="both", expand=True, padx=12, pady=(0, 8))

        scroll = ttk.Scrollbar(frame_lista)
        scroll.pack(side="right", fill="y")

        self.lista_acoes = tk.Listbox(frame_lista, yscrollcommand=scroll.set, height=10)
        self.lista_acoes.pack(side="left", fill="both", expand=True)
        scroll.config(command=self.lista_acoes.yview)

        form = ttk.LabelFrame(self, text="Nova ação")
        form.pack(fill="x", padx=12, pady=8)

        ttk.Label(form, text="Descrição:").grid(row=0, column=0, padx=8, pady=6, sticky="w")
        self.campo_descricao = ttk.Entry(form, width=40)
        self.campo_descricao.grid(row=0, column=1, padx=8, pady=6, sticky="ew")

        ttk.Label(form, text="Valor:").grid(row=1, column=0, padx=8, pady=6, sticky="w")
        self.campo_valor = ttk.Entry(form, width=16)
        self.campo_valor.grid(row=1, column=1, padx=8, pady=6, sticky="w")
        ttk.Label(form, text="(positivo = crédito, negativo = débito)").grid(
            row=2, column=1, padx=8, pady=(0, 6), sticky="w"
        )
        form.columnconfigure(1, weight=1)

        botoes = ttk.Frame(self)
        botoes.pack(fill="x", padx=12, pady=(0, 12))
        ttk.Button(botoes, text="Cadastrar", command=self._cadastrar).pack(side="left", padx=4)
        ttk.Button(botoes, text="Remover selecionada", command=self._remover).pack(side="left", padx=4)
        ttk.Button(botoes, text="Fechar", command=self.destroy).pack(side="right", padx=4)

        self._atualizar_lista()

    def _atualizar_lista(self) -> None:
        """Recarrega a listbox com todas as ações."""
        self.lista_acoes.delete(0, tk.END)
        for acao in self.gerenciador.acoes:
            linha = f"{acao['descricao']} — {formatar_valor_transacao(acao['valor'])}"
            self.lista_acoes.insert(tk.END, linha)

    def _cadastrar(self) -> None:
        """Valida e adiciona nova ação."""
        ok_valor, msg_valor, valor = GerenciadorDados.validar_valor_acao(self.campo_valor.get())
        if not ok_valor:
            messagebox.showwarning("Ação", msg_valor, parent=self)
            return
        ok, mensagem = self.gerenciador.adicionar_acao(self.campo_descricao.get(), valor)
        if not ok:
            messagebox.showwarning("Ação", mensagem, parent=self)
            return
        self.campo_descricao.delete(0, tk.END)
        self.campo_valor.delete(0, tk.END)
        self._atualizar_lista()
        self.ao_alterar()

    def _remover(self) -> None:
        """Remove ação selecionada após confirmação."""
        selecao = self.lista_acoes.curselection()
        if not selecao:
            messagebox.showinfo("Ação", "Selecione uma ação para remover.", parent=self)
            return
        indice = selecao[0]
        acao = self.gerenciador.acoes[indice]
        if not messagebox.askyesno(
            "Confirmar",
            f"Remover a ação \"{acao['descricao']}\"?",
            parent=self,
        ):
            return
        self.gerenciador.remover_acao(indice)
        self._atualizar_lista()
        self.ao_alterar()


class AppFinanceiro(tk.Tk):
    """Janela principal com layout em três colunas."""

    COR_CREDITO = "#1a7f37"
    COR_DEBITO = "#c41e3a"
    COR_SALDO_POS = "#1a7f37"
    COR_SALDO_NEG = "#c41e3a"
    COR_FEEDBACK = "#2563eb"

    def __init__(self) -> None:
        super().__init__()
        self.gerenciador = GerenciadorDados()
        self.aluno_selecionado: Optional[str] = None
        self._feedback_job: Optional[str] = None
        self._feedback_contador = 0
        self._texto_feedback = ""

        self.title("Programa Ringo — Finanças")
        self.minsize(900, 600)
        self.geometry("1000x650")

        self._configurar_estilos()
        self._montar_layout()
        self._atualizar_lista_alunos()

    def _configurar_estilos(self) -> None:
        """Define estilos visuais dos botões de crédito e débito."""
        estilo = ttk.Style(self)
        estilo.configure("Credito.TButton", foreground="white")
        estilo.map(
            "Credito.TButton",
            background=[("!disabled", self.COR_CREDITO), ("active", "#14632c")],
        )
        estilo.configure("Debito.TButton", foreground="white")
        estilo.map(
            "Debito.TButton",
            background=[("!disabled", self.COR_DEBITO), ("active", "#9e1830")],
        )

    def _montar_layout(self) -> None:
        """Monta barra superior e as três colunas da interface."""
        topo = ttk.Frame(self, padding=8)
        topo.pack(fill="x")
        ttk.Label(topo, text="Programa Ringo", font=("Segoe UI", 14, "bold")).pack(side="left")

        frame_topo_dir = ttk.Frame(topo)
        frame_topo_dir.pack(side="right")
        ttk.Button(
            frame_topo_dir,
            text="Gerenciar Ações",
            command=self._abrir_modal_acoes,
        ).pack(side="left", padx=(0, 8))
        ttk.Button(
            frame_topo_dir,
            text="Limpar histórico",
            command=self._limpar_historico_todos,
        ).pack(side="left")

        container = ttk.Panedwindow(self, orient="horizontal")
        container.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        # Coluna esquerda — alunos
        col_esq = ttk.LabelFrame(container, text="Alunos", padding=8)
        container.add(col_esq, weight=1)

        frame_lista_alunos = ttk.Frame(col_esq)
        frame_lista_alunos.pack(fill="both", expand=True)

        scroll_alunos = ttk.Scrollbar(frame_lista_alunos)
        scroll_alunos.pack(side="right", fill="y")

        self.lista_alunos = tk.Listbox(
            frame_lista_alunos,
            yscrollcommand=scroll_alunos.set,
            activestyle="dotbox",
            exportselection=False,
        )
        self.lista_alunos.pack(side="left", fill="both", expand=True)
        scroll_alunos.config(command=self.lista_alunos.yview)
        self.lista_alunos.bind("<<ListboxSelect>>", self._ao_selecionar_aluno)

        ttk.Button(col_esq, text="+ Novo Aluno", command=self._abrir_modal_aluno).pack(
            fill="x", pady=(8, 0)
        )

        # Coluna central — painel do aluno
        col_centro = ttk.LabelFrame(container, text="Painel do aluno", padding=12)
        container.add(col_centro, weight=2)

        frame_cabecalho = ttk.Frame(col_centro)
        frame_cabecalho.pack(anchor="w", fill="x", pady=(0, 4))

        self.label_nome = ttk.Label(
            frame_cabecalho, text="Selecione um aluno", font=("Segoe UI", 20, "bold")
        )
        self.label_nome.pack(side="left")

        self.btn_zerar_saldo = ttk.Button(
            frame_cabecalho,
            text="Zerar saldo",
            command=self._zerar_saldo,
            state="disabled",
        )
        self.btn_zerar_saldo.pack(side="left", padx=(12, 0))

        self.label_saldo = tk.Label(col_centro, text="R$ 0,00", font=("Segoe UI", 18, "bold"))
        self.label_saldo.pack(anchor="w", pady=(0, 4))

        self.label_feedback = tk.Label(
            col_centro,
            text="",
            font=("Segoe UI", 12, "bold"),
            fg=self.COR_FEEDBACK,
        )
        self.label_feedback.pack(anchor="w", pady=(0, 12))

        self.frame_acoes = ttk.Frame(col_centro)
        self.frame_acoes.pack(fill="both", expand=True)

        # Coluna direita — histórico
        col_dir = ttk.LabelFrame(container, text="Histórico", padding=8)
        container.add(col_dir, weight=2)

        frame_hist = ttk.Frame(col_dir)
        frame_hist.pack(fill="both", expand=True)

        scroll_hist = ttk.Scrollbar(frame_hist)
        scroll_hist.pack(side="right", fill="y")

        self.texto_historico = tk.Text(
            frame_hist,
            wrap="none",
            yscrollcommand=scroll_hist.set,
            state="disabled",
            font=("Consolas", 10),
        )
        self.texto_historico.pack(side="left", fill="both", expand=True)
        scroll_hist.config(command=self.texto_historico.yview)

    def _atualizar_lista_alunos(self, manter_selecao: bool = True) -> None:
        """Recarrega listbox de alunos em ordem alfabética."""
        nome_atual = self.aluno_selecionado
        self.lista_alunos.delete(0, tk.END)
        nomes = [a["nome"] for a in self.gerenciador.listar_alunos_ordenados()]
        for nome in nomes:
            self.lista_alunos.insert(tk.END, nome)

        if manter_selecao and nome_atual and nome_atual in nomes:
            idx = nomes.index(nome_atual)
            self.lista_alunos.selection_set(idx)
            self.lista_alunos.see(idx)
        elif not manter_selecao:
            self.aluno_selecionado = None
            self._limpar_painel()

    def _limpar_painel(self) -> None:
        """Reseta painel central e histórico quando nenhum aluno está selecionado."""
        self.label_nome.config(text="Selecione um aluno")
        self.btn_zerar_saldo.config(state="disabled")
        self.label_saldo.config(text="—", fg="#666666")
        self.label_feedback.config(text="")
        for widget in self.frame_acoes.winfo_children():
            widget.destroy()
        self._definir_historico([])

    def _ao_selecionar_aluno(self, _event: Optional[tk.Event] = None) -> None:
        """Atualiza painel ao escolher aluno na listbox."""
        selecao = self.lista_alunos.curselection()
        if not selecao:
            return
        self.aluno_selecionado = self.lista_alunos.get(selecao[0])
        self._atualizar_painel_aluno()

    def _obter_aluno_atual(self) -> Optional[Dict[str, Any]]:
        """Retorna dict do aluno selecionado ou None."""
        if not self.aluno_selecionado:
            return None
        indice = self.gerenciador.indice_aluno(self.aluno_selecionado)
        if indice is None:
            return None
        return self.gerenciador.alunos[indice]

    def _atualizar_painel_aluno(self) -> None:
        """Atualiza nome, saldo, botões de ação e histórico do aluno."""
        aluno = self._obter_aluno_atual()
        if not aluno:
            self._limpar_painel()
            return

        self.label_nome.config(text=aluno["nome"])
        saldo = aluno["saldo"]
        self.btn_zerar_saldo.config(state="normal" if saldo > 0 else "disabled")
        cor_saldo = self.COR_SALDO_POS if saldo > 0 else self.COR_SALDO_NEG
        self.label_saldo.config(text=formatar_moeda(saldo), fg=cor_saldo)
        self.label_feedback.config(text="")

        self._montar_botoes_acoes()
        historico = list(reversed(aluno["historico"]))
        self._definir_historico(historico)

    def _montar_botoes_acoes(self) -> None:
        """Cria grade de botões separando créditos e débitos."""
        for widget in self.frame_acoes.winfo_children():
            widget.destroy()

        creditos = [a for a in self.gerenciador.acoes if a["valor"] > 0]
        debitos = [a for a in self.gerenciador.acoes if a["valor"] < 0]

        if creditos:
            ttk.Label(self.frame_acoes, text="Créditos", foreground=self.COR_CREDITO).pack(
                anchor="w", pady=(0, 4)
            )
            grade_cred = ttk.Frame(self.frame_acoes)
            grade_cred.pack(fill="x", pady=(0, 12))
            for i, acao in enumerate(creditos):
                btn = tk.Button(
                    grade_cred,
                    text=f"{acao['descricao']}\n{formatar_valor_transacao(acao['valor'])}",
                    bg=self.COR_CREDITO,
                    fg="white",
                    activebackground="#14632c",
                    activeforeground="white",
                    relief="raised",
                    padx=8,
                    pady=6,
                    wraplength=180,
                    command=lambda a=acao: self._aplicar_acao(a),
                )
                btn.grid(row=i // 2, column=i % 2, padx=4, pady=4, sticky="ew")
            for col in range(2):
                grade_cred.columnconfigure(col, weight=1)

        if debitos:
            ttk.Label(self.frame_acoes, text="Débitos", foreground=self.COR_DEBITO).pack(
                anchor="w", pady=(0, 4)
            )
            grade_deb = ttk.Frame(self.frame_acoes)
            grade_deb.pack(fill="x")
            for i, acao in enumerate(debitos):
                btn = tk.Button(
                    grade_deb,
                    text=f"{acao['descricao']}\n{formatar_valor_transacao(acao['valor'])}",
                    bg=self.COR_DEBITO,
                    fg="white",
                    activebackground="#9e1830",
                    activeforeground="white",
                    relief="raised",
                    padx=8,
                    pady=6,
                    wraplength=180,
                    command=lambda a=acao: self._aplicar_acao(a),
                )
                btn.grid(row=i // 2, column=i % 2, padx=4, pady=4, sticky="ew")
            for col in range(2):
                grade_deb.columnconfigure(col, weight=1)

        if not creditos and not debitos:
            ttk.Label(
                self.frame_acoes,
                text="Nenhuma ação cadastrada.\nUse \"Gerenciar Ações\" no topo.",
            ).pack(anchor="w")

    def _aplicar_acao(self, acao: Dict[str, Any]) -> None:
        """Aplica ação ao aluno selecionado."""
        if not self.aluno_selecionado:
            return
        ok, mensagem, valor = self.gerenciador.aplicar_acao(self.aluno_selecionado, acao)
        if not ok:
            messagebox.showwarning("Erro", mensagem, parent=self)
            return
        self._atualizar_painel_aluno()
        if valor != 0:
            self._mostrar_feedback(valor)

    def _zerar_saldo(self) -> None:
        """Zera o saldo do aluno selecionado."""
        if not self.aluno_selecionado:
            return
        aluno = self._obter_aluno_atual()
        if not aluno or aluno["saldo"] == 0:
            return
        ok, mensagem, valor = self.gerenciador.zerar_saldo(self.aluno_selecionado)
        if not ok:
            messagebox.showwarning("Erro", mensagem, parent=self)
            return
        self._atualizar_painel_aluno()
        if valor != 0:
            self._mostrar_feedback(valor)

    def _mostrar_feedback(self, valor: float) -> None:
        """Exibe label piscando com o valor aplicado."""
        if self._feedback_job:
            self.after_cancel(self._feedback_job)
        self._texto_feedback = formatar_valor_transacao(valor)
        cor = self.COR_CREDITO if valor > 0 else self.COR_DEBITO
        self.label_feedback.config(fg=cor)
        self._feedback_contador = 0
        self._piscar_feedback()

    def _piscar_feedback(self) -> None:
        """Alterna visibilidade do feedback por alguns ciclos."""
        if self._feedback_contador >= 10:
            self.label_feedback.config(text="")
            self._feedback_job = None
            return
        if self._feedback_contador % 2 == 0:
            self.label_feedback.config(text=self._texto_feedback)
        else:
            self.label_feedback.config(text="")
        self._feedback_contador += 1
        self._feedback_job = self.after(180, self._piscar_feedback)

    def _definir_historico(self, transacoes: List[Dict[str, Any]]) -> None:
        """Preenche área de histórico com transações formatadas."""
        self.texto_historico.config(state="normal")
        self.texto_historico.delete("1.0", tk.END)
        if not transacoes:
            self.texto_historico.insert(tk.END, "Nenhuma transação registrada.")
        else:
            linhas = [formatar_linha_historico(t) for t in transacoes]
            self.texto_historico.insert(tk.END, "\n".join(linhas))
        self.texto_historico.config(state="disabled")

    def _selecionar_aluno_por_nome(self, nome: str) -> None:
        """Marca o aluno na listbox e atualiza o painel."""
        nomes = [self.lista_alunos.get(i) for i in range(self.lista_alunos.size())]
        if nome in nomes:
            idx = nomes.index(nome)
            self.lista_alunos.selection_clear(0, tk.END)
            self.lista_alunos.selection_set(idx)
            self.lista_alunos.see(idx)
            self.aluno_selecionado = nome
            self._atualizar_painel_aluno()

    def _abrir_modal_aluno(self) -> None:
        """Abre cadastro de novo aluno."""
        def apos_cadastro(nome: str) -> None:
            self._atualizar_lista_alunos()
            self._selecionar_aluno_por_nome(nome)

        ModalNovoAluno(self, self.gerenciador, apos_cadastro)

    def _limpar_historico_todos(self) -> None:
        """Limpa o histórico de todos os alunos após confirmação."""
        modal = ModalLimparHistorico(self)
        self.wait_window(modal)
        if not modal.confirmado:
            return
        self.gerenciador.limpar_historico_todos(zerar_saldos=modal.zerar_saldos)
        if self.aluno_selecionado:
            self._atualizar_painel_aluno()

    def _abrir_modal_acoes(self) -> None:
        """Abre gestão de ações e atualiza botões ao fechar alterações."""
        def ao_alterar() -> None:
            if self.aluno_selecionado:
                self._atualizar_painel_aluno()

        ModalGerenciarAcoes(self, self.gerenciador, ao_alterar)


def main() -> None:
    """Ponto de entrada da aplicação."""
    app = AppFinanceiro()
    app.mainloop()


if __name__ == "__main__":
    main()
