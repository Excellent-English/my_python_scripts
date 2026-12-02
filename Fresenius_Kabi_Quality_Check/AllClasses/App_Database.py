import sqlite3
import pyodbc
import pandas as pd
import win32api

class Database:

    _connection = None
    _login_hint = None

# funkcja nawiązująca połączenie z tabelową sqlową
    def get_connection(self):

        if not Database._login_hint:
            Database._login_hint = win32api.GetUserNameEx(8)

        uid = f"UID={Database._login_hint};" if Database._login_hint else ""

        # sprawdź, czy istniejące połączenie nadal działa
        if Database._connection is not None:
            try:
                cursor = Database._connection.cursor()
                cursor.execute("SELECT 1")
                cursor.fetchone()
                cursor.close()
                return Database._connection
            except pyodbc.Error:
                try:
                    Database._connection.close()
                except pyodbc.Error:
                    pass
                Database._connection = None

        uid = f"UID={Database._login_hint};" if Database._login_hint else ""
        Database._connection = pyodbc.connect(
            f"""
            Driver={{ODBC Driver 18 for SQL Server}};
            Server=tcp:sscciq.database.windows.net,1433;
            Database=SSC CIQ;
            Authentication=ActiveDirectoryInteractive;
            {uid}
            """
        )
        return Database._connection

    def close_connection(self):

        if Database._connection is not None:
            try:
                Database._connection.close()
            except pyodbc.Error:
                pass
            Database._connection = None

# Authentication=ActiveDirectoryIntegrated;
# Authentication=ActiveDirectoryInteractive;

# funkcja wyciągająca Document_number_SAP, User_name oraz Verified z tabeli
    def get_sap_documents_based_on_country(self, country, company_code):
        conn = self.get_connection()

        results = pd.read_sql_query(
            """
            SELECT
                Document_number_SAP,
                User_name,
                Verified
            FROM quality_check_database
            WHERE Country = ? AND Company_code = ?
            """,
        conn,
            params=[country, company_code]
        )
        return [
            {
                "sap": row["Document_number_SAP"],
                "user": row["User_name"],
                "verified": row["Verified"]
            }
            for _, row in results.iterrows()
        ]


    # funkcja wyciągająca w formie listy wszystkie kraje
    def get_countries(self):
        conn = self.get_connection()

        query = """
            SELECT DISTINCT Country
            FROM quality_check_database
            WHERE Country IS NOT NULL
            ORDER BY Country
            """

        df = pd.read_sql_query(query, conn)
        return df["Country"].tolist()


    # funkcja wyciągająca w formie listy wszystkie company cody
    def get_company_codes(self, country):

        if not country:
            return []

        conn = self.get_connection()

        query = """
            SELECT DISTINCT Company_code
            FROM quality_check_database
            WHERE Country = ?
            ORDER BY Company_code
            """

        df = pd.read_sql_query(
            query,
            conn,
            params=[country]
        )
        return df["Company_code"].tolist()


# ----------------------------------------------------------------------------------------------------------------------------------------------------------

# funkcja budująca zapytanie SQL w celu zdobycia pierwszego rekordu z tabeli na podstawie wybranych w aplikacji kryteriów

    def get_first_item_quality_check(self, *, sap_id, country=None, company_code=None, qc_status=None, vendor_type=None, vendor_number=None, order_by=None, admin_role=None):
        conn = self.get_connection()

        query = ["SELECT TOP 1 * FROM quality_check_database WHERE 1=1"]
        parameters = []

        # query.append(" AND User_name <> ?")
        # parameters.append(sap_id)

        if country and country not in ("---"):
            query.append(" AND country = ?")
            parameters.append(country)
        if company_code and company_code not in ("---", ""):
            query.append(" AND company_code = ?")
            parameters.append(company_code)

        if qc_status == "Pending Verification (1)":
            query.append(" AND Verified = 1 AND User_name <> ?")
            parameters.append(sap_id)
        elif qc_status == "Verification Failed (2) - all":
            query.append(" AND Verified = 2")
        elif qc_status == "Verification Failed (2) - my invoices":
            query.append(" AND Verified = 2 AND User_name = ?")
            parameters.append(sap_id)

        elif qc_status == "Requires confirmation (4)":
            if admin_role == "admin":
                query.append(" AND Verified = 4")
            else:
                query.append(" AND 1 = 0")

        if vendor_type == "Internal":
            query.append(" AND Internal_external_vendor = 'Internal'")
        elif vendor_type == "External":
            query.append(" AND Internal_external_vendor = 'External'")

        if vendor_number:
            query.append(" AND Vendor_number = ?")
            parameters.append(vendor_number)

        query.append(" AND Item_blocked IS NULL")

        if order_by == "Posting date - oldest first":
            query.append(" ORDER BY Posting_date ASC")
        elif order_by == "User - A to Z":
            query.append(" ORDER BY User_name ASC")
        elif order_by == "SAP Document number - lowest to highest":
            query.append(" ORDER BY Document_number_SAP ASC")
        elif order_by == "Due date - oldest first":
            query.append(" ORDER BY Due_date ASC")
        elif order_by == "EUR Amount - highest to lowest":
            query.append(" ORDER BY Amount_EUR DESC")



        sql_query = " ".join(query)
        df = pd.read_sql_query(
            sql_query,
            conn,
            params=parameters)

        if df.empty:
            return {}

        result = df.iloc[0].to_dict()
        print(result)
        print(query)
        return result


# ----------------------------------------------------------------------------------------------------------------------------------------------------------

# funkcja budująca zapytanie SQL w celu zdobycia liczby rekordów spełniających konkretne kryteria

    def get_number_of_items_found_all(self, *, sap_id, country=None, company_code=None, qc_status=None, vendor_type=None, vendor_number=None, admin_role):
        conn = self.get_connection()

        # query = ["SELECT COUNT(Key_value_for_database) FROM quality_check_database WHERE 1=1"]
        # parameters = []
        query = [
            """
            SELECT
                COUNT(Key_value_for_database) AS Total_Items,
                SUM(CASE WHEN User_name <> ? THEN 1 ELSE 0 END) AS Items_Not_Mine,
                SUM(CASE WHEN User_name = ? THEN 1 ELSE 0 END) AS Items_Mine
            FROM quality_check_database
            WHERE 1=1
            """
        ]
        parameters = [sap_id, sap_id]

        if country and country not in ("---"):
            query.append(" AND country = ?")
            parameters.append(country)
        if company_code and company_code not in ("---", ""):
            query.append(" AND company_code = ?")
            parameters.append(company_code)

        if qc_status == "Pending Verification (1)":
            query.append(" AND Verified = 1")
        elif qc_status == "Verification Failed (2) - all":
            query.append(" AND Verified = 2")
        elif qc_status == "Verification Failed (2) - my invoices":
            query.append(" AND Verified = 2")
        elif qc_status == "Requires confirmation (4)":
            query.append(" AND Verified = 4")

        if vendor_type == "Internal":
            query.append(" AND Internal_external_vendor = 'Internal'")
        elif vendor_type == "External":
            query.append(" AND Internal_external_vendor = 'External'")

        if vendor_number:
            query.append(" AND Vendor_number = ?")
            parameters.append(vendor_number)


        sql_query = " ".join(query)
        print(f"SAP ID used in query: {sap_id}")
        df = pd.read_sql_query(
            sql_query,
            conn,
            params=parameters)

        total_items = int(df.iloc[0]["Total_Items"] or 0)

        if qc_status == "Verification Failed (2) - all":
            items_not_mine = total_items

        elif qc_status == "Verification Failed (2) - my invoices":
            items_not_mine = int(df.iloc[0]["Items_Mine"] or 0)

        elif qc_status == "Requires confirmation (4)":
            if admin_role == "admin":
                items_not_mine = total_items
            else:
                items_not_mine = 0

        else:
            items_not_mine = int(df.iloc[0]["Items_Not_Mine"] or 0)


        # total_items = int(df.iloc[0]["Total_Items"] or 0)
        #
        # if qc_status == "Verification Failed (2) - all":
        #     items_not_mine = total_items
        #
        # elif qc_status == "Requires confirmation (4)":
        #     if admin_role == "admin":
        #         items_not_mine = total_items
        #     else:
        #         items_not_mine = 0
        #
        # else:
        #     items_not_mine = int(df.iloc[0]["Items_Not_Mine"] or 0)


        print(f"Total items: {total_items}")
        print(f"Items not belonging to me: {items_not_mine}")

        return total_items, items_not_mine

        # result = df.iloc[0].tolist()
        # print(result[0])
        # return result[0]



    def get_sap_id_based_on_email_address(self, user_email):

        conn = self.get_connection()
        cursor = conn.cursor()

        query = """
            SELECT SAP_user, Admin_role
            FROM dbo.quality_check_users
            WHERE LOWER(Email_address) = LOWER(?) AND Active_to IS NULL
            """

        cursor.execute(query, user_email)

        result = cursor.fetchone()
        if result:
            sap_id = result[0]
            admin_role = result[1]
        else:
            sap_id = None
            admin_role = 0

        print(f'Admin role granted? {admin_role}')
        print(f'SAP ID found for the user: {sap_id}')

        cursor.close()
        return sap_id, admin_role, user_email



# funkcja uzyskująca personal counter, czyli licznik zmian z 1 na 2 lub 3 danego dnia
    def get_personal_counter(self, user_email):

        conn = self.get_connection()
        cursor = conn.cursor()

        query = """
            SELECT COUNT(*)
            FROM quality_check_database
            WHERE Who_changed_from_1_to_2_or_3 = ?
              AND When_changed_from_1_to_2_or_3 >= CAST(CAST(GETDATE() AS date) AS DATETIME2)
              AND When_changed_from_1_to_2_or_3 <  DATEADD(DAY, 1, CAST(CAST(GETDATE() AS date) AS DATETIME2))
        """

        cursor.execute(query, (user_email,))
        result = cursor.fetchone()[0]
        cursor.close()
        return result