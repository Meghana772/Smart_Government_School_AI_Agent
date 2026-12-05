import pandas as pd
from database.db import q
def collect():  # PERCEPTION
    return pd.DataFrame(q("SELECT * FROM schools ORDER BY id"))
def subjects(): return pd.DataFrame(q("SELECT s.name school,sp.* FROM subject_performance sp JOIN schools s ON s.id=sp.school_id"))
