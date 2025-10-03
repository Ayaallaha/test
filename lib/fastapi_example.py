from fastapi import FastAPI
from pydantic import BaseModel
from typing import List, Optional, Dict
import uvicorn
import multiprocessing

import re

app = FastAPI()
users: List[dict] = []
user_id_counter = 1  # عداد لعمل IDs

class RegisterUser(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    email: Optional[str] = None
    password: Optional[str] = None
    confirm_password: Optional[str] = None
    gender: Optional[str] = None
    country: Optional[str] = None

def validate_user_data(data: dict) -> Dict[str, str]:
    errors: Dict[str, str] = {}

    first_name = (data.get("first_name") or "").strip()
    if not first_name:
        errors["first_name"] = "اسم المستخدم الأول إجباري"

    last_name = (data.get("last_name") or "").strip()
    if not last_name:
        errors["last_name"] = "اسم المستخدم الثاني إجباري"
    elif len(last_name) < 2:
        errors["last_name"] = "الاسم الثاني يجب أن يكون على الأقل حرفين"

    email = (data.get("email") or "").strip()
    if not email:
        errors["email"] = "البريد الإلكتروني إجباري"
    elif not re.match(r"[^@]+@[^@]+\.[^@]+", email):
        errors["email"] = "البريد الإلكتروني غير صالح"

    password = (data.get("password") or "").strip()
    if not password:
        errors["password"] = "كلمة السر إجباريه"
    elif len(password) < 5:
        errors["password"] = "كلمة السر يجب أن تكون على الأقل 5 أحرف"

    confirm_password = data.get("confirm_password") or ""
    if confirm_password != password:
        errors["confirm_password"] = "كلمة السر وتأكيدها غير متطابقين"

    if any(u["email"] == email for u in users):
        errors["email"] = "البريد الإلكتروني مستخدم مسبقًا"

    return errors

@app.post("/register")
async def register_user(user: RegisterUser):
    global user_id_counter
    user_data = user.dict()
    errors = validate_user_data(user_data)
    if errors:
        return {"errors": errors}

    user_data["id"] = user_id_counter
    user_id_counter += 1
    users.append(user_data)
    return {"message": "تم التسجيل بنجاح", "user": user_data}

@app.get("/user/{user_id}")
async def get_user(user_id: int):
    for u in users:
        if u["id"] == user_id:
            return {"user": u}
    return {"error": "المستخدم غير موجود"}

@app.post("/login")
async def login_user(data: dict):
    errors: Dict[str, str] = {}

    email = (data.get("email") or "").strip()
    password = (data.get("password") or "").strip()

    # التحقق من البريد
    if not email:
        errors["email"] = "البريد الإلكتروني إجباري"
    elif not re.match(r"[^@]+@[^@]+\.[^@]+", email):
        errors["email"] = "البريد الإلكتروني غير صالح"

    # التحقق من كلمة السر
    if not password:
        errors["password"] = "كلمة السر إجباريه"
    elif len(password) < 5:
        errors["password"] = "كلمة السر يجب أن تكون على الأقل 5 أحرف"

    if errors:
        return {"errors": errors}

    # البحث عن المستخدم عبر البريد
    user = next((u for u in users if u.get("email") == email), None)

    if not user:
        return {"errors": {"email": "البريد الإلكتروني غير موجود"}}

    # التحقق من كلمة السر
    if user.get("password") != password:
        return {"errors": {"password": "كلمة السر غير صحيحة"}}

    return {
        "message": "تسجيل الدخول ناجح",
        "user": user
    }

@app.delete("/user/{user_id}")
async def delete_user(user_id: int):
    global users
    for u in users:
        if u.get("id") == user_id:
            users = [usr for usr in users if usr.get("id") != user_id]
            return {"message": "تم حذف المستخدم بنجاح"}
    return {"error": "المستخدم غير موجود"}


@app.put("/user/{user_id}")
async def update_user(user_id: int, updated_data: RegisterUser):
    for u in users:
        if u["id"] == user_id:
            for key, value in updated_data.dict().items():
                if value is not None:
                    u[key] = value
            return {"message": "تم تحديث البيانات بنجاح", "user": u}
    return {"error": "المستخدم غير موجود"}

if __name__ == "__main__":
    multiprocessing.freeze_support()
    print("🚀 FastAPI server running at http://0.0.0.0:8000")
    uvicorn.run("fastapi_example:app", host="0.0.0.0", port=8000, reload=True)
