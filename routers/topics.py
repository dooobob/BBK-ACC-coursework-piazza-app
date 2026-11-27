from fastapi import APIRouter

router = APIRouter()


@router.get("/{topic}/most-active")
def get_most_active():
    return {"message": "retrieve the most active post"}
