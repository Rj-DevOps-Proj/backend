from services.students.app import create_app

app = create_app()

if __name__ == "__main__":
    from os import getenv

    app.run(
        host=str(getenv("HOST")),
        port=int(getenv("PORT")),
        log_level="info",
        debug=True
    )
