from app.db import engine, Base
from app.models import TaskRun, Thought, Artifact

def main():
    Base.metadata.create_all(bind=engine)
    print("Database tables created.")

if __name__ == "__main__":
    main()
