from enum import Enum
from tote.hubclient import HubClient
from betfairlightweight.resources.bettingresources import LineRangeInfo

from ..clients.clients import VenueType


class OrderTypes(Enum):
    LIMIT = "Limit"
    LIMIT_ON_CLOSE = "Limit on close"
    MARKET_ON_CLOSE = "Market on close"


class BaseOrderType:
    VENUE = None
    ORDER_TYPE = None

    def place_instruction(self) -> dict:
        raise NotImplementedError

    @property
    def info(self):
        raise NotImplementedError


class LimitOrder(BaseOrderType):
    VENUE = VenueType.BETFAIR
    ORDER_TYPE = OrderTypes.LIMIT

    def __init__(
        self,
        price: float,
        size: float = None,
        persistence_type: str = "LAPSE",
        time_in_force: str = None,
        min_fill_size: float = None,
        bet_target_type: str = None,
        bet_target_size: float = None,
        price_ladder_definition: str = "CLASSIC",
        line_range_info: LineRangeInfo = None,
    ):
        self.price = price
        self.size = size
        self.persistence_type = persistence_type
        self.time_in_force = time_in_force
        self.min_fill_size = min_fill_size
        self.bet_target_type = bet_target_type
        self.bet_target_size = bet_target_size
        self.price_ladder_definition = price_ladder_definition
        self.line_range_info = line_range_info

    def place_instruction(self) -> dict:
        return {
            "size": self.size,
            "price": self.price,
            "persistenceType": self.persistence_type,
            "timeInForce": self.time_in_force,
            "minFillSize": self.min_fill_size,
            "betTargetType": self.bet_target_type,
            "betTargetSize": self.bet_target_size,
        }

    @property
    def info(self):
        return {
            "order_type": self.ORDER_TYPE.value,
            "price": self.price,
            "size": self.size,
            "persistence_type": self.persistence_type,
            "time_in_force": self.time_in_force,
            "min_fill_size": self.min_fill_size,
            "bet_target_type": self.bet_target_type,
            "bet_target_size": self.bet_target_size,
            "price_ladder_definition": self.price_ladder_definition,
        }


class LimitOnCloseOrder(BaseOrderType):
    VENUE = VenueType.BETFAIR
    ORDER_TYPE = OrderTypes.LIMIT_ON_CLOSE

    def __init__(
        self, liability: float, price: float, price_ladder_definition: str = "CLASSIC"
    ):
        self.liability = liability
        self.price = price
        self.price_ladder_definition = price_ladder_definition

    def place_instruction(self) -> dict:
        return {
            "liability": self.liability,
            "price": self.price,
        }

    @property
    def info(self):
        return {
            "order_type": self.ORDER_TYPE.value,
            "liability": self.liability,
            "price": self.price,
            "price_ladder_definition": self.price_ladder_definition,
        }


class MarketOnCloseOrder(BaseOrderType):
    VENUE = VenueType.BETFAIR
    ORDER_TYPE = OrderTypes.MARKET_ON_CLOSE

    def __init__(self, liability: float):
        self.liability = liability

    def place_instruction(self) -> dict:
        return {
            "liability": self.liability,
        }

    @property
    def info(self):
        return {
            "order_type": self.ORDER_TYPE.value,
            "liability": self.liability,
        }


class ToteMarketOnCloseOrder(BaseOrderType):
    VENUE = VenueType.TOTE
    ORDER_TYPE = OrderTypes.MARKET_ON_CLOSE

    def __init__(
        self,
        size,
        product_id,
        product_leg_id,
        product_leg_selection_id,
        price_requested,
    ):
        self.size = size
        self.product_id = product_id
        self.product_leg_id = product_leg_id
        self.product_leg_selection_id = product_leg_selection_id
        self.liability = size
        self.price_requested = price_requested
        self.price_matched = None  # updated when finalised

    def place_instruction(self, order_id) -> dict:
        return HubClient.build_bet(
            self.product_id,
            [
                {
                    "productLegId": self.product_leg_id,
                    "selections": [
                        {"productLegSelectionID": self.product_leg_selection_id}
                    ],
                }
            ],
            stake=self.size,
            bet_id=order_id,
        )

    @property
    def info(self):
        return {
            "order_type": self.ORDER_TYPE,
            "size": self.size,
            "price_requested": self.price_requested,
            "t_product_id": self.product_id,
            "t_product_leg_id": self.product_leg_id,
            "t_product_leg_selection_id": self.product_leg_selection_id,
        }
