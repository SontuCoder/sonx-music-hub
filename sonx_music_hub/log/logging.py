import logging

from sonx_music_hub.version_controller.release_config import RELEASE_CHANNEL

logger = logging.getLogger("sonx_music_hub")

if RELEASE_CHANNEL == "test":
    logger.setLevel(logging.DEBUG)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.DEBUG)

    formatter = logging.Formatter(
        "[%(levelname)s] %(asctime)s - %(message)s",
        datefmt="%H:%M:%S",
    )

    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

else:
    logger.addHandler(logging.NullHandler())