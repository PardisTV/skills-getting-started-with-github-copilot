from starlette import status


def test_get_activities_returns_all_activities(client):
    # Arrange: client fixture

    # Act
    resp = client.get("/activities")

    # Assert
    assert resp.status_code == status.HTTP_200_OK
    data = resp.json()
    assert isinstance(data, dict)
    assert "Chess Club" in data
    assert "participants" in data["Chess Club"]


def test_signup_success_and_updates_participants(client):
    # Arrange
    email = "newstudent@mergington.edu"
    activity = "Programming Class"

    # Act
    resp = client.post(f"/activities/{activity}/signup", params={"email": email})

    # Assert
    assert resp.status_code == status.HTTP_200_OK
    body = resp.json()
    assert "Signed up" in body.get("message", "")

    # verify participant added
    activities = client.get("/activities").json()
    assert email in activities[activity]["participants"]


def test_signup_duplicate_returns_400(client):
    # Arrange
    email = "michael@mergington.edu"  # existing participant in Chess Club
    activity = "Chess Club"

    # Act
    resp = client.post(f"/activities/{activity}/signup", params={"email": email})

    # Assert
    assert resp.status_code == status.HTTP_400_BAD_REQUEST
    body = resp.json()
    assert "already" in body.get("detail", "").lower()


def test_signup_missing_activity_returns_404(client):
    # Arrange
    email = "someone@mergington.edu"
    activity = "Nonexistent Activity"

    # Act
    resp = client.post(f"/activities/{activity}/signup", params={"email": email})

    # Assert
    assert resp.status_code == status.HTTP_404_NOT_FOUND


def test_remove_participant_success_and_updates_list(client):
    # Arrange
    activity = "Chess Club"
    email = "daniel@mergington.edu"

    # Precondition check
    assert email in client.get("/activities").json()[activity]["participants"]

    # Act
    resp = client.delete(f"/activities/{activity}/participants", params={"email": email})

    # Assert
    assert resp.status_code == status.HTTP_200_OK
    body = resp.json()
    assert "Removed" in body.get("message", "")

    # verify participant removed
    activities = client.get("/activities").json()
    assert email not in activities[activity]["participants"]


def test_remove_participant_not_found_returns_404(client):
    # Arrange
    activity = "Gym Class"
    email = "notfound@mergington.edu"

    # Act
    resp = client.delete(f"/activities/{activity}/participants", params={"email": email})

    # Assert
    assert resp.status_code == status.HTTP_404_NOT_FOUND
