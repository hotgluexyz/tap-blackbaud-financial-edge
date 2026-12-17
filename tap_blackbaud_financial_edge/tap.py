"""Blackbaud Financial Edge NXT tap."""

from hotglue_singer_sdk import Tap
from hotglue_singer_sdk import typing as th

from tap_blackbaud_financial_edge.auth import BlackbaudFinancialEdgeAuthenticator
from tap_blackbaud_financial_edge.streams import STREAM_TYPES


class TapBlackbaudFinancialEdge(Tap):
    """Read Financial Edge NXT General Ledger reference data."""

    name = "tap-blackbaud-financial-edge"
    config_jsonschema = th.PropertiesList(
        th.Property("subscription_key", th.StringType, required=True),
        th.Property("client_id", th.StringType),
        th.Property("client_secret", th.StringType),
        th.Property("refresh_token", th.StringType),
        th.Property("redirect_uri", th.StringType),
        th.Property("access_token", th.StringType),
        th.Property("expires_in", th.IntegerType),
        th.Property("_refresh_token_via_hg_api", th.BooleanType, default=True),
        th.Property("start_date", th.DateTimeType),
        th.Property(
            "page_size",
            th.CustomType({"type": "integer", "minimum": 1, "maximum": 5000}),
            default=500,
        ),
    ).to_dict()

    @classmethod
    def access_token_support(cls, connector=None):
        return BlackbaudFinancialEdgeAuthenticator, "https://oauth2.sky.blackbaud.com/token"

    def discover_streams(self):
        return [stream(tap=self) for stream in STREAM_TYPES]


cli = TapBlackbaudFinancialEdge.cli

if __name__ == "__main__":
    cli()
