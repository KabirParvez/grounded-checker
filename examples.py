REFERENCE = (
    "Customers can return products within 30 days of purchase. "
    "Shipping fees are not covered. "
    "Refunds are issued to the original payment method."
)

CASES = [
    ("Customers can return products within 30 days of purchase.", "supported"),
    ("Shipping fees are covered.", "unsupported"),
    ("Customers can return products within 60 days of purchase.", "partial"),
]
