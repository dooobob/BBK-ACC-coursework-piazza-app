# Course Work - Piazza App

An application for discussions between registered users. Users can create posts, react and make comment on created posts. Users can retrieve posts by topics and find out the most-active live post.

## Requirements

```text
fastapi==0.141.1
uvicorn==0.52.4
sqlalchemy==2.0.55
pwdlib[argon2]==0.3.1
PyJWT==2.15.1
email-validator==2.3.0
pytest==9.1.1
httpx==0.28.1
```

## Install

```bash
python -m pip install -r requirements.txt
```

## Run

```bash
uvicorn main:app --reload
```

## Endpoints

| Method | Path                          | Description                                               |
| ------ | ----------------------------- | --------------------------------------------------------- |
| GET    | `/`                           | Check the API is running                                  |
| GET    | `/health`                     | Check the health                                          |
| POST   | `/auth/register`              | Register a user                                           |
| POST   | `/auth/login`                 | Authenticate a user                                       |
| POST   | `/posts`                      | Create a post                                             |
| GET    | `/posts`                      | Retrieve posts                                            |
| GET    | `/posts/{post_id}`            | Retrieve a post                                           |
| PUT    | `/posts/{post_id}/reaction`   | Set user's reaction                                       |
| POST   | `/posts/{post_id}/comments`   | Add a comment on the post                                 |
| GET    | `/topics/{topic}/most-active` | Retrieve the most-active live post matches with the topic |

API documentation: `/docs`
