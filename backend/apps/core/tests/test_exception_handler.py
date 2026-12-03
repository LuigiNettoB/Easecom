import logging
from datetime import datetime

from rest_framework.exceptions import NotFound, PermissionDenied, ValidationError

from apps.core.exception_handler import tratador_de_excecao
from apps.core.exceptions import ErroDeNegocio, RecursoNaoEncontrado


def tratar(excecao):
    return tratador_de_excecao(excecao, {})


class TestErrosDeNegocio:
    def test_usa_o_status_e_o_codigo_do_erro(self):
        resposta = tratar(ErroDeNegocio("Regra violada.", codigo="regra_violada", status_code=409))

        assert resposta.status_code == 409
        assert resposta.data["codigo"] == "regra_violada"
        assert resposta.data["mensagem"] == "Regra violada."
        assert resposta.data["status"] == 409
        assert "erros_de_campo" not in resposta.data

    def test_inclui_erros_de_campo_quando_existem(self):
        erros = [{"campo": "nome", "mensagens": ["obrigatório"]}]

        resposta = tratar(ErroDeNegocio("Inválido.", erros_de_campo=erros))

        assert resposta.data["erros_de_campo"] == erros

    def test_omite_erros_de_campo_quando_vazio(self):
        resposta = tratar(ErroDeNegocio("Inválido.", erros_de_campo=[]))

        assert "erros_de_campo" not in resposta.data

    def test_recurso_nao_encontrado_vira_404(self):
        resposta = tratar(RecursoNaoEncontrado("Sem produto."))

        assert resposta.status_code == 404
        assert resposta.data["codigo"] == "recurso_nao_encontrado"
        assert resposta.data["mensagem"] == "Sem produto."


class TestErrosDoDRF:
    def test_validation_error_com_dicionario_gera_erros_de_campo(self):
        resposta = tratar(ValidationError({"email": ["E-mail inválido."], "senha": ["Curta."]}))

        assert resposta.status_code == 400
        assert resposta.data["codigo"] == "invalid"
        assert resposta.data["mensagem"] == "Erro de validação."
        campos = {erro["campo"]: erro["mensagens"] for erro in resposta.data["erros_de_campo"]}
        assert campos == {"email": ["E-mail inválido."], "senha": ["Curta."]}

    def test_validation_error_com_lista_junta_as_mensagens(self):
        resposta = tratar(ValidationError(["Campo A inválido.", "Campo B inválido."]))

        assert resposta.status_code == 400
        assert resposta.data["mensagem"] == "Campo A inválido.; Campo B inválido."
        assert "erros_de_campo" not in resposta.data

    def test_validation_error_com_detail_nao_vira_campo(self):
        resposta = tratar(ValidationError({"detail": "Operação inválida."}))

        assert resposta.data["mensagem"] == "Operação inválida."
        assert "erros_de_campo" not in resposta.data

    def test_api_exception_com_detalhe_string(self):
        resposta = tratar(NotFound("Pedido não encontrado."))

        assert resposta.status_code == 404
        assert resposta.data["codigo"] == "not_found"
        assert resposta.data["mensagem"] == "Pedido não encontrado."
        assert "erros_de_campo" not in resposta.data

    def test_api_exception_sem_detalhe_usa_a_mensagem_padrao(self):
        resposta = tratar(PermissionDenied())

        assert resposta.status_code == 403
        assert resposta.data["codigo"] == "permission_denied"
        assert resposta.data["mensagem"]


class TestErrosInesperados:
    def test_erro_inesperado_retorna_500_generico_e_nao_vaza_detalhe(self, caplog):
        with caplog.at_level(logging.ERROR, logger="apps.core.exception_handler"):
            resposta = tratar(ValueError("detalhe interno secreto"))

        assert resposta.status_code == 500
        assert resposta.data["codigo"] == "erro_interno"
        assert resposta.data["mensagem"] == (
            "Ocorreu um erro inesperado. Tente novamente mais tarde."
        )
        assert "detalhe interno secreto" not in resposta.data["mensagem"]
        assert "Erro interno não tratado" in caplog.text


class TestFormatoDaResposta:
    def test_resposta_sempre_tem_timestamp_iso_com_fuso(self):
        resposta = tratar(ErroDeNegocio("x"))

        instante = datetime.fromisoformat(resposta.data["timestamp"])

        assert instante.tzinfo is not None
