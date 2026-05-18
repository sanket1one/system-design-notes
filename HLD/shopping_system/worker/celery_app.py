import os
from celery import Celery
from kombu import Exchange, Queue
from celery.schedules import crontab
from config import settings

app = Celery(
    'shopping_system',
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=['tasks']
)

# ---------------------------------------------------------
# Production Best Practices: Celery Configuration
# ---------------------------------------------------------

default_exchange = Exchange('default', type='direct')
topic_exchange = Exchange('shop.topic', type='topic')
fanout_exchange = Exchange('shop.fanout', type='fanout')
dlx_exchange = Exchange('shop.dlx', type='direct')

app.conf.task_queues = (
    Queue('dlq_queue', dlx_exchange, routing_key='dlq'),
    Queue('order_queue', default_exchange, routing_key='order', queue_arguments={
        'x-dead-letter-exchange': 'shop.dlx',
        'x-dead-letter-routing-key': 'dlq'
    }),
    Queue('notification_user_queue', fanout_exchange),
    Queue('notification_admin_queue', fanout_exchange),
    Queue('analytics_queue', topic_exchange, routing_key='order.completed.*'),
)

# Set order_queue as the default to avoid looking for a 'celery' queue
app.conf.task_default_queue = 'order_queue'
app.conf.task_default_exchange = 'default'
app.conf.task_default_routing_key = 'order'

app.conf.task_create_missing_queues = False
app.conf.task_acks_late = True
app.conf.worker_prefetch_multiplier = 1
app.conf.worker_max_tasks_per_child = 1000
app.conf.accept_content = ['json']
app.conf.task_serializer = 'json'
app.conf.result_serializer = 'json'
app.conf.timezone = 'UTC'

app.conf.task_routes = {
    'tasks.process_order': {'queue': 'order_queue', 'routing_key': 'order'},
    'tasks.process_dlq': {'queue': 'dlq_queue', 'routing_key': 'dlq'},
}

app.conf.beat_schedule = {
    'daily-sales-report': {
        'task': 'tasks.generate_daily_report',
        'schedule': crontab(minute='*/1'), 
    },
}
