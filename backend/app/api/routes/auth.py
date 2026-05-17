from fastapi import APIRouter

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register")
def register() -> dict[str, str]:
    return {"message": "Not implemented yet"}


@router.post("/login")
def login() -> dict[str, str]:
    return {"message": "Not implemented yet"}


@router.get("/me")
def me() -> dict[str, str]:
    return {"message": "Not implemented yet"}
