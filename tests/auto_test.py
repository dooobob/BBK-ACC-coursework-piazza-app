from datetime import timedelta

import pytest

ACCESS_TOKEN_EXPIRE_MINUTES = 30
POST_EXPIRE_MINUTES = 30
Olga_userdata = {"username": "Olga", "email": "Olga@bbk.ac.uk", "password": "Olga1234"}
Nick_userdata = {"username": "Nick", "email": "Nick@bbk.ac.uk", "password": "Nick1234"}
Mary_userdata = {"username": "Mary", "email": "Mary@bbk.ac.uk", "password": "Mary1234"}
Nestor_userdata = {
    "username": "Nestor",
    "email": "Nestor@bbk.ac.uk",
    "password": "Nestor1234",
}


@pytest.fixture
def registered_users(client):
    Olga_registered = client.post(
        "/auth/register",
        json=Olga_userdata,
    )
    Nick_registered = client.post(
        "/auth/register",
        json=Nick_userdata,
    )
    Mary_registered = client.post(
        "/auth/register",
        json=Mary_userdata,
    )
    Nestor_registered = client.post(
        "/auth/register",
        json=Nestor_userdata,
    )

    return {
        "Olga": Olga_registered,
        "Nick": Nick_registered,
        "Mary": Mary_registered,
        "Nestor": Nestor_registered,
    }


@pytest.fixture
def tokens(client, registered_users):
    Olga_login = client.post("/auth/login", json=Olga_userdata)
    Olga_token = Olga_login.json()["access_token"]

    Nick_login = client.post("/auth/login", json=Nick_userdata)
    Nick_token = Nick_login.json()["access_token"]

    Mary_login = client.post("/auth/login", json=Mary_userdata)
    Mary_token = Mary_login.json()["access_token"]

    Nestor_login = client.post("/auth/login", json=Nestor_userdata)
    Nestor_token = Nestor_login.json()["access_token"]

    return {
        "Olga": Olga_token,
        "Nick": Nick_token,
        "Mary": Mary_token,
        "Nestor": Nestor_token,
    }


@pytest.fixture
def create_post(client):
    def _create_post(post_data, token):
        created_post = client.post(
            "/posts",
            json=post_data,
            headers={"Authorization": f"Bearer {token}"},
        )

        return created_post

    return _create_post


@pytest.fixture
def react_post(client):
    def _react_post(post_id, value, token):
        reacted_post = client.put(
            "/posts/" + str(post_id) + "/reaction",
            json={"value": value},
            headers={"Authorization": f"Bearer {token}"},
        )

        return reacted_post

    return _react_post


@pytest.fixture
def get_post(client):
    def _get_post(post_id, token):
        post_data = client.get(
            "/posts/" + str(post_id),
            headers={"Authorization": f"Bearer {token}"},
        )

        return post_data

    return _get_post


@pytest.fixture
def add_comment(client):
    def _add_comment(post_id, body, token):
        comment_post = client.post(
            "/posts/" + str(post_id) + "/comments",
            json={"body": body},
            headers={"Authorization": f"Bearer {token}"},
        )

        return comment_post

    return _add_comment


# Olga, Nick, Mary and Nestor register successfully
def test_TC01(client, registered_users):
    assert registered_users["Olga"].status_code == 201
    assert registered_users["Nick"].status_code == 201
    assert registered_users["Mary"].status_code == 201
    assert registered_users["Nestor"].status_code == 201

    assert set(registered_users["Olga"].json()) == {"id", "username", "email"}
    assert set(registered_users["Nick"].json()) == {"id", "username", "email"}
    assert set(registered_users["Mary"].json()) == {"id", "username", "email"}
    assert set(registered_users["Nestor"].json()) == {"id", "username", "email"}


# All four users log in and receive tokens
def test_TC02(client, registered_users):
    Olga_login = client.post("/auth/login", json=Olga_userdata)
    Olga_token = Olga_login.json()["access_token"]

    Nick_login = client.post("/auth/login", json=Nick_userdata)
    Nick_token = Nick_login.json()["access_token"]

    Mary_login = client.post("/auth/login", json=Mary_userdata)
    Mary_token = Mary_login.json()["access_token"]

    Nestor_login = client.post("/auth/login", json=Nestor_userdata)
    Nestor_token = Nestor_login.json()["access_token"]

    assert Olga_login.status_code == 200
    assert Olga_token is not None
    assert Nick_login.status_code == 200
    assert Nick_token is not None
    assert Mary_login.status_code == 200
    assert Mary_token is not None
    assert Nestor_login.status_code == 200
    assert Nestor_token is not None


# Olga’s request without a token is rejected
def test_TC03(client, tokens, create_post):
    assert tokens["Olga"] is not None

    Olga_create_post = client.post(
        "/posts",
        json={
            "title": "Olga's 1st post",
            "body": "Olga's 1st post content",
            "topics": ["Tech"],
        },
    )
    assert Olga_create_post.status_code == 401
    assert Olga_create_post.json() == {"detail": "Not authenticated"}


# Olga creates a Tech post with an expiry timestamp
def test_TC04(tokens, create_post):
    assert tokens["Olga"] is not None

    created_post = create_post(
        {
            "title": "Olga's 1st post",
            "body": "Olga's 1st post content",
            "topics": ["Tech"],
        },
        tokens["Olga"],
    )
    assert created_post.status_code == 201
    assert created_post.json()["expires_at"] is not None


# Nick creates another Tech post
def test_TC05(tokens, create_post):
    assert tokens["Nick"] is not None

    created_post = create_post(
        {
            "title": "Nick's 1st post",
            "body": "Nick's 1st post content",
            "topics": ["Tech"],
        },
        tokens["Nick"],
    )
    assert created_post.status_code == 201
    assert created_post.json()["expires_at"] is not None


# Mary creates another Tech post
def test_TC06(tokens, create_post):
    assert tokens["Mary"] is not None

    created_post = create_post(
        {
            "title": "Mary's 1st post",
            "body": "Mary's 1st post content",
            "topics": ["Tech"],
        },
        tokens["Mary"],
    )
    assert created_post.status_code == 201
    assert created_post.json()["expires_at"] is not None


def test_TC07_TO_TC13(client, tokens, create_post, react_post, get_post, add_comment):
    # TC07: Tech browsing returns three posts with no initial reactions or comments
    creators = ["Olga", "Nick", "Mary"]
    for creator in creators:
        created_post = create_post(
            {
                "title": creator + "'s 1st post",
                "body": creator + "'s 1st post content",
                "topics": ["Tech"],
            },
            tokens[creator],
        )

    posts_response = client.get(
        "/posts?topic=Tech", headers={"Authorization": f"Bearer {tokens['Olga']}"}
    )
    posts = posts_response.json()
    assert len(posts) == 3
    for i in range(len(posts)):
        assert posts[i]["like"] == 0
        assert posts[i]["dislike"] == 0
        assert posts[i]["comments"] == []

    # TC08:  Nick and Olga like Mary’s post
    Mary_post = {}
    Nick_post = {}
    for i in range(len(posts)):
        if posts[i]["create_username"] == "Mary":
            Mary_post = posts[i]
        elif posts[i]["create_username"] == "Nick":
            Nick_post = posts[i]

    Nick_react = react_post(Mary_post["id"], "like", tokens["Nick"])
    assert Nick_react.status_code == 200
    assert Nick_react.json()["post_id"] == Mary_post["id"]
    assert Nick_react.json()["like"] == 1
    assert Nick_react.json()["dislike"] == 0

    Olga_react = react_post(Mary_post["id"], "like", tokens["Olga"])
    assert Olga_react.status_code == 200
    assert Olga_react.json()["post_id"] == Mary_post["id"]
    assert Olga_react.json()["like"] == 2
    assert Olga_react.json()["dislike"] == 0

    # TC09: Nestor likes Nick’s post and dislikes Mary’s post
    Nestor_like_Nick = react_post(Nick_post["id"], "like", tokens["Nestor"])
    assert Nestor_like_Nick.status_code == 200
    assert Nestor_like_Nick.json()["post_id"] == Nick_post["id"]
    assert Nestor_like_Nick.json()["like"] == 1
    assert Nestor_like_Nick.json()["dislike"] == 0

    Nestor_dislike_Mary = react_post(Mary_post["id"], "dislike", tokens["Nestor"])
    assert Nestor_dislike_Mary.status_code == 200
    assert Nestor_dislike_Mary.json()["post_id"] == Mary_post["id"]
    assert Nestor_dislike_Mary.json()["like"] == 2
    assert Nestor_dislike_Mary.json()["dislike"] == 1

    # TC10: Counts show Mary with two likes and one dislike, and Nick with one like
    Mary_post_response = get_post(Mary_post["id"], tokens["Mary"])
    assert Mary_post_response.status_code == 200
    assert Mary_post_response.json()["id"] == Mary_post["id"]
    assert Mary_post_response.json()["like"] == 2
    assert Mary_post_response.json()["dislike"] == 1

    Nick_post_response = get_post(Nick_post["id"], tokens["Nick"])
    assert Nick_post_response.status_code == 200
    assert Nick_post_response.json()["id"] == Nick_post["id"]
    assert Nick_post_response.json()["like"] == 1
    assert Nick_post_response.json()["dislike"] == 0

    # TC11: Mary’s attempt to like her own post is rejected
    Mary_react_on_her_post = react_post(Mary_post["id"], "like", tokens["Mary"])
    assert Mary_react_on_her_post.status_code == 403
    assert Mary_react_on_her_post.json()["detail"] == "Not authorized"

    # TC12: Nick and Olga each add at least two comments to Mary’s post
    for i in range(3):
        Nick_comment_to_Mary_post = add_comment(
            Mary_post["id"], "Nick's new comment " + str(i + 1), tokens["Nick"]
        )
        assert Nick_comment_to_Mary_post.status_code == 201
        assert Nick_comment_to_Mary_post.json()["post_id"] == Mary_post["id"]
        assert Nick_comment_to_Mary_post.json()["create_username"] == "Nick"

    for i in range(2):
        Olga_comment_to_Mary_post = add_comment(
            Mary_post["id"], "Olga's new comment " + str(i + 1), tokens["Olga"]
        )
        assert Olga_comment_to_Mary_post.status_code == 201
        assert Olga_comment_to_Mary_post.json()["post_id"] == Mary_post["id"]
        assert Olga_comment_to_Mary_post.json()["create_username"] == "Olga"

    # TC13: Browsing returns the correct reaction counts and comments
    Mary_post_final = get_post(Mary_post["id"], tokens["Mary"])
    assert Mary_post_final.status_code == 200
    assert Mary_post_final.json()["id"] == Mary_post["id"]
    assert Mary_post_final.json()["like"] == 2
    assert Mary_post_final.json()["dislike"] == 1
    assert len(Mary_post_final.json()["comments"]) == 5


def test_TC14_TO_TC18(
    client, tokens, create_post, add_comment, react_post, get_post, freezer
):
    # TC14: Nestor creates a Health post
    Nestor_created_post = create_post(
        {
            "title": "Nestor's 1st post",
            "body": "Nestor's 1st post content",
            "topics": ["Health"],
        },
        tokens["Nestor"],
    )
    assert Nestor_created_post.status_code == 201
    assert Nestor_created_post.json()["expires_at"] is not None

    # TC15: Health browsing returns the appropriate Health post
    health_posts = client.get(
        "/posts?topic=Health", headers={"Authorization": f"Bearer {tokens['Nestor']}"}
    )
    assert health_posts.status_code == 200
    assert health_posts.json()[0]["topics"][0] == "Health"
    assert health_posts.json()[0]["status"] == "Live"
    assert health_posts.json()[0]["create_username"] == "Nestor"

    # TC16: Mary comments on Nestor’s live Health post
    Mary_comment_to_Nestor_post = add_comment(
        health_posts.json()[0]["id"], "Mary's new comment", tokens["Mary"]
    )
    assert Mary_comment_to_Nestor_post.status_code == 201
    assert Mary_comment_to_Nestor_post.json()["post_id"] == health_posts.json()[0]["id"]
    assert Mary_comment_to_Nestor_post.json()["create_username"] == "Mary"

    # TC17:	Mary’s attempted reaction after its expiry is rejected
    freezer.move_to(timedelta(minutes=POST_EXPIRE_MINUTES + 1))
    Mary_login = client.post("/auth/login", json=Mary_userdata)
    Mary_token = Mary_login.json()["access_token"]
    Mary_react = react_post(health_posts.json()[0]["id"], "like", Mary_token)
    assert Mary_react.status_code == 409
    assert Mary_react.json()["detail"] == "Post is expired"

    # TC18:	The expired Health post remains readable with its existing comment
    expired_health_post = get_post(health_posts.json()[0]["id"], Mary_token)
    assert expired_health_post.status_code == 200
    assert expired_health_post.json()["id"] == health_posts.json()[0]["id"]
    assert expired_health_post.json()["status"] == "Expired"
    assert len(expired_health_post.json()["comments"]) == 1


# TC19	Expired-post browsing for Sport returns an empty list when none exist
def test_TC19(client, tokens):
    expired_sport_posts = client.get(
        "/posts?topic=Sport&status=Expired",
        headers={"Authorization": f"Bearer {tokens['Nestor']}"},
    )
    assert expired_sport_posts.status_code == 200
    assert expired_sport_posts.json() == []


# TC20	Mary’s post is the most-active Tech post while the relevant Tech posts remain live
def test_TC20(client, tokens, create_post, react_post, freezer):
    Mary_create_post = create_post(
        {
            "title": "Mary's best post",
            "body": "Mary's best post content",
            "topics": ["Tech"],
        },
        tokens["Mary"],
    )
    assert Mary_create_post.status_code == 201
    assert Mary_create_post.json()["expires_at"] is not None

    Nick_react_to_Mary = react_post(
        Mary_create_post.json()["id"], "like", tokens["Nick"]
    )
    assert Nick_react_to_Mary.status_code == 200
    assert Nick_react_to_Mary.json()["post_id"] == Mary_create_post.json()["id"]
    assert Nick_react_to_Mary.json()["like"] == 1
    assert Nick_react_to_Mary.json()["dislike"] == 0

    Olga_react_to_Mary = react_post(
        Mary_create_post.json()["id"], "like", tokens["Olga"]
    )
    assert Olga_react_to_Mary.status_code == 200
    assert Olga_react_to_Mary.json()["post_id"] == Mary_create_post.json()["id"]
    assert Olga_react_to_Mary.json()["like"] == 2
    assert Olga_react_to_Mary.json()["dislike"] == 0

    Nestor_react_to_Mary = react_post(
        Mary_create_post.json()["id"], "like", tokens["Nestor"]
    )
    assert Nestor_react_to_Mary.status_code == 200
    assert Nestor_react_to_Mary.json()["post_id"] == Mary_create_post.json()["id"]
    assert Nestor_react_to_Mary.json()["like"] == 3
    assert Nestor_react_to_Mary.json()["dislike"] == 0

    freezer.move_to(timedelta(minutes=20))

    Nick_create_post = create_post(
        {
            "title": "Nick's best post",
            "body": "Nick's best post content",
            "topics": ["Tech"],
        },
        tokens["Nick"],
    )

    Nestor_react_to_Nick = react_post(
        Nick_create_post.json()["id"], "like", tokens["Nestor"]
    )
    assert Nestor_react_to_Nick.status_code == 200
    assert Nestor_react_to_Nick.json()["post_id"] == Nick_create_post.json()["id"]
    assert Nestor_react_to_Nick.json()["like"] == 1
    assert Nestor_react_to_Nick.json()["dislike"] == 0

    Nestor_create_post = create_post(
        {
            "title": "Nestor's best post",
            "body": "Nestor's best post content",
            "topics": ["Tech"],
        },
        tokens["Nestor"],
    )

    Nick_react_to_Nestor = react_post(
        Nestor_create_post.json()["id"], "like", tokens["Nick"]
    )
    assert Nick_react_to_Nestor.status_code == 200
    assert Nick_react_to_Nestor.json()["post_id"] == Nestor_create_post.json()["id"]
    assert Nick_react_to_Nestor.json()["like"] == 1
    assert Nick_react_to_Nestor.json()["dislike"] == 0

    most_active_is_Mary = client.get(
        "/topics/Tech/most-active",
        headers={"Authorization": f"Bearer {tokens['Mary']}"},
    )
    assert most_active_is_Mary.status_code == 200
    print(most_active_is_Mary.json())
    assert most_active_is_Mary.json()["id"] == Mary_create_post.json()["id"]
    assert most_active_is_Mary.json()["like"] == 3
    assert most_active_is_Mary.json()["status"] == "Live"


def test_duplicate_registration(client):
    registered = client.post("/auth/register", json=Olga_userdata)
    assert registered.status_code == 201
    assert set(registered.json()) == {"id", "username", "email"}
    new_user = {
        "username": "new student",
        "email": Olga_userdata["email"],
        "password": "secret456",
    }
    new_registered = client.post("/auth/register", json=new_user)
    assert new_registered.status_code == 409
    assert new_registered.json() == {"detail": "Email already registered"}


def test_wrong_password(client):
    registered = client.post("/auth/register", json=Olga_userdata)
    assert registered.status_code == 201
    assert set(registered.json()) == {"id", "username", "email"}
    wrong_password_user = {"email": Olga_userdata["email"], "password": "secret456"}
    login = client.post("/auth/login", json=wrong_password_user)
    assert login.status_code == 401
    assert login.json() == {"detail": "Invalid email or password"}


def test_token_expiry(client, freezer):
    registered = client.post("/auth/register", json=Olga_userdata)
    assert registered.status_code == 201
    assert set(registered.json()) == {"id", "username", "email"}
    Olga_login = client.post("/auth/login", json=Olga_userdata)
    Olga_token = Olga_login.json()["access_token"]
    posts_before_expire = client.get(
        "/posts", headers={"Authorization": f"Bearer {Olga_token}"}
    )
    assert posts_before_expire.status_code == 200
    freezer.move_to(timedelta(minutes=POST_EXPIRE_MINUTES + 1))
    posts_after_expire = client.get(
        "/posts", headers={"Authorization": f"Bearer {Olga_token}"}
    )
    assert posts_after_expire.status_code == 401


def test_invalid_input(create_post, tokens):
    created_post = create_post(
        {
            "title": "Olga's 1st post",
            "body": "Olga's 1st post content",
            "topics": ["Teach"],
        },
        tokens["Olga"],
    )
    assert created_post.status_code == 422
    created_post = create_post(
        {
            "title": "",
            "body": "Olga's 1st post content",
            "topics": ["Tech"],
        },
        tokens["Olga"],
    )
    assert created_post.status_code == 422


def test_retrieve_non_exist_post(client, tokens):
    post = client.get("/posts/1", headers={"Authorization": f"Bearer {tokens['Olga']}"})
    assert post.status_code == 404


def test_repeated_and_switched_reaction(tokens, create_post, react_post):
    created_post = create_post(
        {
            "title": "Olga's 1st post",
            "body": "Olga's 1st post content",
            "topics": ["Tech"],
        },
        tokens["Olga"],
    )

    Nick_react = react_post(created_post.json()["id"], "like", tokens["Nick"])
    assert Nick_react.status_code == 200
    assert Nick_react.json()["like"] == 1
    Nick_react = react_post(created_post.json()["id"], "like", tokens["Nick"])
    assert Nick_react.status_code == 200
    assert Nick_react.json()["like"] == 1
    Nick_react = react_post(created_post.json()["id"], "like", tokens["Nick"])
    assert Nick_react.status_code == 200
    assert Nick_react.json()["like"] == 1
    Nick_react = react_post(created_post.json()["id"], "dislike", tokens["Nick"])
    assert Nick_react.status_code == 200
    assert Nick_react.json()["like"] == 0
    assert Nick_react.json()["dislike"] == 1


def test_empty_comment(tokens, create_post, add_comment):
    created_post = create_post(
        {
            "title": "Olga's 1st post",
            "body": "Olga's 1st post content",
            "topics": ["Tech"],
        },
        tokens["Olga"],
    )

    Nick_comment = add_comment(created_post.json()["id"], "", tokens["Nick"])
    assert Nick_comment.status_code == 422


def test_multiple_topic_post(client, tokens, create_post):
    created_post = create_post(
        {
            "title": "Olga's 1st post",
            "body": "Olga's 1st post content",
            "topics": ["Tech", "Politics"],
        },
        tokens["Olga"],
    )
    assert created_post.status_code == 201
    assert len(created_post.json()["topics"]) == 2
    for topic in created_post.json()["topics"]:
        assert topic == "Tech" or topic == "Politics"

    tech_post = client.get(
        "/posts?topic=Tech", headers={"Authorization": f"Bearer {tokens['Olga']}"}
    )
    assert tech_post.status_code == 200
    assert tech_post.json()[0]["id"] == created_post.json()["id"]
    politics_post = client.get(
        "/posts?topic=Politics", headers={"Authorization": f"Bearer {tokens['Olga']}"}
    )
    assert politics_post.status_code == 200
    assert politics_post.json()[0]["id"] == created_post.json()["id"]
