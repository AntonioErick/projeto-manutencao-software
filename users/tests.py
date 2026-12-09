
from django.contrib.auth.models import User
from rest_framework.test import APITestCase
from rest_framework import status
from django.urls import reverse

from users.models import UserProfileExample


class UserProfileAPITestCase(APITestCase):

    def setUp(self):
        # Cria um usuário para associar ao perfil
        self.user = User.objects.create_user(
            username="usuario_teste",
            password="senha123"
        )

        # Cria um perfil de teste
        self.profile = UserProfileExample.objects.create(
            phone_number="84999999999",
            address="Rua de Teste",
            birth_date="2000-01-15",
            user=self.user
        )

    def test_list_users(self):
        """Verifica se a API lista os perfis cadastrados."""

        url = reverse("users-list")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(len(response.data), 1)
        self.assertEqual(
            response.data[0]["address"],
            "Rua de Teste"
        )

    def test_retrieve_user(self):
        """Verifica se a API retorna um perfil específico."""

        url = reverse("users-detail", args=[self.profile.id])
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            response.data["phone_number"],
            "84999999999"
        )
        self.assertEqual(
            response.data["address"],
            "Rua de Teste"
        )

    def test_user_not_found(self):
        """Verifica se a API retorna 404 para um perfil inexistente."""

        url = reverse("users-detail", args=[9999])
        response = self.client.get(url)

        self.assertEqual(
            response.status_code,
            status.HTTP_404_NOT_FOUND
        )

    def test_health_check(self):
        """Verifica se o endpoint de status (/health/) responde com versão atualizada."""

        url = reverse("health")
        response = self.client.get(url)

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["status"], "ok")
        self.assertEqual(response.data["version"], "1.1.0")
