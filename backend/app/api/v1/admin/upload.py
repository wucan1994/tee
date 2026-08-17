from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.api.deps import get_current_admin
from app.models.admin import Admin

router = APIRouter(prefix="/admin", tags=["管理-上传"])

class UploadTokenRequest(BaseModel):
    file_type: str

@router.post("/upload-token")
async def get_upload_token(body: UploadTokenRequest, admin: Admin = Depends(get_current_admin)):
    import uuid
    from datetime import datetime
    
    # 这里 mock 一个 URL，真实环境应返回腾讯云 COS 的预签名 URL
    ext = body.file_type.split("/")[-1] if "/" in body.file_type else "jpg"
    filename = f"{uuid.uuid4().hex}.{ext}"
    date_path = datetime.now().strftime("%Y/%m/%d")
    key = f"uploads/{date_path}/{filename}"
    
    return {
        "upload_url": f"https://mock-cos.com/upload/{key}",
        "key": key
    }
