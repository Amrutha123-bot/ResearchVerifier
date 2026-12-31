from locust import HttpUser, between, task


class ResearchVerifierUser(HttpUser):
    wait_time = between(0.5, 1.5)

    def on_start(self):
        payload = {
            "input_type": "text",
            "input_text": (
                "Load test submission: renewable energy adoption "
                "and its measurable impact on electricity generation."
            ),
            "selected_sources": ["web"],
        }

        response = self.client.post(
            "/submissions",
            json=payload,
            name="POST /submissions (setup)",
        )
        if response.status_code != 201:
            raise RuntimeError(
                f"Could not create test submission: HTTP {response.status_code}"
            )

        self.submission_id = response.json()["id"]

    @task
    def retrieve_submission(self):
        with self.client.get(
            f"/submissions/{self.submission_id}",
            name="GET /submissions/{id}",
            catch_response=True,
        ) as response:
            if response.status_code != 200:
                response.failure(
                    f"Retrieval failed: HTTP {response.status_code}"
                )
            else:
                try:
                    if str(response.json()["id"]) != str(self.submission_id):
                        response.failure("Submission ID mismatch")
                except (ValueError, KeyError):
                    response.failure("Response missing submission ID")
