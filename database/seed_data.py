from database.db import conn
# ALL FICTIONAL SAMPLE DATA. Costs illustrative INR.
S=[("GHPS-001","Government Higher Primary School A","Riverdale",450,8,12,40,0,1,1,0,0,0,1,"Poor",1500000,68,52),
("GHPS-002","Government Higher Primary School B","Riverdale",320,10,10,10,1,1,1,1,1,0,1,"Good",800000,91,74),
("GHS-003","Government High School Hillview","Hillview",610,18,16,25,1,0,1,0,1,0,1,"Fair",1800000,79,61),
("GPS-004","Government Primary School Lakeside","Lakeside",180,4,6,55,0,0,0,0,0,0,0,"Critical",900000,62,45),
("GHS-005","Government High School Greenfield","Greenfield",820,24,22,15,1,1,1,1,1,1,1,"Good",2200000,88,72),
("GHPS-006","Government Higher Primary School Sunrise","Hillview",390,7,9,30,1,1,0,0,0,0,1,"Fair",1000000,74,58),
("GPS-007","Government Primary School Meadow","Meadow",140,5,5,5,1,1,1,0,1,0,1,"Good",500000,93,78),
("GHS-008","Government High School Eastgate","Eastgate",700,15,18,35,1,1,1,0,0,0,0,"Poor",1900000,71,55),
("GHPS-009","Government Higher Primary School Palm","Lakeside",280,9,8,20,0,1,1,0,1,0,1,"Fair",750000,82,64),
("GPS-010","Government Primary School Orchard","Greenfield",210,6,6,45,1,0,1,0,0,0,0,"Poor",700000,76,57),
("GHS-011","Government High School Northpoint","Northpoint",930,22,24,18,1,1,1,1,1,1,1,"Good",2400000,86,69),
("GHPS-012","Government Higher Primary School Cedar","Northpoint",360,6,9,50,0,1,0,0,0,0,1,"Critical",1100000,66,48),
("GPS-013","Government Primary School Brook","Meadow",95,3,4,12,1,1,1,0,0,0,1,"Fair",350000,89,70),
("GHS-014","Government High School Southbank","Eastgate",540,12,14,28,1,0,1,1,1,0,1,"Fair",1400000,80,62),
("GHPS-015","Government Higher Primary School Ridge","Hillview",420,14,11,8,1,1,1,1,1,1,1,"Good",950000,92,76),
("GPS-016","Government Primary School Bay","Lakeside",230,4,7,38,0,0,1,0,0,0,0,"Poor",800000,70,50)]
SUBJ=["Mathematics","Science","English","Social Studies","Language"]
OFF=[-9,-6,-2,3,5]; MONTHS=["Jun","Jul","Aug","Sep","Oct","Nov"]
def seed():
    c=conn()
    for i,s in enumerate(S):
        sid=c.execute("INSERT INTO schools(code,name,district,students,teachers,classrooms,damaged_pct,water,toilets,electricity,internet,library,computer_lab,playground,condition,budget,attendance,performance) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",s).lastrowid
        for j,sub in enumerate(SUBJ):
            c.execute("INSERT INTO subject_performance(school_id,subject,class_level,avg_marks) VALUES(?,?,?,?)",(sid,sub,"Grades 1-8",max(20,min(95,s[17]+OFF[(j+i)%5]))))
        for k,m in enumerate(MONTHS):
            c.execute("INSERT INTO attendance_monthly(school_id,month,pct) VALUES(?,?,?)",(sid,m,max(40,min(99,s[16]+[2,1,-1,-2,0,1][(k+i)%6]))))
    c.commit(); c.close()
