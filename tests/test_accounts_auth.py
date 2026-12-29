import json

import pytest
from django.contrib.auth import get_user_model

pytestmark = pytest.mark.django_db


def test_api_key_issue_bearer_auth_ownership_and_revocation(client):
    user_model = get_user_model()
    owner = user_model.objects.create_user(username="alice", password="strong-password-123")
    stranger = user_model.objects.create_user(username="bob", password="strong-password-456")

    client.force_login(owner)
    issued = client.post(
        "/api/v1/api-keys",
        data=json.dumps({"name": "cli-token", "scopes": ["read", "write"]}),
        content_type="application/json",
    )
    assert issued.status_code == 201
    key_data = issued.json()
    token = key_data["secret"]
    assert token.startswith("mhys_")

    client.logout()
    created = client.post(
        "/api/v1/divinations/time",
        data=json.dumps(
            {
                "question": "私有卦案",
                "normalized": {
                    "lunar_year_branch": "辰",
                    "lunar_year_num": 5,
                    "lunar_month_num": 12,
                    "lunar_day_num": 17,
                    "hour_branch": "申",
                    "hour_num": 9,
                },
            }
        ),
        content_type="application/json",
        HTTP_AUTHORIZATION=f"Bearer {token}",
    )
    assert created.status_code == 201
    session_id = created.json()["id"]

    # Anonymous and stranger requests must receive 403
    assert client.get(f"/api/v1/divinations/{session_id}").status_code == 403
    client.force_login(stranger)
    assert client.get(f"/api/v1/divinations/{session_id}").status_code == 403
    client.logout()

    # Owner Bearer access succeeds
    ok_resp = client.get(
        f"/api/v1/divinations/{session_id}",
        HTTP_AUTHORIZATION=f"Bearer {token}",
    )
    assert ok_resp.status_code == 200

    # Revoke key and confirm access is denied
    client.force_login(owner)
    revoked = client.delete(f"/api/v1/api-keys/{key_data['id']}")
    assert revoked.status_code == 200
    client.logout()
    assert (
        client.get(
            f"/api/v1/divinations/{session_id}",
            HTTP_AUTHORIZATION=f"Bearer {token}",
        ).status_code
        == 403
    )
