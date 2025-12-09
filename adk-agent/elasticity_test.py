from locust import HttpUser, task, between

class AgriUser(HttpUser):
    wait_time = between(1, 3)

    @task
    def chat_query(self):
        payload = {"query": "What is the best fertilizer for corn?"}
        self.client.post("/chat", json=payload)

    # @task
    # def voice_query(self):
    #     # Placeholder for voice testing if needed
    #     # with open("test_audio.wav", "rb") as f:
    #     #     self.client.post("/voice", files={"file": f})
    #     pass