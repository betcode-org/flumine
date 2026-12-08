import logging
import requests
from tote.exceptions import ToteAPIError

from ..clients import VenueType
from ..execution.baseexecution import BaseExecution
from ..order.order import BaseOrder
from ..order.orderpackage import BaseOrderPackage, OrderPackageType
from ..events.events import OrderEvent

logger = logging.getLogger(__name__)

MAX_EXECUTION_WORKERS = 1  # todo can i send concurrent requests?


class ToteExecution(BaseExecution):
    """
    Tote execution for place only:

    - Single worker
    """

    VENUE = VenueType.TOTE

    def execute_place(
        self, order_package: BaseOrderPackage, http_session: requests.Session
    ) -> None:
        # todo async
        # todo log latency

        place_instructions = [
            order.create_place_instruction() for order in order_package
        ]
        try:
            response = order_package.client.betting_client.place_bets(
                bets=place_instructions
            )
        except ToteAPIError:
            logger.exception(
                "tote execute_place: place_bets() failed",
                extra={"place_instructions": place_instructions},
            )
            return
        if response:
            order_lookup = {o.id: o for o in order_package}
            for instruction_report in response["placeBets"]["ticket"]["bets"]["nodes"]:
                order = order_lookup[instruction_report["id"]]
                order.bet_id = int(order.id)  # because toteId is guid
                with order.trade:
                    self._order_logger(
                        order, instruction_report, order_package.package_type
                    )
                    order.execution_complete()  # always complete

    def _order_logger(
        self, order: BaseOrder, instruction_report: dict, package_type: OrderPackageType
    ):
        logger.info(
            f"Order {order.bet_id}: {instruction_report['placement']['status']}",
            extra={
                "bet_id": order.bet_id,
                "order_id": order.id,
                "return_status": instruction_report["placement"]["status"],
                "return_rejection_reason": instruction_report["placement"][
                    "rejectionReason"
                ],
                "instruction_report": instruction_report,
            },
        )
        self.flumine.log_control(OrderEvent(order, venue=order.VENUE))
        order.responses.placed(instruction_report, dt=True)
