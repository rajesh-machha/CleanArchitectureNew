#!/bin/bash
echo "Started"
# Start SQL Server in the background
/opt/mssql/bin/sqlservr &

# Wait for SQL Server to be ready (Port 1433)
echo "Waiting for SQL Server to be ready..."
until /opt/mssql/bin/sqlcmd -S localhost -U sa -P $SA_PASSWORD -Q "SELECT 1" > /dev/null 2>&1
do
    sleep 1
done

echo "SQL Server is up - executing configuration script"

# Execute your database configuration script (in the foreground!)
/usr/config/configure-db.sh

# Keep the original SQL Server process running in the foreground
# The 'fg' command brings the background job to the foreground
fg