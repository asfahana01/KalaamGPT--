import pytest
from groq import APIConnectionError
from httpx import Request
from unittest.mock import patch


def test_empty_text_query_is_rejected(authenticated_client):
    response = authenticated_client.post("/chat", json={"message": "", "conversation_id": None})
    assert response.status_code == 400
    assert authenticated_client.post("/chat", json={"message": "   "}).status_code == 400
    assert authenticated_client.post("/chat", json={"message": None}).status_code == 400
    assert authenticated_client.post("/chat", json={"message": ["not", "text"]}).status_code == 400
    assert authenticated_client.post("/chat", json=["not", "an object"]).status_code == 400


@patch("app.ask_kalam", return_value="Mocked grounded answer")
def test_text_chat_generation_and_history(mock_answer, authenticated_client):
    response = authenticated_client.post("/chat", json={"message": "What is Kalam's vision?"})
    assert response.status_code == 200
    assert response.json["response"] == "Mocked grounded answer"
    conversation_id = response.json["conversation_id"]

    history = authenticated_client.get(f"/api/conversations/{conversation_id}/messages")
    assert history.status_code == 200
    assert [item["role"] for item in history.json["messages"]] == ["user", "assistant"]


@patch(
    "app.ask_kalam",
    side_effect=APIConnectionError(
        request=Request("POST", "https://api.groq.com/openai/v1/chat/completions")
    ),
)
def test_groq_api_failure_is_reported_without_fabricated_answer(mock_answer, authenticated_client):
    response = authenticated_client.post("/chat", json={"message": "A test question"})
    assert response.status_code == 502
    assert response.json == {"error": "The response provider is temporarily unavailable."}
