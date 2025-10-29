import logging
from logging.handlers import TimedRotatingFileHandler
import os
import re
import time
import traceback
from flask import Flask
from pbc_analyze import PBCAnalyzer
from apscheduler.schedulers.background import BackgroundScheduler
import threading

def setup_logger(log_dir='logs', backup_count=7):
    logger = logging.getLogger('pbc_analyze_rest_api')
    logger.setLevel(logging.INFO)

    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
        

    handler = TimedRotatingFileHandler(
        filename=os.path.join(log_dir, 'pbc_analyze_api.log'),
        when='midnight',
        interval=1,
        backupCount=backup_count,
        encoding='utf-8'
    )
    handler.suffix = "%Y-%m-%d"
    handler.extMatch = re.compile(r"^\d{4}-\d{2}-\d{2}$")
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)

    # 也输出到控制台，便于本地调试
    sh = logging.StreamHandler()
    sh.setFormatter(formatter)
    logger.addHandler(sh)

    return logger

app = Flask(__name__)

logger = setup_logger()   # 先创建 api logger，便于记录后续步骤
logger.info("restapi_pbc_analyze starting - working dir: %s", os.getcwd())

# 初始化分析器（内部会设置自己的日志）
try:
    analyze = PBCAnalyzer()
    logger.info("PBCAnalyzer initialized")
except Exception as e:
    logger.error("初始化 PBCAnalyzer 失败: %s", str(e))
    logger.debug(traceback.format_exc())
    raise

_task_lock = threading.Lock()

def scheduled_task():
    # 尝试非阻塞获取锁，若获取失败说明上一次任务仍在运行，直接跳过本次调度
    if not _task_lock.acquire(blocking=False):
        logger.warning("上一次定时任务仍在运行，跳过本次触发")
        return

    start_ts = time.time()
    logger.info("定时任务启动：批量分析PBC - 开始时间: %s", time.strftime("%Y-%m-%d %H:%M:%S"))
    try:
        analyze.analyze_and_save_all()
        logger.info("定时任务完成 - 用时 %.2f 秒", time.time() - start_ts)
    except Exception as e:
        logger.error("定时任务异常: %s", str(e))
        logger.debug(traceback.format_exc())
    finally:
        _task_lock.release()

# 设置定时任务，每10分钟执行一次
scheduler = BackgroundScheduler()
job = scheduler.add_job(
    scheduled_task,
    'interval',
    minutes=10,               # 每10分钟执行一次
    id='pbc_batch_analyze',
    max_instances=1,          # 单实例，避免同一进程内并发执行
    coalesce=True,            # 如果错过多次触发，合并为一次执行
    misfire_grace_time=600    # 过期宽限（秒），10分钟内的错过触发仍可执行
)
scheduler.start()
logger.info("APScheduler started")
# 输出当前已注册的任务信息，便于验证
for j in scheduler.get_jobs():
    logger.info("Scheduled job: id=%s next_run_time=%s", j.id, j.next_run_time)

# 设置环境变量 RUN_ONCE=1，则在启动时立即执行一次定时任务，便于本地测试
# _run_once = os.environ.get("RUN_ONCE", os.environ.get("TEST_RUN", "0")).lower() in ("1", "true", "yes")
# if _run_once:
#     logger.info("环境变量 RUN_ONCE 已设置，启动时将执行一次 scheduled_task() 以便本地测试")
#     try:
#         scheduled_task()
#     except Exception as e:
#         logger.error("RUN_ONCE 执行出错: %s", str(e))
#         logger.debug(traceback.format_exc())

logger.info("服务准备就绪")

if __name__ == '__main__':
    if os.environ.get("FLASK_MODE", "0").lower() in ("1", "true", "yes"):
        logger.info("FLASK_MODE enabled — starting Flask development server on 0.0.0.0:5000")
        app.run(host='0.0.0.0', port=5000)
    else:
        logger.info("Service mode — scheduler running. Main thread will block.")
        try:
            threading.Event().wait()  # 阻塞直到进程被终止
        except (KeyboardInterrupt, SystemExit):
            logger.info("Shutdown signal received, exiting")