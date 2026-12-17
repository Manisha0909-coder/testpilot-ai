from app.services.logger import setup_logger


def test_setup_logger():
    logger = setup_logger("test_logger")

    assert logger.name == "test_logger"
    assert logger.level == 20
    assert len(logger.handlers) > 0