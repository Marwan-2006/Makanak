"""Start the program with:  python main.py   (run it from inside the app folder)"""
import database
import menus


def main():
    conn = database.get_connection()
    database.init_db(conn)
    try:
        menus.run(conn)
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
