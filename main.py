import logging
from pathlib import Path

from config import load_config
from generator import BookGenerator


def setup_logging(config):
    log_level = config.logging.level
    log_format = config.logging.format
    log_file = config.logging.file

    Path(log_file).parent.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        level=getattr(logging, log_level),
        format=log_format,
        handlers=[
            logging.FileHandler(log_file, encoding='utf-8'),
            logging.StreamHandler()
        ]
    )


def main():
    config_path = Path(__file__).parent / 'config.yaml'

    config = load_config(config_path)
    setup_logging(config)

    logger = logging.getLogger(__name__)
    logger.info("SoftExam-AI 启动")
    logger.info(f"配置文件: {config_path}")
    logger.info(f"输出目录: {config.output.directory}")
    logger.info(f"模型: {config.model.name}")

    generator = BookGenerator(config)

    logger.info("SoftExam-AI 初始化完成")


if __name__ == '__main__':
    main()
