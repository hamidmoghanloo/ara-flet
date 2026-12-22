
from fastapi import APIRouter, HTTPException

from ..database import add_user, verify_login
from ..schemas import RegisterRequest, LoginRequest


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


# ==========================================
# REGISTER
# ==========================================

@router.post("/register")
def register_user(user: RegisterRequest):

    success, message = add_user(
        user.name,
        user.age,
        user.email,
        user.password
    )

    if not success:

        if "already registered" in message:
            raise HTTPException(status_code=409, detail=message)

        if "Invalid age" in message:
            raise HTTPException(status_code=400, detail=message)

        raise HTTPException(status_code=500, detail=message)

    return {
        "message": message
    }


# ==========================================
# LOGIN
# ==========================================

@router.post("/login")
def login_user(user: LoginRequest):

    try:
        logged_user = verify_login(
            user.email,
            user.password
        )

        if not logged_user:
            raise HTTPException(
                status_code=401,
                detail="Incorrect email or password."
            )

        return {
            "message": "Login successful.",
            "user_id": logged_user[0],
            "name": logged_user[1],
            "age": logged_user[2],
            "email": logged_user[3]
            }

    except Exception as error:
        print("Login error:", error)

        return HTTPException(
            status_code=400,
            detail="Login failed."
        )
