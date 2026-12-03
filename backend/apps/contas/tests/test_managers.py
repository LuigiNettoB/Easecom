import pytest

from apps.contas.managers import UsuarioManager
from apps.contas.models import Perfil, Usuario
from apps.contas.tests.factories import VendedorFactory

SENHA = "SenhaForte123!"


@pytest.mark.django_db
class TestCriacaoDeUsuario:
    def test_create_user_hasheia_senha_e_define_flags(self):
        usuario = Usuario.objects.create_user("ana@teste.com", SENHA, nome="Ana")

        assert usuario.email == "ana@teste.com"
        assert usuario.check_password(SENHA)
        assert usuario.password != SENHA
        assert usuario.is_staff is False
        assert usuario.is_superuser is False
        assert usuario.is_active is True
        assert usuario.perfil == Perfil.OPERADOR
        assert usuario.pk is not None

    def test_create_user_sem_email_levanta_erro(self):
        with pytest.raises(ValueError, match="e-mail"):
            Usuario.objects.create_user("", SENHA, nome="Ana")

    def test_create_user_normaliza_dominio_do_email(self):
        usuario = Usuario.objects.create_user("Usuario@TESTE.COM", SENHA, nome="Ana")

        assert usuario.email == "Usuario@teste.com"

    def test_create_user_associa_vendedor(self):
        vendedor = VendedorFactory()

        usuario = Usuario.objects.create_user("v@teste.com", SENHA, nome="Vera", vendedor=vendedor)

        assert usuario.vendedor_id == vendedor.id

    def test_manager_do_modelo_e_o_usuario_manager(self):
        assert isinstance(Usuario.objects, UsuarioManager)


@pytest.mark.django_db
class TestCriacaoDeSuperusuario:
    def test_create_superuser_define_flags(self):
        admin = Usuario.objects.create_superuser("admin@teste.com", SENHA, nome="Admin")

        assert admin.is_staff is True
        assert admin.is_superuser is True
        assert admin.check_password(SENHA)

    def test_create_superuser_sem_email_levanta_erro(self):
        with pytest.raises(ValueError, match="e-mail"):
            Usuario.objects.create_superuser("", SENHA, nome="Admin")

    def test_create_superuser_rejeita_is_staff_falso(self):
        with pytest.raises(ValueError, match="is_staff"):
            Usuario.objects.create_superuser("a@teste.com", SENHA, nome="A", is_staff=False)

    def test_create_superuser_rejeita_is_superuser_falso(self):
        with pytest.raises(ValueError, match="is_superuser"):
            Usuario.objects.create_superuser("a@teste.com", SENHA, nome="A", is_superuser=False)
