from datetime import timedelta

import pytest

ACCESS_TOKEN_EXPIRE_MINUTES = 30
POST_EXPIRE_MINUTES = 30
olga_userdata = {"username": "olga", "email": "olga@bbk.ac.uk", "password": "olga1234"}
nick_userdata = {"username": "nick", "email": "nick@bbk.ac.uk", "password": "nick1234"}
mary_userdata = {"username": "mary", "email": "mary@bbk.ac.uk", "password": "mary1234"}
nestor_userdata = {
    "username": "nestor",
    "email": "nestor@bbk.ac.uk",
    "password": "nestor1234",
}


@pytest.fixture
def registered_users(client):
    olga_registered = client.post(
        "/auth/register",
        json=olga_userdata,
    )
    nick_registered = client.post(
        "/auth/register",
        json=nick_userdata,
    )
    mary_registered = client.post(
        "/auth/register",
        json=mary_userdata,
    )
    nestor_registered = client.post(
        "/auth/register",
        json=nestor_userdata,
    )

    return {
        "olga": olga_registered,
        "nick": nick_registered,
        "mary": mary_registered,
        "nestor": nestor_registered,
    }


@pytest.fixture
def tokens(client, registered_users):
    olga_login = client.post("/auth/login", json=olga_userdata)
    olga_token = olga_login.json()["access_token"]

    nick_login = client.post("/auth/login", json=nick_userdata)
    nick_token = nick_login.json()["access_token"]

    mary_login = client.post("/auth/login", json=mary_userdata)
    mary_token = mary_login.json()["access_token"]

    nestor_login = client.post("/auth/login", json=nestor_userdata)
    nestor_token = nestor_login.json()["access_token"]

    return {
        "olga": olga_token,
        "nick": nick_token,
        "mary": mary_token,
        "nestor": nestor_token,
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


# olga, nick, mary and nestor register successfully
def test_TC01(registered_users):
    assert registered_users["olga"].status_code == 201
    assert registered_users["nick"].status_code == 201
    assert registered_users["mary"].status_code == 201
    assert registered_users["nestor"].status_code == 201

    assert set(registered_users["olga"].json()) == {"id", "username", "email"}
    assert set(registered_users["nick"].json()) == {"id", "username", "email"}
    assert set(registered_users["mary"].json()) == {"id", "username", "email"}
    assert set(registered_users["nestor"].json()) == {"id", "username", "email"}


# All four users log in and receive tokens
def test_TC02(client, registered_users):
    olga_login = client.post("/auth/login", json=olga_userdata)
    olga_token = olga_login.json()["access_token"]

    nick_login = client.post("/auth/login", json=nick_userdata)
    nick_token = nick_login.json()["access_token"]

    mary_login = client.post("/auth/login", json=mary_userdata)
    mary_token = mary_login.json()["access_token"]

    nestor_login = client.post("/auth/login", json=nestor_userdata)
    nestor_token = nestor_login.json()["access_token"]

    assert olga_login.status_code == 200
    assert olga_token is not None
    assert nick_login.status_code == 200
    assert nick_token is not None
    assert mary_login.status_code == 200
    assert mary_token is not None
    assert nestor_login.status_code == 200
    assert nestor_token is not None


# olga’s request without a token is rejected
def test_TC03(client, tokens):
    assert tokens["olga"] is not None

    olga_create_post = client.post(
        "/posts",
        json={
            "title": "olga's 1st post",
            "body": "olga's 1st post content",
            "topics": ["Tech"],
        },
    )
    assert olga_create_post.status_code == 401
    assert olga_create_post.json() == {"detail": "Not authenticated"}


# olga creates a Tech post with an expiry timestamp
def test_TC04(tokens, create_post):
    assert tokens["olga"] is not None

    created_post = create_post(
        {
            "title": "olga's 1st post",
            "body": "olga's 1st post content",
            "topics": ["Tech"],
        },
        tokens["olga"],
    )
    assert created_post.status_code == 201
    assert created_post.json()["expires_at"] is not None


# nick creates another Tech post
def test_TC05(tokens, create_post):
    assert tokens["nick"] is not None

    created_post = create_post(
        {
            "title": "nick's 1st post",
            "body": "nick's 1st post content",
            "topics": ["Tech"],
        },
        tokens["nick"],
    )
    assert created_post.status_code == 201
    assert created_post.json()["expires_at"] is not None


# mary creates another Tech post
def test_TC06(tokens, create_post):
    assert tokens["mary"] is not None

    created_post = create_post(
        {
            "title": "mary's 1st post",
            "body": "mary's 1st post content",
            "topics": ["Tech"],
        },
        tokens["mary"],
    )
    assert created_post.status_code == 201
    assert created_post.json()["expires_at"] is not None


def test_TC07_TO_TC13(client, tokens, create_post, react_post, get_post, add_comment):
    # TC07: Tech browsing returns three posts with no initial reactions or comments
    creators = ["olga", "nick", "mary"]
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
        "/posts?topic=Tech", headers={"Authorization": f"Bearer {tokens['olga']}"}
    )
    posts = posts_response.json()
    assert len(posts) == 3
    for i in range(len(posts)):
        assert posts[i]["like"] == 0
        assert posts[i]["dislike"] == 0
        assert posts[i]["comments"] == []

    # TC08:  nick and olga like mary’s post
    mary_post = {}
    nick_post = {}
    for i in range(len(posts)):
        if posts[i]["create_username"] == "mary":
            mary_post = posts[i]
        elif posts[i]["create_username"] == "nick":
            nick_post = posts[i]

    nick_react = react_post(mary_post["id"], "like", tokens["nick"])
    assert nick_react.status_code == 200
    assert nick_react.json()["post_id"] == mary_post["id"]
    assert nick_react.json()["like"] == 1
    assert nick_react.json()["dislike"] == 0

    olga_react = react_post(mary_post["id"], "like", tokens["olga"])
    assert olga_react.status_code == 200
    assert olga_react.json()["post_id"] == mary_post["id"]
    assert olga_react.json()["like"] == 2
    assert olga_react.json()["dislike"] == 0

    # TC09: nestor likes nick’s post and dislikes mary’s post
    nestor_like_nick = react_post(nick_post["id"], "like", tokens["nestor"])
    assert nestor_like_nick.status_code == 200
    assert nestor_like_nick.json()["post_id"] == nick_post["id"]
    assert nestor_like_nick.json()["like"] == 1
    assert nestor_like_nick.json()["dislike"] == 0

    nestor_dislike_mary = react_post(mary_post["id"], "dislike", tokens["nestor"])
    assert nestor_dislike_mary.status_code == 200
    assert nestor_dislike_mary.json()["post_id"] == mary_post["id"]
    assert nestor_dislike_mary.json()["like"] == 2
    assert nestor_dislike_mary.json()["dislike"] == 1

    # TC10: Counts show mary with two likes and one dislike, and nick with one like
    mary_post_response = get_post(mary_post["id"], tokens["mary"])
    assert mary_post_response.status_code == 200
    assert mary_post_response.json()["id"] == mary_post["id"]
    assert mary_post_response.json()["like"] == 2
    assert mary_post_response.json()["dislike"] == 1

    nick_post_response = get_post(nick_post["id"], tokens["nick"])
    assert nick_post_response.status_code == 200
    assert nick_post_response.json()["id"] == nick_post["id"]
    assert nick_post_response.json()["like"] == 1
    assert nick_post_response.json()["dislike"] == 0

    # TC11: mary’s attempt to like her own post is rejected
    mary_react_on_her_post = react_post(mary_post["id"], "like", tokens["mary"])
    assert mary_react_on_her_post.status_code == 403
    assert mary_react_on_her_post.json()["detail"] == "Not authorized"

    # TC12: nick and olga each add at least two comments to mary’s post
    for i in range(3):
        nick_comment_to_mary_post = add_comment(
            mary_post["id"], "nick's new comment " + str(i + 1), tokens["nick"]
        )
        assert nick_comment_to_mary_post.status_code == 201
        assert nick_comment_to_mary_post.json()["post_id"] == mary_post["id"]
        assert nick_comment_to_mary_post.json()["create_username"] == "nick"

    for i in range(2):
        olga_comment_to_mary_post = add_comment(
            mary_post["id"], "olga's new comment " + str(i + 1), tokens["olga"]
        )
        assert olga_comment_to_mary_post.status_code == 201
        assert olga_comment_to_mary_post.json()["post_id"] == mary_post["id"]
        assert olga_comment_to_mary_post.json()["create_username"] == "olga"

    # TC13: Browsing returns the correct reaction counts and comments
    mary_post_final = get_post(mary_post["id"], tokens["mary"])
    assert mary_post_final.status_code == 200
    assert mary_post_final.json()["id"] == mary_post["id"]
    assert mary_post_final.json()["like"] == 2
    assert mary_post_final.json()["dislike"] == 1
    assert len(mary_post_final.json()["comments"]) == 5


def test_TC14_TO_TC18(
    client, tokens, create_post, add_comment, react_post, get_post, freezer
):
    # TC14: nestor creates a Health post
    nestor_created_post = create_post(
        {
            "title": "nestor's 1st post",
            "body": "nestor's 1st post content",
            "topics": ["Health"],
        },
        tokens["nestor"],
    )
    assert nestor_created_post.status_code == 201
    assert nestor_created_post.json()["expires_at"] is not None

    # TC15: Health browsing returns the appropriate Health post
    health_posts = client.get(
        "/posts?topic=Health", headers={"Authorization": f"Bearer {tokens['nestor']}"}
    )
    assert health_posts.status_code == 200
    assert health_posts.json()[0]["topics"][0] == "Health"
    assert health_posts.json()[0]["status"] == "Live"
    assert health_posts.json()[0]["create_username"] == "nestor"

    # TC16: mary comments on nestor’s live Health post
    mary_comment_to_nestor_post = add_comment(
        health_posts.json()[0]["id"], "mary's new comment", tokens["mary"]
    )
    assert mary_comment_to_nestor_post.status_code == 201
    assert mary_comment_to_nestor_post.json()["post_id"] == health_posts.json()[0]["id"]
    assert mary_comment_to_nestor_post.json()["create_username"] == "mary"

    # TC17:	mary’s attempted reaction after its expiry is rejected
    freezer.move_to(timedelta(minutes=POST_EXPIRE_MINUTES + 1))
    mary_login = client.post("/auth/login", json=mary_userdata)
    mary_token = mary_login.json()["access_token"]
    mary_react = react_post(health_posts.json()[0]["id"], "like", mary_token)
    assert mary_react.status_code == 409
    assert mary_react.json()["detail"] == "Post is expired"

    # TC18:	The expired Health post remains readable with its existing comment
    expired_health_post = get_post(health_posts.json()[0]["id"], mary_token)
    assert expired_health_post.status_code == 200
    assert expired_health_post.json()["id"] == health_posts.json()[0]["id"]
    assert expired_health_post.json()["status"] == "Expired"
    assert len(expired_health_post.json()["comments"]) == 1


# TC19	Expired-post browsing for Sport returns an empty list when none exist
def test_TC19(client, tokens):
    expired_sport_posts = client.get(
        "/posts?topic=Sport&status=Expired",
        headers={"Authorization": f"Bearer {tokens['nestor']}"},
    )
    assert expired_sport_posts.status_code == 200
    assert expired_sport_posts.json() == []


# TC20	mary’s post is the most-active Tech post while the relevant Tech posts remain live
def test_TC20(client, tokens, create_post, react_post, freezer):
    mary_create_post = create_post(
        {
            "title": "mary's best post",
            "body": "mary's best post content",
            "topics": ["Tech"],
        },
        tokens["mary"],
    )
    assert mary_create_post.status_code == 201
    assert mary_create_post.json()["expires_at"] is not None

    nick_react_to_mary = react_post(
        mary_create_post.json()["id"], "like", tokens["nick"]
    )
    assert nick_react_to_mary.status_code == 200
    assert nick_react_to_mary.json()["post_id"] == mary_create_post.json()["id"]
    assert nick_react_to_mary.json()["like"] == 1
    assert nick_react_to_mary.json()["dislike"] == 0

    olga_react_to_mary = react_post(
        mary_create_post.json()["id"], "like", tokens["olga"]
    )
    assert olga_react_to_mary.status_code == 200
    assert olga_react_to_mary.json()["post_id"] == mary_create_post.json()["id"]
    assert olga_react_to_mary.json()["like"] == 2
    assert olga_react_to_mary.json()["dislike"] == 0

    nestor_react_to_mary = react_post(
        mary_create_post.json()["id"], "like", tokens["nestor"]
    )
    assert nestor_react_to_mary.status_code == 200
    assert nestor_react_to_mary.json()["post_id"] == mary_create_post.json()["id"]
    assert nestor_react_to_mary.json()["like"] == 3
    assert nestor_react_to_mary.json()["dislike"] == 0

    freezer.move_to(timedelta(minutes=20))

    nick_create_post = create_post(
        {
            "title": "nick's best post",
            "body": "nick's best post content",
            "topics": ["Tech"],
        },
        tokens["nick"],
    )

    nestor_react_to_nick = react_post(
        nick_create_post.json()["id"], "like", tokens["nestor"]
    )
    assert nestor_react_to_nick.status_code == 200
    assert nestor_react_to_nick.json()["post_id"] == nick_create_post.json()["id"]
    assert nestor_react_to_nick.json()["like"] == 1
    assert nestor_react_to_nick.json()["dislike"] == 0

    nestor_create_post = create_post(
        {
            "title": "nestor's best post",
            "body": "nestor's best post content",
            "topics": ["Tech"],
        },
        tokens["nestor"],
    )

    nick_react_to_nestor = react_post(
        nestor_create_post.json()["id"], "like", tokens["nick"]
    )
    assert nick_react_to_nestor.status_code == 200
    assert nick_react_to_nestor.json()["post_id"] == nestor_create_post.json()["id"]
    assert nick_react_to_nestor.json()["like"] == 1
    assert nick_react_to_nestor.json()["dislike"] == 0

    most_active_is_mary = client.get(
        "/topics/Tech/most-active",
        headers={"Authorization": f"Bearer {tokens['mary']}"},
    )
    assert most_active_is_mary.status_code == 200
    assert most_active_is_mary.json()["id"] == mary_create_post.json()["id"]
    assert most_active_is_mary.json()["like"] == 3
    assert most_active_is_mary.json()["status"] == "Live"


def test_duplicate_registration(client):
    registered = client.post("/auth/register", json=olga_userdata)
    assert registered.status_code == 201
    assert set(registered.json()) == {"id", "username", "email"}
    new_user = {
        "username": "new student",
        "email": olga_userdata["email"],
        "password": "secret456",
    }
    new_registered = client.post("/auth/register", json=new_user)
    assert new_registered.status_code == 409
    assert new_registered.json() == {"detail": "Email already registered"}


def test_wrong_password(client):
    registered = client.post("/auth/register", json=olga_userdata)
    assert registered.status_code == 201
    assert set(registered.json()) == {"id", "username", "email"}
    wrong_password_user = {"email": olga_userdata["email"], "password": "secret456"}
    login = client.post("/auth/login", json=wrong_password_user)
    assert login.status_code == 401
    assert login.json() == {"detail": "Invalid email or password"}


def test_token_expiry(client, freezer):
    registered = client.post("/auth/register", json=olga_userdata)
    assert registered.status_code == 201
    assert set(registered.json()) == {"id", "username", "email"}
    olga_login = client.post("/auth/login", json=olga_userdata)
    olga_token = olga_login.json()["access_token"]
    posts_before_expire = client.get(
        "/posts", headers={"Authorization": f"Bearer {olga_token}"}
    )
    assert posts_before_expire.status_code == 200
    freezer.move_to(timedelta(minutes=POST_EXPIRE_MINUTES + 1))
    posts_after_expire = client.get(
        "/posts", headers={"Authorization": f"Bearer {olga_token}"}
    )
    assert posts_after_expire.status_code == 401


def test_invalid_input(create_post, tokens):
    created_post = create_post(
        {
            "title": "olga's 1st post",
            "body": "olga's 1st post content",
            "topics": ["Teach"],
        },
        tokens["olga"],
    )
    assert created_post.status_code == 422
    created_post = create_post(
        {
            "title": "",
            "body": "olga's 1st post content",
            "topics": ["Tech"],
        },
        tokens["olga"],
    )
    assert created_post.status_code == 422


def test_retrieve_non_exist_post(client, tokens):
    post = client.get("/posts/1", headers={"Authorization": f"Bearer {tokens['olga']}"})
    assert post.status_code == 404


def test_repeated_and_switched_reaction(tokens, create_post, react_post):
    created_post = create_post(
        {
            "title": "olga's 1st post",
            "body": "olga's 1st post content",
            "topics": ["Tech"],
        },
        tokens["olga"],
    )

    nick_react = react_post(created_post.json()["id"], "like", tokens["nick"])
    assert nick_react.status_code == 200
    assert nick_react.json()["like"] == 1
    nick_react = react_post(created_post.json()["id"], "like", tokens["nick"])
    assert nick_react.status_code == 200
    assert nick_react.json()["like"] == 1
    nick_react = react_post(created_post.json()["id"], "like", tokens["nick"])
    assert nick_react.status_code == 200
    assert nick_react.json()["like"] == 1
    nick_react = react_post(created_post.json()["id"], "dislike", tokens["nick"])
    assert nick_react.status_code == 200
    assert nick_react.json()["like"] == 0
    assert nick_react.json()["dislike"] == 1


def test_empty_comment(tokens, create_post, add_comment):
    created_post = create_post(
        {
            "title": "olga's 1st post",
            "body": "olga's 1st post content",
            "topics": ["Tech"],
        },
        tokens["olga"],
    )

    nick_comment = add_comment(created_post.json()["id"], "", tokens["nick"])
    assert nick_comment.status_code == 422


def test_multiple_topic_post(client, tokens, create_post):
    created_post = create_post(
        {
            "title": "olga's 1st post",
            "body": "olga's 1st post content",
            "topics": ["Tech", "Politics"],
        },
        tokens["olga"],
    )
    assert created_post.status_code == 201
    assert len(created_post.json()["topics"]) == 2
    for topic in created_post.json()["topics"]:
        assert topic == "Tech" or topic == "Politics"

    tech_post = client.get(
        "/posts?topic=Tech", headers={"Authorization": f"Bearer {tokens['olga']}"}
    )
    assert tech_post.status_code == 200
    assert tech_post.json()[0]["id"] == created_post.json()["id"]
    politics_post = client.get(
        "/posts?topic=Politics", headers={"Authorization": f"Bearer {tokens['olga']}"}
    )
    assert politics_post.status_code == 200
    assert politics_post.json()[0]["id"] == created_post.json()["id"]


def test_ranking_ties(client, tokens, create_post, react_post):
    olga_created_post_first = create_post(
        {
            "title": "olga's 1st post",
            "body": "olga's 1st post content",
            "topics": ["Tech"],
        },
        tokens["olga"],
    )
    assert olga_created_post_first.status_code == 201

    mary_created_post_second = create_post(
        {
            "title": "mary's 2nd post",
            "body": "mary's 2nd post content",
            "topics": ["Tech"],
        },
        tokens["mary"],
    )
    assert mary_created_post_second.status_code == 201
    assert (
        mary_created_post_second.json()["created_at"]
        > olga_created_post_first.json()["created_at"]
    )

    olga_like_mary = react_post(
        mary_created_post_second.json()["id"], "like", tokens["olga"]
    )
    assert olga_like_mary.status_code == 200
    assert olga_like_mary.json()["like"] == 1
    assert olga_like_mary.json()["dislike"] == 0
    mary_like_olga = react_post(
        olga_created_post_first.json()["id"], "like", tokens["mary"]
    )
    assert mary_like_olga.status_code == 200
    assert mary_like_olga.json()["like"] == 1
    assert mary_like_olga.json()["dislike"] == 0

    most_active_is_mary = client.get(
        "/topics/Tech/most-active",
        headers={"Authorization": f"Bearer {tokens['nick']}"},
    )
    assert most_active_is_mary.status_code == 200
    assert most_active_is_mary.json()["id"] == mary_created_post_second.json()["id"]
    assert most_active_is_mary.json()["like"] == 1
    assert most_active_is_mary.json()["dislike"] == 0


def test_ranking_timestamp_ties(client, tokens, create_post, react_post, freezer):
    olga_created_post_first = create_post(
        {
            "title": "olga's 1st post",
            "body": "olga's 1st post content",
            "topics": ["Tech"],
        },
        tokens["olga"],
    )
    assert olga_created_post_first.status_code == 201

    mary_created_post_second = create_post(
        {
            "title": "mary's 2nd post",
            "body": "mary's 2nd post content",
            "topics": ["Tech"],
        },
        tokens["mary"],
    )
    assert mary_created_post_second.status_code == 201
    assert (
        olga_created_post_first.json()["created_at"]
        == mary_created_post_second.json()["created_at"]
    )
    assert olga_created_post_first.json()["id"] < mary_created_post_second.json()["id"]

    olga_like_mary = react_post(
        mary_created_post_second.json()["id"], "like", tokens["olga"]
    )
    assert olga_like_mary.status_code == 200
    assert olga_like_mary.json()["like"] == 1
    assert olga_like_mary.json()["dislike"] == 0
    mary_like_olga = react_post(
        olga_created_post_first.json()["id"], "like", tokens["mary"]
    )
    assert mary_like_olga.status_code == 200
    assert mary_like_olga.json()["like"] == 1
    assert mary_like_olga.json()["dislike"] == 0

    most_active_is_olga = client.get(
        "/topics/Tech/most-active",
        headers={"Authorization": f"Bearer {tokens['nick']}"},
    )
    assert most_active_is_olga.status_code == 200
    assert most_active_is_olga.json()["id"] == olga_created_post_first.json()["id"]
    assert most_active_is_olga.json()["like"] == 1
    assert most_active_is_olga.json()["dislike"] == 0


def test_empty_ranking(client, tokens, create_post, freezer):
    olga_created_post_first = create_post(
        {
            "title": "olga's 1st post",
            "body": "olga's 1st post content",
            "topics": ["Tech"],
        },
        tokens["olga"],
    )
    assert olga_created_post_first.status_code == 201

    most_active_is_olga = client.get(
        "/topics/Tech/most-active",
        headers={"Authorization": f"Bearer {tokens['nick']}"},
    )
    assert most_active_is_olga.status_code == 200
    assert most_active_is_olga.json()["id"] == olga_created_post_first.json()["id"]
    assert most_active_is_olga.json()["like"] == 0
    assert most_active_is_olga.json()["dislike"] == 0

    freezer.move_to(timedelta(minutes=POST_EXPIRE_MINUTES + 1))

    nick_login = client.post("/auth/login", json=nick_userdata)
    nick_token = nick_login.json()["access_token"]

    empty_most_active = client.get(
        "/topics/Tech/most-active",
        headers={"Authorization": f"Bearer {nick_token}"},
    )
    assert empty_most_active.status_code == 200
    assert empty_most_active.json() == []


def test_expiry_boundary(client, registered_users, create_post, get_post, freezer):
    current_timestamp = "2026-12-14T14:00:00"
    freezer.move_to(current_timestamp)

    nick_login = client.post("/auth/login", json=nick_userdata)
    nick_token = nick_login.json()["access_token"]

    created_post = create_post(
        {
            "title": "nick's 1st post",
            "body": "nick's 1st post content",
            "topics": ["Tech"],
        },
        nick_token,
    )
    assert created_post.status_code == 201
    assert created_post.json()["status"] == "Live"
    assert created_post.json()["created_at"] == current_timestamp
    assert created_post.json()["expires_at"] == "2026-12-14T14:30:00"

    freezer.move_to("2026-12-14T14:29:59")
    before_expiry = get_post(created_post.json()["id"], nick_token)
    assert before_expiry.status_code == 200
    assert before_expiry.json()["status"] == "Live"

    nick_login = client.post("/auth/login", json=nick_userdata)
    nick_token = nick_login.json()["access_token"]

    freezer.move_to("2026-12-14T14:30:00")
    on_expiry = get_post(created_post.json()["id"], nick_token)
    assert on_expiry.status_code == 200
    assert on_expiry.json()["status"] == "Expired"

    freezer.move_to("2026-12-14T14:30:01")
    after_expiry = get_post(created_post.json()["id"], nick_token)
    assert after_expiry.status_code == 200
    assert after_expiry.json()["status"] == "Expired"


def test_data_persistency(create_client):
    client, engine = create_client()
    try:
        with client:
            olga_registered = client.post(
                "/auth/register",
                json=olga_userdata,
            )
            assert olga_registered.status_code == 201

            olga_login = client.post("/auth/login", json=olga_userdata)
            assert olga_login.status_code == 200
    finally:
        engine.dispose()

    client, engine = create_client()
    try:
        with client:
            olga_registered = client.post(
                "/auth/register",
                json=olga_userdata,
            )
            assert olga_registered.status_code == 409

            olga_login = client.post("/auth/login", json=olga_userdata)
            assert olga_login.status_code == 200
    finally:
        engine.dispose()
