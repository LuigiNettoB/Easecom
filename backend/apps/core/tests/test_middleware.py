import pytest
from django.http import HttpResponse
from django.test import RequestFactory
from rest_framework_simplejwt.tokens import AccessToken

from apps.core import tenant_context
from apps.core.middleware import TenantMiddleware


def _token_com(vendedor_id=None):
    token = AccessToken()
    if vendedor_id is not None:
        token["vendedor_id"] = vendedor_id
    return str(token)


def _executar(autorizacao=None):
    """Roda uma requisição fake pelo middleware e devolve o tenant visto na view."""
    vistos = {}

    def view(request):
        vistos["vendedor_id"] = tenant_context.obter_vendedor_id()
        return HttpResponse()

    extra = {"HTTP_AUTHORIZATION": autorizacao} if autorizacao is not None else {}
    request = RequestFactory().get("/", **extra)

    TenantMiddleware(view)(request)
    return vistos


def test_sem_cabecalho_nao_define_tenant():
    assert _executar()["vendedor_id"] is None


def test_esquema_diferente_de_bearer_e_ignorado():
    assert _executar("Token abc123")["vendedor_id"] is None


def test_token_invalido_e_ignorado():
    assert _executar("Bearer nao-e-um-token")["vendedor_id"] is None


def test_token_valido_define_o_vendedor_durante_a_requisicao():
    assert _executar(f"Bearer {_token_com('vendedor-123')}")["vendedor_id"] == "vendedor-123"


def test_token_sem_claim_de_vendedor_nao_define_tenant():
    assert _executar(f"Bearer {_token_com()}")["vendedor_id"] is None


def test_contexto_e_limpo_apos_a_requisicao():
    _executar(f"Bearer {_token_com('vendedor-123')}")

    assert tenant_context.obter_vendedor_id() is None


def test_contexto_e_limpo_mesmo_quando_a_view_falha():
    def view(request):
        raise RuntimeError("boom")

    request = RequestFactory().get("/", HTTP_AUTHORIZATION=f"Bearer {_token_com('v1')}")

    with pytest.raises(RuntimeError):
        TenantMiddleware(view)(request)

    assert tenant_context.obter_vendedor_id() is None
