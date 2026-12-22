
from fastapi import APIRouter, HTTPException

from ..database import (
    get_all_users,
    count_users,
    update_user_profile,
    change_user_password
)

from ..schemas import (
    UpdateProfileRequest,
    ChangePasswordRequest
)


router = APIRouter(
    prefix="/users",
    tags=["Users"]
)


# GET ALL USERS
@router.get("/")
def get_users():
    try:
        users = get_all_users()

        return {
            "users": [
                {
                    "id": user[0],
                    "name": user[1],
                    "age": user[2],
                    "email": user[3],
                    "created_at": str(user[4])
                }
                for user in users
            ]
        }

    except Exception as error:
        print("Get users error:", error)
        raise HTTPException(
            status_code=500,
            detail="Could not retrieve users."
        )


# GET USERS COUNT
@router.get("/count")
def get_users_count():
    try:
        return {"count": count_users()}

    except Exception as error:
        print("Count users error:", error)
        raise HTTPException(
            status_code=500,
            detail="Could not count users."
        )


# UPDATE USER PROFILE
@router.put("/{user_id}/profile")
def update_profile(user_id: int, user: UpdateProfileRequest):
    try:
        success, message, updated_user = update_user_profile(
            user_id,
            user.name,
            user.age,
            user.email
        )

        if not success:
            raise HTTPException(
                status_code=400,
                detail=message
            )

        return {
            "message": message,
            "user": {
                "id": updated_user[0],
                "name": updated_user[1],
                "age": updated_user[2],
                "email": updated_user[3]
            }
        }

    except HTTPException:
        raise

    except Exception as error:
        print("Update profile error:", error)
        raise HTTPException(
            status_code=500,
            detail="Could not update profile."
        )


# CHANGE PASSWORD
@router.put("/{user_id}/password")
def change_password(user_id: int, data: ChangePasswordRequest):
    try:
        success, message = change_user_password(
            user_id,
            data.current_password,
            data.new_password
        )

        if not success:
            raise HTTPException(
                status_code=400,
                detail=message
            )

        return {"message": message}

    except HTTPException:
        raise

    except Exception as error:
        print("Change password error:", error)
        raise HTTPException(
            status_code=500,
            detail="Could not change password."
        )
