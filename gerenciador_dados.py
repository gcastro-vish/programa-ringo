"""Camada de persistência e regras de negócio do Programa Ringo."""

import json
import os
import sys
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple


def caminho_arquivo_dados() -> str:
    """
    Retorna o caminho de dados.json.
    No executável PyInstaller, o arquivo fica na pasta do .exe (não dentro dele).
    """
    if getattr(sys, "frozen", False):
        base = os.path.dirname(sys.executable)
    else:
        base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, "dados.json")


ARQUIVO_DADOS = caminho_arquivo_dados()


def seed_alunos(gerenciador: "GerenciadorDados") -> None:
    """Popula a lista inicial de alunos apenas se dados.json ainda não existir."""
    nomes = [
        "Adam", "Bruna", "Cloe", "David", "Dhemian", "Eleazar", "Filipe",
        "Josué", "Joyce", "Ketlen", "Laura", "Luan", "Miguel", "Miquéias",
        "Milena", "Paula", "Pedro", "Radamés", "Rihanna", "Vitor", "Yasmin",
        "Yunnismar", "Ângelo", "Bernardo",
    ]
    for nome in nomes:
        gerenciador.alunos.append({
            "nome": nome,
            "saldo": 0.0,
            "historico": [],
        })


def seed_acoes(gerenciador: "GerenciadorDados") -> None:
    """Popula a lista inicial de ações apenas se dados.json ainda não existir."""
    acoes_iniciais = [
        ("Ajudou colega", 0.50),
        ("Participou da aula", 0.10),
        ("Fez tarefa", 0.25),
        ("Tirou 10 na prova", 10.00),
        ("Fez trabalho", 0.75),
        ("Participou do simulado", 2.00),
        ("Interpretação de texto", 1.50),
        ("Não fez tarefa", -1.00),
        ("Interrompeu a aula", -2.00),
        ("Bateu/ofendeu colega", -2.00),
    ]
    for descricao, valor in acoes_iniciais:
        gerenciador.acoes.append({"descricao": descricao, "valor": valor})


class GerenciadorDados:
    """Carrega, salva e manipula alunos, ações e transações em JSON."""

    def __init__(self, caminho: str = ARQUIVO_DADOS) -> None:
        self.caminho = caminho
        self.alunos: List[Dict[str, Any]] = []
        self.acoes: List[Dict[str, Any]] = []
        self._inicializar()

    def _inicializar(self) -> None:
        """Carrega dados existentes ou cria arquivo com seeds."""
        if os.path.exists(self.caminho):
            self._carregar()
        else:
            seed_alunos(self)
            seed_acoes(self)
            self.salvar()

    def _carregar(self) -> None:
        """Lê alunos e ações do arquivo JSON."""
        with open(self.caminho, "r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)
        self.alunos = dados.get("alunos", [])
        self.acoes = dados.get("acoes", [])

    def salvar(self) -> None:
        """Persiste o estado atual em dados.json."""
        with open(self.caminho, "w", encoding="utf-8") as arquivo:
            json.dump(
                {"alunos": self.alunos, "acoes": self.acoes},
                arquivo,
                ensure_ascii=False,
                indent=2,
            )

    def listar_alunos_ordenados(self) -> List[Dict[str, Any]]:
        """Retorna alunos em ordem alfabética pelo nome."""
        return sorted(self.alunos, key=lambda a: a["nome"].casefold())

    def indice_aluno(self, nome: str) -> Optional[int]:
        """Localiza o índice do aluno pelo nome (case-insensitive)."""
        nome_busca = nome.strip().casefold()
        for i, aluno in enumerate(self.alunos):
            if aluno["nome"].casefold() == nome_busca:
                return i
        return None

    def nome_duplicado(self, nome: str, ignorar_indice: Optional[int] = None) -> bool:
        """Verifica se já existe aluno com o mesmo nome."""
        nome_busca = nome.strip().casefold()
        for i, aluno in enumerate(self.alunos):
            if ignorar_indice is not None and i == ignorar_indice:
                continue
            if aluno["nome"].casefold() == nome_busca:
                return True
        return False

    def adicionar_aluno(self, nome: str) -> Tuple[bool, str]:
        """Cadastra um novo aluno com saldo zerado."""
        nome = nome.strip()
        if not nome:
            return False, "Informe o nome do aluno."
        if self.nome_duplicado(nome):
            return False, "Já existe um aluno com este nome."
        self.alunos.append({"nome": nome, "saldo": 0.0, "historico": []})
        self.salvar()
        return True, ""

    def _registrar_transacao(
        self,
        aluno: Dict[str, Any],
        descricao: str,
        valor: float,
        saldo_resultante: float,
    ) -> None:
        """Adiciona transação ao histórico do aluno."""
        aluno["historico"].append({
            "data_hora": datetime.now().isoformat(timespec="minutes"),
            "descricao": descricao,
            "valor": valor,
            "saldo_resultante": saldo_resultante,
        })

    def aplicar_acao(self, nome_aluno: str, acao: Dict[str, Any]) -> Tuple[bool, str, float]:
        """
        Aplica crédito ou débito ao aluno.
        Se o débito exceder o saldo, zera o saldo aplicando apenas o valor disponível.
        Retorna (sucesso, mensagem_erro, valor_aplicado).
        """
        indice = self.indice_aluno(nome_aluno)
        if indice is None:
            return False, "Aluno não encontrado.", 0.0

        valor = float(acao["valor"])
        aluno = self.alunos[indice]
        saldo_atual = aluno["saldo"]
        novo_saldo = saldo_atual + valor

        if valor < 0 and novo_saldo < 0:
            if saldo_atual == 0:
                return True, "", 0.0
            valor_aplicado = -saldo_atual
            novo_saldo = 0.0
        else:
            valor_aplicado = valor

        aluno["saldo"] = novo_saldo
        self._registrar_transacao(aluno, acao["descricao"], valor_aplicado, novo_saldo)
        self.salvar()
        return True, "", valor_aplicado

    def limpar_historico_todos(self, zerar_saldos: bool = False) -> None:
        """Remove o histórico de transações de todos os alunos."""
        for aluno in self.alunos:
            aluno["historico"] = []
            if zerar_saldos:
                aluno["saldo"] = 0.0
        self.salvar()

    def zerar_saldo(self, nome_aluno: str) -> Tuple[bool, str, float]:
        """Zera o saldo do aluno e registra transação no histórico."""
        indice = self.indice_aluno(nome_aluno)
        if indice is None:
            return False, "Aluno não encontrado.", 0.0

        aluno = self.alunos[indice]
        saldo_atual = aluno["saldo"]
        if saldo_atual == 0:
            return True, "", 0.0

        valor_aplicado = -saldo_atual
        aluno["saldo"] = 0.0
        self._registrar_transacao(aluno, "Saldo zerado", valor_aplicado, 0.0)
        self.salvar()
        return True, "", valor_aplicado

    def adicionar_acao(self, descricao: str, valor: float) -> Tuple[bool, str]:
        """Cadastra nova ação de saldo."""
        descricao = descricao.strip()
        if not descricao:
            return False, "Informe a descrição da ação."
        if valor == 0:
            return False, "O valor deve ser diferente de zero."
        self.acoes.append({"descricao": descricao, "valor": float(valor)})
        self.salvar()
        return True, ""

    def remover_acao(self, indice: int) -> None:
        """Remove ação pelo índice na lista interna."""
        del self.acoes[indice]
        self.salvar()

    @staticmethod
    def validar_valor_acao(texto: str) -> Tuple[bool, str, float]:
        """Valida texto digitado como valor numérico da ação."""
        texto = texto.strip().replace(",", ".")
        try:
            valor = float(texto)
        except ValueError:
            return False, "Informe um valor numérico válido.", 0.0
        if valor == 0:
            return False, "O valor deve ser diferente de zero.", 0.0
        return True, "", valor
