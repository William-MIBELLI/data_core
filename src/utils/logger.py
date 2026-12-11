import logging


def setup_logging(level: int = logging.INFO) -> None:
  """Configure le logger pour les executions locales"""
  logging.basicConfig(
      level=level, format="%(asctime)s [%(levelname)s] %(name)s %(message)s"
  )