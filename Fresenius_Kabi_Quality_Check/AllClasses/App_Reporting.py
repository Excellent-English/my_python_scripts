import sqlite3
import pyodbc
import pandas as pd


class Reporting:

# funkcja nawiązująca połączenie z tabelową sqlową
    def get_connection(self):
        return pyodbc.connect(
            """
            Driver={ODBC Driver 18 for SQL Server};
            Server=tcp:sscciq.database.windows.net,1433;
            Database=SSC CIQ;
            Authentication=ActiveDirectoryInteractive;
            """
        )

# funkcja wyciągająca dane w formie tabeli ze wszystkimi otwartymi itemami per countries i company codes
    def get_table_with_remaining_items(self, status, external_internal):
        conn = self.get_connection()

        query = """
                SELECT Country, Company_code AS 'Company code', COUNT(*) AS 'Open items'
                FROM quality_check_database
                WHERE Verified = ? AND Internal_external_vendor = ?
                GROUP BY Country, Company_code
                ORDER BY Country, Company_code
            """

        try:
            df = pd.read_sql(query, conn, params=[status, external_internal])
        finally:
            conn.close()

        return df