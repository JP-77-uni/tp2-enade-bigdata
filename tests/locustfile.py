from locust import HttpUser, task, between


class UsuarioENADE(HttpUser):
    wait_time = between(1, 3)

    token = None

    def on_start(self):
        resposta = self.client.post(
            "/auth/login",
            json={
                "usuario": "estudante",
                "senha": "estudante123"
            }
        )

        if resposta.status_code == 200:
            self.token = resposta.json()["access_token"]

    @task(3)
    def pesquisar_etica(self):
        if not self.token:
            return

        self.client.get(
            "/questoes",
            params={
                "termo": "ética",
                "pagina": 1,
                "tamanho": 10
            },
            headers={
                "Authorization": f"Bearer {self.token}"
            },
            name="/questoes?termo=etica"
        )

    @task(1)
    def pesquisar_sustentabilidade(self):
        if not self.token:
            return

        self.client.get(
            "/questoes",
            params={
                "termo": "sustentabilidade",
                "pagina": 1,
                "tamanho": 10
            },
            headers={
                "Authorization": f"Bearer {self.token}"
            },
            name="/questoes?termo=sustentabilidade"
        )