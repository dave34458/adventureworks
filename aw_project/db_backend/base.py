import pyodbc
import os

from mssql.base import DatabaseWrapper as MSSQLDatabaseWrapper
from mssql.features import DatabaseFeatures as MSSQLDatabaseFeatures


class DatabaseFeatures(MSSQLDatabaseFeatures):
    has_native_uuid_field = True


class DatabaseWrapper(MSSQLDatabaseWrapper):
    features_class = DatabaseFeatures
    data_types = {**MSSQLDatabaseWrapper.data_types, "UUIDField": "uniqueidentifier"}

    def get_new_connection(self, conn_params):
        try:
            return super().get_new_connection(conn_params)
        except pyodbc.Error:
            # SQL Server Express commonly uses the SQLEXPRESS named instance.
            # Retry only for local development; never alter the cloud connection.
            if (
                os.environ.get("K_SERVICE")
                or self.settings_dict["HOST"] not in ("localhost", "127.0.0.1")
            ):
                raise

            original_host = self.settings_dict["HOST"]
            fallback_host = (
                "localhost\\SQLEXPRESS"
                if original_host == "localhost"
                else "127.0.0.1\\SQLEXPRESS"
            )
            self.settings_dict["HOST"] = fallback_host
            try:
                return super().get_new_connection(self.get_connection_params())
            except pyodbc.Error:
                self.settings_dict["HOST"] = original_host
                raise
