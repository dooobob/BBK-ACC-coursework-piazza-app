from fastapi import APIRouter

router = APIRouter()


@router.post("")
def create_post():
    return {"message": "create a post"}


@router.get("")
def get_posts():
    return {"message": "retrieve posts"}


@router.get("/{post_id}")
def get_post():
    return {"message": "retrieve a post matches post_id"}


@router.put("/{post_id}/reaction")
def post_react():
    return {"message": "react to the post"}


@router.post("/{post_id}/comments")
def post_comment():
    return {"message": "add a comment to the post"}
