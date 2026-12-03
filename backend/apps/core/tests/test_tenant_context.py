import contextvars

from apps.core import tenant_context


def test_valor_padrao_e_none():
    tenant_context.limpar_vendedor_id()

    assert tenant_context.obter_vendedor_id() is None


def test_definir_e_obter_round_trip():
    tenant_context.definir_vendedor_id("vendedor-1")
    try:
        assert tenant_context.obter_vendedor_id() == "vendedor-1"
    finally:
        tenant_context.limpar_vendedor_id()


def test_limpar_volta_para_none():
    tenant_context.definir_vendedor_id("vendedor-1")

    tenant_context.limpar_vendedor_id()

    assert tenant_context.obter_vendedor_id() is None


def test_definir_none_equivale_a_limpar():
    tenant_context.definir_vendedor_id("vendedor-1")

    tenant_context.definir_vendedor_id(None)

    assert tenant_context.obter_vendedor_id() is None


def test_alteracao_em_contexto_copiado_nao_vaza():
    tenant_context.definir_vendedor_id("externo")
    try:
        contexto = contextvars.copy_context()
        contexto.run(tenant_context.definir_vendedor_id, "interno")

        assert tenant_context.obter_vendedor_id() == "externo"
    finally:
        tenant_context.limpar_vendedor_id()
