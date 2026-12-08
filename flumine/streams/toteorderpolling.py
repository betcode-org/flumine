import time
import logging
from tenacity import retry

from .basestream import BaseStream
from ..clients import VenueType
from ..events.events import CurrentOrdersEvent

logger = logging.getLogger(__name__)

RETRY_WAIT = BaseStream.RETRY_WAIT
START_DELAY = 2
SNAP_DELTA = 2


class ToteOrderPolling(BaseStream):
    VENUE = VenueType.TOTE

    @retry(wait=RETRY_WAIT)
    def run(self) -> None:
        logger.info(
            f"Starting ToteOrderPolling '{self.stream_id}'",
            extra={
                "stream_id": self.stream_id,
                "client_username": self.client.username,
            },
        )
        time.sleep(5)  # wait for markets

        while self.is_alive():
            try:
                current_orders = self.betting_client.get_bets()
            except Exception:
                logger.error(
                    "ToteOrderPolling %s run error", self.stream_id, exc_info=True
                )
                time.sleep(SNAP_DELTA)
                continue

            self._process_current_orders(current_orders["bets"]["nodes"])

            time.sleep(self.streaming_timeout)

        logger.info(
            f"Stopped ToteOrderPolling '{self.stream_id}'",
            extra={
                "stream_id": self.stream_id,
                "client_username": self.client.username,
            },
        )

    def _process_current_orders(self, current_orders: list):
        if current_orders or self.flumine.markets.live_orders:
            self.flumine.handler_queue.put(
                CurrentOrdersEvent(current_orders, venue=self.VENUE)
            )

    @property
    def stream_running(self) -> bool:
        return True
