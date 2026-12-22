
import httpx


BASE_URL = "http://127.0.0.1:8000"


# =====================================
# REGISTER
# =====================================

def register_user(name, age, email, password):
    try:
        response = httpx.post(
            f"{BASE_URL}/auth/register",
            json={
                "name": name,
                "age": age,
                "email": email,
                "password": password
            },
            timeout=10
        )

        data = response.json()

        if response.status_code == 200:
            return True, data.get("message", "Account created.")

        return False, data.get("detail", "Registration failed.")

    except httpx.RequestError:
        return False, "Cannot connect to server."


# =====================================
# LOGIN
# =====================================

def login_user(email, password):
    try:
        response = httpx.post(
            f"{BASE_URL}/auth/login",
            json={
                "email": email,
                "password": password
            },
            timeout=10
        )

        data = response.json()

        if response.status_code == 200:
            return True, data

        return False, data.get("detail", "Login failed.")

    except httpx.RequestError:
        return False, "Cannot connect to server."


# =====================================
# GET ALL USERS
# =====================================

def get_all_users():
    response = httpx.get(
        f"{BASE_URL}/users/",
        timeout=10
    )

    response.raise_for_status()

    data = response.json()

    return [
        (
            user["id"],
            user["name"],
            user["age"],
            user["email"],
            user["created_at"]
        )
        for user in data["users"]
    ]


# =====================================
# GET USERS COUNT
# =====================================

def count_users():
    response = httpx.get(
        f"{BASE_URL}/users/count",
        timeout=10
    )

    response.raise_for_status()

    return response.json()["count"]


# =====================================
# UPDATE PROFILE
# =====================================

def update_user_profile(user_id, name, age, email):
    try:
        response = httpx.put(
            f"{BASE_URL}/users/{user_id}/profile",
            json={
                "name": name,
                "age": age,
                "email": email
            },
            timeout=10
        )

        data = response.json()

        if response.status_code == 200:
            user = data["user"]

            updated_user = (
                user["id"],
                user["name"],
                user["age"],
                user["email"]
            )

            return True, data["message"], updated_user

        return False, data.get("detail", "Update failed."), None

    except httpx.RequestError:
        return False, "Cannot connect to server.", None


# =====================================
# CHANGE PASSWORD
# =====================================

def change_user_password(user_id, current_password, new_password):
    try:
        response = httpx.put(
            f"{BASE_URL}/users/{user_id}/password",
            json={
                "current_password": current_password,
                "new_password": new_password
            },
            timeout=10
        )

        data = response.json()

        if response.status_code == 200:
            return True, data["message"]

        return False, data.get("detail", "Password change failed.")

    except httpx.RequestError:
        return False, "Cannot connect to server."
