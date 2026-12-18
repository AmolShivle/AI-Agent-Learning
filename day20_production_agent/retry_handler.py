import time
import logging
from functools import wraps

logger = logging.getLogger("day20_retry")


def retry(
    max_attempts: int = 3,
    initial_delay: float = 1,
    backoff_factor: float = 2,
    exceptions: tuple = (Exception,)
):

    def decorator(func):

        @wraps(func)
        def wrapper(*args, **kwargs):

            delay = initial_delay

            for attempt in range(1, max_attempts + 1):

                try:
                    logger.info(
                        f"Attempt {attempt}/{max_attempts}: "
                        f"{func.__name__}"
                    )

                    return func(*args, **kwargs)

                except exceptions as error:

                    logger.warning(
                        f"Attempt {attempt} failed: {error}"
                    )

                    if attempt == max_attempts:
                        logger.error(
                            f"{func.__name__} failed after "
                            f"{max_attempts} attempts"
                        )
                        raise

                    logger.info(
                        f"Retrying in {delay} seconds..."
                    )

                    time.sleep(delay)

                    delay *= backoff_factor

        return wrapper

    return decorator
