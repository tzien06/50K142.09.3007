"""Shared domain constants; independent of form presentation."""

ACTIVE = "Đang kinh doanh"
PRICE_FIELDS = (
    "cost_price",
    "retail_price",
    "wholesale_price",
    "loyal_retail_price",
    "loyal_wholesale_price",
)
EDIT_FIELDS = ("name", "unit") + PRICE_FIELDS
ADD_FIELDS = EDIT_FIELDS + ("wholesale_threshold",)
