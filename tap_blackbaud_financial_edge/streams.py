"""Financial Edge NXT General Ledger streams."""

from hotglue_singer_sdk import typing as th

from tap_blackbaud_financial_edge.client import BlackbaudFinancialEdgeStream

CUSTOM_FIELDS = th.ArrayType(
    th.ObjectType(
        th.Property("custom_field_id", th.IntegerType),
        th.Property("field_name", th.StringType),
        th.Property("value", th.StringType),
        th.Property("comments", th.StringType),
        th.Property("type", th.StringType),
        th.Property("date", th.DateTimeType),
    )
)

AUDIT_FIELDS = [
    th.Property("date_added", th.DateTimeType),
    th.Property("added_by", th.StringType),
    th.Property("date_modified", th.DateTimeType),
    th.Property("modified_by", th.StringType),
]


class AccountsStream(BlackbaudFinancialEdgeStream):
    """Chart of accounts."""

    name = "accounts"
    path = "/accounts"
    primary_keys = ["account_id"]
    replication_key = "date_modified"
    schema = th.PropertiesList(
        th.Property("account_id", th.IntegerType),
        th.Property("account_number", th.StringType),
        th.Property("description", th.StringType),
        th.Property("prevent_data_entry", th.BooleanType),
        th.Property("class", th.StringType),
        th.Property("cashflow", th.StringType),
        th.Property("working_capital", th.StringType),
        th.Property("custom_fields", CUSTOM_FIELDS),
        th.Property(
            "default_transaction_codes",
            th.ArrayType(
                th.ObjectType(
                    th.Property("name", th.StringType),
                    th.Property("id", th.IntegerType),
                    th.Property("value", th.StringType),
                    th.Property("inactive", th.BooleanType),
                )
            ),
        ),
        *AUDIT_FIELDS,
    ).to_dict()


class ProjectsStream(BlackbaudFinancialEdgeStream):
    """Projects."""

    name = "projects"
    path = "/projects"
    primary_keys = ["project_id"]
    replication_key = "date_modified"
    schema = th.PropertiesList(
        th.Property("project_id", th.IntegerType),
        th.Property("ui_project_id", th.StringType),
        th.Property("description", th.StringType),
        th.Property("type", th.StringType),
        th.Property("status", th.StringType),
        th.Property("department", th.StringType),
        th.Property("division", th.StringType),
        th.Property("location", th.StringType),
        th.Property("start_date", th.DateTimeType),
        th.Property("end_date", th.DateTimeType),
        th.Property("posting_date", th.DateTimeType),
        th.Property("prevent_data_entry", th.BooleanType),
        th.Property("prevent_posting_after", th.BooleanType),
        th.Property(
            "account_restrictions",
            th.ObjectType(
                th.Property("allow_or_restrict", th.StringType),
                th.Property("criteria", th.StringType),
            ),
        ),
        th.Property(
            "contacts",
            th.ArrayType(
                th.ObjectType(
                    th.Property("contact_id", th.IntegerType),
                    th.Property("title", th.StringType),
                    th.Property("first_name", th.StringType),
                    th.Property("last_name", th.StringType),
                    th.Property("address_line", th.StringType),
                    th.Property("city", th.StringType),
                    th.Property("state", th.StringType),
                    th.Property("country", th.StringType),
                    th.Property(
                        "address_contact_methods",
                        th.ArrayType(
                            th.ObjectType(
                                th.Property("contact_method_id", th.IntegerType),
                                th.Property("contact_type", th.StringType),
                                th.Property("contact_info", th.StringType),
                            )
                        ),
                    ),
                )
            ),
        ),
        th.Property("custom_fields", CUSTOM_FIELDS),
        *AUDIT_FIELDS,
    ).to_dict()


class TransactionCodesStream(BlackbaudFinancialEdgeStream):
    """Transaction code definitions (a plain, unpaged list)."""

    name = "transaction_codes"
    path = "/transactioncodes"
    records_jsonpath = "$[*]"
    paged = False
    primary_keys = ["transaction_code_id"]
    schema = th.PropertiesList(
        th.Property("transaction_code_id", th.IntegerType),
        th.Property("name", th.StringType),
        th.Property("description", th.StringType),
        th.Property("used_for_grants", th.BooleanType),
    ).to_dict()

    def get_child_context(self, record, context):
        return {"transaction_code_id": record["transaction_code_id"]}


class TransactionCodeValuesStream(BlackbaudFinancialEdgeStream):
    """Values of each transaction code (a plain, unpaged list)."""

    name = "transaction_code_values"
    path = "/transactioncodes/{transaction_code_id}/values"
    records_jsonpath = "$[*]"
    paged = False
    parent_stream_type = TransactionCodesStream
    primary_keys = ["transaction_code_id", "id"]
    schema = th.PropertiesList(
        th.Property("transaction_code_id", th.IntegerType),
        th.Property("id", th.IntegerType),
        th.Property("name", th.StringType),
        th.Property("value", th.StringType),
        th.Property("inactive", th.BooleanType),
    ).to_dict()


class JournalEntryBatchesStream(BlackbaudFinancialEdgeStream):
    """Journal entry batch headers."""

    name = "journal_entry_batches"
    path = "/journalentrybatches"
    primary_keys = ["batch_id"]
    replication_key = "date_modified"
    schema = th.PropertiesList(
        th.Property("batch_id", th.IntegerType),
        th.Property("ui_batch_id", th.StringType),
        th.Property("description", th.StringType),
        th.Property("batch_status", th.StringType),
        *AUDIT_FIELDS,
    ).to_dict()


STREAM_TYPES = [
    AccountsStream,
    ProjectsStream,
    TransactionCodesStream,
    TransactionCodeValuesStream,
    JournalEntryBatchesStream,
]
