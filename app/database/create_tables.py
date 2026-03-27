from app.database.connection import init_database

if __name__ == "__main__":
    init_database()
    print("Tables created successfully")
