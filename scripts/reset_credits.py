import sys
import os
# Add parent directory to path to allow importing api module
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from api.models.database import SessionLocal, User

def reset_credits():
    db = SessionLocal()
    try:
        users = db.query(User).all()
        print(f"Found {len(users)} users.")
        for user in users:
            print(f"Resetting credits for {user.email} (Current: {user.ai_credits})")
            user.ai_credits = 50  # Give plenty of credits for testing
            user.ai_credits_used_total = 0 # Optional: reset usage history
        
        db.commit()
        print("✅ Successfully reset AI credits for all users.")
    except Exception as e:
        print(f"❌ Error resetting credits: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    reset_credits()
