import redis
import secrets
import string
from backend.config import settings
from fastapi import HTTPException, status

class OTPService:
    def __init__(self):
        # Parse redis URL
        self.redis_client = redis.from_url(settings.CELERY_BROKER_URL, decode_responses=True)
        self.EXPIRATION_SECONDS = 600  # 10 minutes
        self.RATE_LIMIT_SECONDS = 60   # 1 minute between resends
        self.MAX_RETRIES = 5           # Max verification attempts

    def generate_otp(self, length=6) -> str:
        """Generates a numeric OTP."""
        return ''.join(secrets.choice(string.digits) for _ in range(length))

    def create_otp(self, email: str) -> str:
        """Generates and stores an OTP for the given email."""
        # Check rate limit (time between requests)
        last_sent = self.redis_client.get(f"otp_last_sent:{email}")
        if last_sent:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Please wait before requesting another code."
            )

        otp = self.generate_otp()
        
        # Store OTP with expiration
        self.redis_client.setex(f"otp:{email}", self.EXPIRATION_SECONDS, otp)
        
        # Set rate limit marker
        self.redis_client.setex(f"otp_last_sent:{email}", self.RATE_LIMIT_SECONDS, "1")
        
        # Reset retry count
        self.redis_client.delete(f"otp_retries:{email}")
        
        return otp

    def verify_otp(self, email: str, code: str) -> bool:
        """Verifies the OTP for the given email."""
        stored_otp = self.redis_client.get(f"otp:{email}")
        
        if not stored_otp:
            # Check if it was because of too many retries (optional logic)
            return False

        # Check retry limit
        retries = self.redis_client.incr(f"otp_retries:{email}")
        if retries > self.MAX_RETRIES:
            self.redis_client.delete(f"otp:{email}") # Revoke OTP
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Too many failed attempts. Please request a new code."
            )

        if code == stored_otp:
            # Success: clear OTP
            self.redis_client.delete(f"otp:{email}")
            self.redis_client.delete(f"otp_retries:{email}")
            return True
            
        return False

otp_service = OTPService()
