import os
from mysql.connector import connect, Error
import logging
"""
MySQL 连接配置

staff_code varchar（300）comment员工编号 
staff_name varchar (300) comment员工名字	
item_goal varchar (3000) comment业务目标	
key_desc varchar(3000) comment关键举措	
ai_score varchar(300) comment AI打分  
result varchar(3000) comment AI评价结果
improvement_suggestion varchar(3000) comment AI改进建议   
activity_name varchar(600) comment 绩效活动	
assess_cycle varchar(300) comment 绩效时间 

"""

DB_CONFIG = {
    'host': "10.9.246.102",
    'user': "usr_mis",
    'password': "eR3cLk.wp5",
    'database': "mis",
    'port': 3306,
    'charset': 'utf8mb4',
}

logger = logging.getLogger("mysql_client")
logger.setLevel(logging.INFO)

def create_connection():
    connection = connect(**DB_CONFIG)
    return connection

def create_table(connection):
    create_table_query = """
    CREATE TABLE IF NOT EXISTS pbc_analyze_result (
        id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
        staff_code VARCHAR(300) COMMENT '员工编号',
        staff_name VARCHAR(300) COMMENT '员工名字',
        item_goal VARCHAR(3000) COMMENT '业务目标',
        key_desc VARCHAR(3000) COMMENT '关键举措',
        ai_score VARCHAR(300) COMMENT 'AI打分',
        result VARCHAR(3000) COMMENT 'AI评价结果',
        improvement_suggestion VARCHAR(3000) COMMENT 'AI改进建议',
        activity_name VARCHAR(600) COMMENT '绩效活动',
        assess_cycle VARCHAR(300) COMMENT '绩效时间'
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
    """
    try:
        cursor = connection.cursor()
        cursor.execute(create_table_query)
        connection.commit()
        print("Table 'pbc_analyze_result' created successfully")
    except Error as e:
        print(f"The error '{e}' occurred")
    finally:
        cursor.close()

def main():
    connection = create_connection()
    if connection:
        create_table(connection)
        connection.close()


def fetch_pbc_records(connection):
    query = """
        SELECT STAFF_CODE, STAFF_NAME, ASSESS_ITEM_NAME, VALUE_ITEM_DESC, ACTIVITY_NAME, ASSESS_CYCLE
        FROM T_HR_PERF_ACTIVITY_ASS_DET_DF
        WHERE ASSESS_CYCLE = '2025年三季度'
        LIMIT 100
    """
    cursor = connection.cursor()
    cursor.execute(query)
    rows = cursor.fetchall()
    cursor.close()
    return rows

def fetch_pbc_records_iter(connection, batch_size=500, assess_cycle='2025年三季度'):
    """
    以 generator 方式按 batch_size 返回记录，减少内存占用并便于长任务处理。
    """
    query = """
        SELECT STAFF_CODE, STAFF_NAME, ASSESS_ITEM_NAME, VALUE_ITEM_DESC, ACTIVITY_NAME, ASSESS_CYCLE
        FROM T_HR_PERF_ACTIVITY_ASS_DET_DF
        WHERE ASSESS_CYCLE = %s
    """
    cursor = connection.cursor()
    cursor.execute(query, (assess_cycle,))
    while True:
        rows = cursor.fetchmany(batch_size)
        if not rows:
            break
        for r in rows:
            yield r
    cursor.close()

def insert_analyze_result(connection, staff_code, staff_name, item_goal, key_desc, ai_score, result, improvement_suggestion, activity_name, assess_cycle):
    insert_query = """
        INSERT INTO pbc_analyze_result
        (staff_code, staff_name, item_goal, key_desc, ai_score, result, improvement_suggestion, activity_name, assess_cycle)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    cursor = connection.cursor()
    cursor.execute(insert_query, (
        staff_code, staff_name, item_goal, key_desc, ai_score, result, improvement_suggestion, activity_name, assess_cycle
    ))
    connection.commit()
    cursor.close()

    
if __name__ == "__main__":
    main()