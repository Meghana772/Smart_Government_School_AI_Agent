import os
BASE=os.path.dirname(os.path.abspath(__file__))
DB_PATH=os.path.join(BASE,"smart_school.db")
SECRET_KEY=os.environ.get("SECRET_KEY","dev-key")
