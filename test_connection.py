from sqlalchemy import create_engine, text

engine = create_engine('oracle+cx_oracle://TABIRAC_BDSA_2024:oracle@193.226.34.57:1521/?service_name=orclpdb.docker.internal')

with engine.connect() as connection:
    result = connection.execute(text("select sysdate from dual"))
    for row in result:
        print("Current date:", row[0])


