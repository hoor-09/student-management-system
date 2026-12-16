"""Student Management System (console prototype): user interface layer."""
import getpass

import auth
import database
import seed_data


def login_screen(conn):
    """Ask for credentials. Allow auth.MAX_ATTEMPTS tries. Return the user, or None."""
    print("\n=== STUDENT MANAGEMENT SYSTEM: LOGIN ===")
    for attempt in range(1, auth.MAX_ATTEMPTS + 1):
        username = input("Username: ").strip()
        password = getpass.getpass("Password: ")
        user = auth.authenticate(conn, username, password)
        if user:
            print(f"\nLogin successful. Welcome, {user['full_name']} ({user['role']}).")
            return user
        print(f"Invalid username or password. {auth.MAX_ATTEMPTS - attempt} attempt(s) left.")
    print("Too many failed attempts. Access denied.")
    return None


def role_menu(conn, user):
    """Temporary menu: shows the role. The real menus are added in the next feature."""
    print(f"You are logged in as a {user['role']}.")
    print("More options will be added in later features.")


def main():
    conn = database.connect()
    database.init_db(conn)
    if seed_data.seed_demo_data(conn):
        print("Demo accounts created (see README).")
    user = login_screen(conn)
    if user:
        role_menu(conn, user)
        print("Logged out. Goodbye.")
    conn.close()


if __name__ == "__main__":
    main()