from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # 基础服务端口
    APP_PORT: int = 8000

    # 数据库
    DATABASE_URL: str = "mysql+aiomysql://tea_user:tea_pass@localhost:3306/tea_shop"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # JWT
    SECRET_KEY: str = "change-me-to-a-long-random-string-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_DAYS: int = 7

    # 微信小程序
    WECHAT_APPID: str = ""
    WECHAT_SECRET: str = ""

    # 微信支付
    WECHAT_PAY_MCHID: str = ""
    WECHAT_PAY_KEY: str = ""

    # 阿里云 SMS
    ALIYUN_ACCESS_KEY_ID: str = ""
    ALIYUN_ACCESS_KEY_SECRET: str = ""
    ALIYUN_SMS_SIGN: str = ""
    ALIYUN_SMS_TEMPLATE: str = ""

    # 腾讯云 COS
    COS_SECRET_ID: str = ""
    COS_SECRET_KEY: str = ""
    COS_BUCKET: str = ""
    COS_REGION: str = "ap-guangzhou"

    # 快递100
    KUAIDI100_KEY: str = ""
    KUAIDI100_CUSTOMER: str = ""

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
