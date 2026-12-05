CREATE TABLE IF NOT EXISTS schools(id INTEGER PRIMARY KEY AUTOINCREMENT, code TEXT UNIQUE NOT NULL, name TEXT NOT NULL, district TEXT NOT NULL,
 students INTEGER NOT NULL, teachers INTEGER NOT NULL, classrooms INTEGER NOT NULL, damaged_pct REAL DEFAULT 0,
 water INTEGER DEFAULT 0, toilets INTEGER DEFAULT 0, electricity INTEGER DEFAULT 0, internet INTEGER DEFAULT 0, library INTEGER DEFAULT 0,
 computer_lab INTEGER DEFAULT 0, playground INTEGER DEFAULT 0, condition TEXT DEFAULT 'Fair', budget REAL DEFAULT 0,
 attendance REAL DEFAULT 80, performance REAL DEFAULT 60, is_sample INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS subject_performance(id INTEGER PRIMARY KEY AUTOINCREMENT, school_id INTEGER, subject TEXT, class_level TEXT, avg_marks REAL,
 FOREIGN KEY(school_id) REFERENCES schools(id) ON DELETE CASCADE);
CREATE TABLE IF NOT EXISTS attendance_monthly(id INTEGER PRIMARY KEY AUTOINCREMENT, school_id INTEGER, month TEXT, pct REAL,
 FOREIGN KEY(school_id) REFERENCES schools(id) ON DELETE CASCADE);
CREATE TABLE IF NOT EXISTS recommendations(id INTEGER PRIMARY KEY AUTOINCREMENT, school_id INTEGER, problem TEXT, category TEXT, severity REAL, priority_score REAL,
 level TEXT, solution TEXT, cost REAL, improvement TEXT, reason TEXT, status TEXT DEFAULT 'Pending', approved_amount REAL, run_id INTEGER,
 FOREIGN KEY(school_id) REFERENCES schools(id) ON DELETE CASCADE);
CREATE TABLE IF NOT EXISTS action_plans(id INTEGER PRIMARY KEY AUTOINCREMENT, school_id INTEGER, step TEXT, timeline TEXT, created TEXT,
 FOREIGN KEY(school_id) REFERENCES schools(id) ON DELETE CASCADE);
CREATE TABLE IF NOT EXISTS decision_history(id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, schools INTEGER, problems INTEGER, critical INTEGER, note TEXT);
