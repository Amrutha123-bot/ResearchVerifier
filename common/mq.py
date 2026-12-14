import pika
from common.config import RABBITMQ_URL


def get_connection():
    params = pika.URLParameters(RABBITMQ_URL)
    params.connection_attempts = 1
    params.socket_timeout = 5
    params.stack_timeout = 10
    params.blocked_connection_timeout = 5

    return pika.BlockingConnection(params)


def check_rabbitmq():
    connection = get_connection()

    try:
        return connection.is_open
    finally:
        connection.close()