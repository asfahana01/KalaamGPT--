from unittest.mock import patch


def test_health_endpoint_is_public(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json == {"status": "ok"}


def test_chat_page_requires_login(client):
    response = client.get("/chat")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")


def test_chat_composer_is_served_with_existing_voice_control(authenticated_client):
    response = authenticated_client.get("/chat")
    assert response.status_code == 200
    assert b'id="micBtn"' in response.data
    assert b'id="userInput"' in response.data
    assert b'id="sendBtn"' in response.data
    assert b'id="imageBtn"' not in response.data


@patch("app.ask_kalam", return_value="Grounded answer")
def test_chat_auto_title_persistence_rename_and_delete(mock_answer, authenticated_client):
    response = authenticated_client.post(
        "/chat",
        json={"message": "What was Kalam's vision for India?"},
    )
    assert response.status_code == 200
    conversation_id = response.json["conversation_id"]
    assert response.json["conversation"]["title"] == "Kalam's Vision for India"
    assert response.json["conversation"]["message_count"] == 2

    conversation = authenticated_client.get(f"/api/conversations/{conversation_id}")
    assert conversation.status_code == 200
    assert [message["content"] for message in conversation.json["messages"]] == [
        "What was Kalam's vision for India?",
        "Grounded answer",
    ]

    renamed = authenticated_client.put(
        f"/api/conversations/{conversation_id}",
        json={"title": "Vision discussion"},
    )
    assert renamed.status_code == 200
    assert renamed.json["conversation"]["title"] == "Vision discussion"
    assert any(item["id"] == conversation_id for item in authenticated_client.get(
        "/api/conversations"
    ).json["conversations"])

    deleted = authenticated_client.delete(f"/api/conversations/{conversation_id}")
    assert deleted.status_code == 200
    assert authenticated_client.get(f"/api/conversations/{conversation_id}").status_code == 404


def test_foreign_conversation_cannot_be_renamed_or_deleted(authenticated_client):
    client = authenticated_client
    conversation_id = client.post(
        "/api/conversations", json={"title": "Owner only"}
    ).json["conversation"]["id"]
    client.post("/api/auth/logout")
    client.post("/api/auth/signup", json={
        "full_name": "Other User",
        "email": "other@example.com",
        "password": "Password123",
        "confirm_password": "Password123",
    })
    client.post("/api/auth/login", json={
        "email": "other@example.com",
        "password": "Password123",
    })

    assert client.put(
        f"/api/conversations/{conversation_id}", json={"title": "Hijacked"}
    ).status_code == 404
    assert client.delete(f"/api/conversations/{conversation_id}").status_code == 404


@patch("app.ask_kalam_avatar", side_effect=["first answer", "second answer"])
def test_avatar_chat_passes_previous_turns_as_history(mock_avatar, authenticated_client):
    client = authenticated_client
    first = client.post("/api/avatar/chat", json={"message": "First question"})
    assert first.status_code == 200
    conversation_id = first.json["conversation_id"]
    second = client.post(
        "/api/avatar/chat",
        json={"message": "Follow-up", "conversation_id": conversation_id},
    )
    assert second.status_code == 200

    history = mock_avatar.call_args_list[1].args[1]
    assert history == [
        {"role": "user", "content": "First question"},
        {"role": "assistant", "content": "first answer"},
    ]
