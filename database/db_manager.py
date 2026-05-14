import pymysql
import os

class DatabaseManager:
    def __init__(self):
        self.host = os.getenv("DB_HOST", "192.168.100.61")
        self.user = os.getenv("DB_USER", "root")
        
        self.password = os.getenv("DB_PASSWORD", "")
        self.db_name = "sf10_db"
        self.connection = None

    def connect(self):
        try:
            self.connection = pymysql.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.db_name,
                cursorclass=pymysql.cursors.DictCursor
            )
            return True
        except Exception as e:
            print(f"Error connecting to database: {e}")
            return False

    def ensure_curriculum_years(self, start_year=2013):
        """Ensure `curriculum_years` has entries from start_year up to current year."""
        try:
            import datetime
            current_year = datetime.datetime.now().year
            for y in range(start_year, current_year + 1):
                year_str = str(y)
                # Use a simple representation; adapt if you prefer ranges like '2013-2014'
                existing = None
                try:
                    existing = self.execute_query("SELECT curriculum_year_id FROM curriculum_years WHERE year = %s", (year_str,))
                except Exception:
                    existing = None
                if not existing:
                    try:
                        self.execute_query("INSERT INTO curriculum_years (year, description, is_active, created_at) VALUES (%s, %s, %s, NOW())", (year_str, f"Curriculum {year_str}", True))
                    except Exception as e:
                        # If table doesn't exist or insert fails, just print and continue
                        print(f"ensure_curriculum_years insert failed for {year_str}: {e}")
        except Exception as e:
            print(f"Error in ensure_curriculum_years: {e}")

    def initialize_db(self):
        try:
            # Connect without database to create it
            conn = pymysql.connect(
                host=self.host,
                user=self.user,
                password=self.password
            )
            with conn.cursor() as cursor:
                cursor.execute(f"CREATE DATABASE IF NOT EXISTS {self.db_name}")
            conn.close()

            # Now connect to the database and run schema
            self.connect()
            schema_path = os.path.join(os.path.dirname(__file__), 'schema.sql')
            with open(schema_path, 'r') as f:
                sql_commands = f.read().split(';')
                with self.connection.cursor() as cursor:
                    for command in sql_commands:
                        if command.strip():
                            cursor.execute(command)
                self.connection.commit()
            print("Database initialized successfully.")
        except Exception as e:
            print(f"Error initializing database: {e}")

    def execute_query(self, query, params=None):
        if not self.connection:
            self.connect()
        try:
            with self.connection.cursor() as cursor:
                cursor.execute(query, params)
                # Only commit for write operations - not for SELECT
                query_upper = query.strip().upper() if query else ""
                is_write_query = any(query_upper.startswith(cmd) for cmd in ['INSERT', 'UPDATE', 'DELETE', 'CREATE', 'ALTER', 'DROP'])
                if is_write_query:
                    self.connection.commit()
                return cursor.fetchall()
        except Exception as e:
            print(f"Query error: {e}")
            return None

    def close(self):
        if self.connection:
            self.connection.close()
