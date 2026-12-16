"""Student Management System (console prototype): user interface layer."""
import database


def main():
    conn = database.connect()
    database.init_db(conn)
    print("=== STUDENT MANAGEMENT SYSTEM ===")
    print(f"Database ready: {database.DB_FILE}")
    conn.close()


if __name__ == "__main__":
    main()