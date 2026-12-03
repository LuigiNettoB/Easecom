from apps.core.exceptions import ErroDeNegocio, RecursoNaoEncontrado


def test_erro_de_negocio_padrao():
    erro = ErroDeNegocio("Algo deu errado.")

    assert str(erro) == "Algo deu errado."
    assert erro.mensagem == "Algo deu errado."
    assert erro.codigo == "erro_de_negocio"
    assert erro.status_code == 400
    assert erro.erros_de_campo is None


def test_erro_de_negocio_permite_sobrescrever_atributos():
    erros = [{"campo": "email", "mensagens": ["inválido"]}]

    erro = ErroDeNegocio("Conflito.", codigo="conflito", status_code=409, erros_de_campo=erros)

    assert erro.codigo == "conflito"
    assert erro.status_code == 409
    assert erro.erros_de_campo == erros


def test_recurso_nao_encontrado_tem_padroes_proprios():
    erro = RecursoNaoEncontrado("Não achei.")

    assert isinstance(erro, ErroDeNegocio)
    assert str(erro) == "Não achei."
    assert erro.codigo == "recurso_nao_encontrado"
    assert erro.status_code == 404


def test_recurso_nao_encontrado_permite_sobrescrever_status():
    erro = RecursoNaoEncontrado("Sumiu.", status_code=410)

    assert erro.status_code == 410
    assert erro.codigo == "recurso_nao_encontrado"
