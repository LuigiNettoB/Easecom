import pytest
from rest_framework.request import Request
from rest_framework.test import APIClient, APIRequestFactory

from apps.contas.tests.factories import SENHA_PADRAO, UsuarioFactory
from apps.core.pagination import PaginacaoPadrao
from apps.produtos.models import Produto


def _pedido(query=None):
    django_request = APIRequestFactory().get("/api/v1/produtos", query or {})
    return Request(django_request)


class TestConfiguracaoDaPaginacao:
    def test_padroes_do_projeto(self):
        paginacao = PaginacaoPadrao()

        assert paginacao.page_size == 20
        assert paginacao.page_size_query_param == "tamanho_pagina"
        assert paginacao.max_page_size == 100

    def test_tamanho_padrao_quando_nao_informado(self):
        assert PaginacaoPadrao().get_page_size(_pedido()) == 20

    def test_tamanho_informado_e_respeitado(self):
        assert PaginacaoPadrao().get_page_size(_pedido({"tamanho_pagina": 5})) == 5

    def test_tamanho_acima_do_maximo_e_limitado(self):
        assert PaginacaoPadrao().get_page_size(_pedido({"tamanho_pagina": 500})) == 100


@pytest.fixture
def client():
    return APIClient()


def _autenticar(client, usuario):
    login = client.post(
        "/api/v1/auth/login",
        {"email": usuario.email, "password": SENHA_PADRAO},
        format="json",
    )
    return {"HTTP_AUTHORIZATION": f"Bearer {login.data['access']}"}


@pytest.mark.django_db
class TestPaginacaoNasRotas:
    def _criar_produtos(self, vendedor, quantidade):
        for i in range(quantidade):
            Produto.objects_todos.create(vendedor=vendedor, nome=f"Produto {i:03d}")

    def test_usa_o_page_size_padrao(self, client):
        usuario = UsuarioFactory()
        self._criar_produtos(usuario.vendedor, 25)

        resposta = client.get("/api/v1/produtos", **_autenticar(client, usuario))

        assert resposta.data["count"] == 25
        assert len(resposta.data["results"]) == 20

    def test_respeita_o_tamanho_de_pagina_da_querystring(self, client):
        usuario = UsuarioFactory()
        self._criar_produtos(usuario.vendedor, 25)

        resposta = client.get(
            "/api/v1/produtos",
            {"tamanho_pagina": 5},
            **_autenticar(client, usuario),
        )

        assert resposta.data["count"] == 25
        assert len(resposta.data["results"]) == 5
