from database import engine
from sqlalchemy import text

try:
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT COUNT(*) FROM species")
        )

        total = result.scalar()

        print("Database connected successfully!")
        print(f"Total animals: {total}")

except Exception as e:
    print("Database connection failed.")
    print(e)