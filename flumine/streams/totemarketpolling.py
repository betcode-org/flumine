import datetime
import time
import logging
from tenacity import retry
from tote.exceptions import ToteAPIError

from ..streams.basestream import BaseStream
from ..clients import VenueType
from ..events.events import MarketBookEvent, RawDataEvent

logger = logging.getLogger(__name__)

RETRY_WAIT = BaseStream.RETRY_WAIT
START_DELAY = 2
SNAP_DELTA = 2


class ToteMarketPolling(BaseStream):
    VENUE = VenueType.TOTE

    @retry(wait=RETRY_WAIT)
    def run(self) -> None:
        logger.info(
            f"Starting ToteMarketPolling '{self.stream_id}'",
            extra={
                "stream_id": self.stream_id,
                "client_username": self.client.username,
            },
        )
        data = self.market_filter.pop("data", False)

        while self.is_alive():
            try:
                products = self.client.betting_client.get_products(**self.market_filter)
            except ToteAPIError:
                logger.error(
                    "ToteMarketPolling %s run error", self.stream_id, exc_info=True
                )
                time.sleep(SNAP_DELTA)
                continue

            products = products["products"]["nodes"]
            if products:
                for product in products:
                    product["publish_time"] = datetime.datetime.now(
                        tz=datetime.timezone.utc
                    )
                    product["streaming_unique_id"] = self.stream_id

                if data:
                    pt = int(time.time() * 1e3)
                    _event = (self.stream_id, "TOTE", pt, products)
                    self.flumine.handler_queue.put(
                        RawDataEvent(_event, venue=self.VENUE)
                    )
                else:
                    self.flumine.handler_queue.put(
                        MarketBookEvent(products, venue=self.VENUE)
                    )
            time.sleep(self.streaming_timeout or 5)

        logger.info(
            f"Stopped ToteMarketPolling '{self.stream_id}'",
            extra={
                "stream_id": self.stream_id,
                "client_username": self.client.username,
            },
        )

    @property
    def stream_running(self) -> bool:
        return True
