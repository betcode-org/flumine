import unittest
from unittest import mock

from flumine.order.ordertype import (
    VenueType,
    OrderTypes,
    BaseOrderType,
    LimitOrder,
    LimitOnCloseOrder,
    MarketOnCloseOrder,
    ToteMarketOnCloseOrder,
)


class BaseOrderTypeTest(unittest.TestCase):
    def setUp(self) -> None:
        self.order_type = BaseOrderType()

    def test_init(self):
        self.assertIsNone(self.order_type.VENUE)
        self.assertIsNone(self.order_type.ORDER_TYPE)

    def test_place_instruction(self):
        with self.assertRaises(NotImplementedError):
            self.order_type.place_instruction()

    def test_info(self):
        with self.assertRaises(NotImplementedError):
            assert self.order_type.info


class LimitOrderTest(unittest.TestCase):
    def setUp(self) -> None:
        self.mock_line_range_info = mock.Mock()
        self.order_type = LimitOrder(
            1.01,
            2,
            "PERSIST",
            "YES",
            34.5,
            "NO",
            2,
            "FINEST",
            self.mock_line_range_info,
        )

    def test_init(self):
        self.assertEqual(self.order_type.VENUE, VenueType.BETFAIR)
        self.assertEqual(self.order_type.ORDER_TYPE, OrderTypes.LIMIT)
        self.assertEqual(self.order_type.price, 1.01)
        self.assertEqual(self.order_type.size, 2)
        self.assertEqual(self.order_type.persistence_type, "PERSIST")
        self.assertEqual(self.order_type.time_in_force, "YES")
        self.assertEqual(self.order_type.min_fill_size, 34.5)
        self.assertEqual(self.order_type.bet_target_type, "NO")
        self.assertEqual(self.order_type.bet_target_size, 2)
        self.assertEqual(self.order_type.price_ladder_definition, "FINEST")
        self.assertEqual(self.order_type.line_range_info, self.mock_line_range_info)

    def test_place_instruction(self):
        self.assertEqual(
            self.order_type.place_instruction(),
            {
                "betTargetSize": 2,
                "betTargetType": "NO",
                "minFillSize": 34.5,
                "persistenceType": "PERSIST",
                "price": 1.01,
                "size": 2,
                "timeInForce": "YES",
            },
        )

    def test_info(self):
        self.assertEqual(
            self.order_type.info,
            {
                "bet_target_size": 2,
                "bet_target_type": "NO",
                "min_fill_size": 34.5,
                "order_type": "Limit",
                "persistence_type": "PERSIST",
                "price": 1.01,
                "size": 2,
                "time_in_force": "YES",
                "price_ladder_definition": "FINEST",
            },
        )


class LimitOnCloseOrderTest(unittest.TestCase):
    def setUp(self) -> None:
        self.order_type = LimitOnCloseOrder(64, 1.01)

    def test_init(self):
        self.assertEqual(self.order_type.VENUE, VenueType.BETFAIR)
        self.assertEqual(self.order_type.ORDER_TYPE, OrderTypes.LIMIT_ON_CLOSE)
        self.assertEqual(self.order_type.liability, 64)
        self.assertEqual(self.order_type.price, 1.01)
        self.assertEqual(self.order_type.price_ladder_definition, "CLASSIC")

    def test_place_instruction(self):
        self.assertEqual(
            self.order_type.place_instruction(), {"price": 1.01, "liability": 64}
        )

    def test_info(self):
        self.assertEqual(
            self.order_type.info,
            {
                "liability": 64,
                "order_type": "Limit on close",
                "price": 1.01,
                "price_ladder_definition": "CLASSIC",
            },
        )


class MarketOnCloseOrderTest(unittest.TestCase):
    def setUp(self) -> None:
        self.order_type = MarketOnCloseOrder(128)

    def test_init(self):
        self.assertEqual(self.order_type.VENUE, VenueType.BETFAIR)
        self.assertEqual(self.order_type.ORDER_TYPE, OrderTypes.MARKET_ON_CLOSE)
        self.assertEqual(self.order_type.liability, 128)

    def test_place_instruction(self):
        self.assertEqual(self.order_type.place_instruction(), {"liability": 128})

    def test_info(self):
        self.assertEqual(
            self.order_type.info, {"liability": 128, "order_type": "Market on close"}
        )


class ToteMarketOnCloseOrderTest(unittest.TestCase):
    def setUp(self) -> None:
        self.order_type = ToteMarketOnCloseOrder(2.00, "123", "456", "678", 12.00)

    def test_init(self):
        self.assertEqual(self.order_type.VENUE, VenueType.TOTE)
        self.assertEqual(self.order_type.ORDER_TYPE, OrderTypes.MARKET_ON_CLOSE)
        self.assertEqual(self.order_type.size, 2.00)
        self.assertEqual(self.order_type.product_id, "123")
        self.assertEqual(self.order_type.product_leg_id, "456")
        self.assertEqual(self.order_type.product_leg_selection_id, "678")
        self.assertEqual(self.order_type.liability, 2.00)
        self.assertEqual(self.order_type.price_requested, 12.00)
        self.assertIsNone(self.order_type.price_matched)

    def test_place_instruction(self):
        self.assertEqual(
            self.order_type.place_instruction(123),
            {
                "betId": 123,
                "legs": [
                    {
                        "productLegId": "456",
                        "selections": [{"productLegSelectionID": "678"}],
                    }
                ],
                "productId": "123",
                "stake": {"currencyCode": "GBP", "totalAmount": 2.0},
            },
        )

    def test_info(self):
        self.assertEqual(
            self.order_type.info,
            {
                "order_type": OrderTypes.MARKET_ON_CLOSE,
                "size": 2.00,
                "price_requested": 12.00,
                "t_product_id": "123",
                "t_product_leg_id": "456",
                "t_product_leg_selection_id": "678",
            },
        )
