#!/bin/bash
# set -x

# Timeout in seconds (default 120)
: "${SQL_STARTUP_TIMEOUT:=120}"

# --- FIX: Use $SA_PASSWORD (set by Aspire), not $MSSQL_SA_PASSWORD ---
SA_PASSWORD="$SA_PASSWORD"

start_time=$SECONDS
end_by=$((start_time + SQL_STARTUP_TIMEOUT))

echo "Starting SQL Server startup check at $start_time, will timeout at $end_by"

dbstatus=1
errcode=1

# Wait until SQL Server is ready and all databases are ONLINE
while [[ $SECONDS -lt $end_by && ( $errcode -ne 0 || $dbstatus -ne 0 ) ]]; do
    # --- FIX: Using just 'sqlcmd' and $SA_PASSWORD ---
    dbstatus=$(sqlcmd -h -1 -t 1 -U sa -P "$SA_PASSWORD" -C \
        -Q "SET NOCOUNT ON; SELECT SUM(state) FROM sys.databases;" | tr -d '[:space:]')
    errcode=$?

    echo "Current dbstatus: $dbstatus, errcode: $errcode"

    sleep 1
done

elapsed_time=$((SECONDS - start_time))
echo "Stopped checking SQL Server after $elapsed_time seconds (dbstatus=$dbstatus, errcode=$errcode)"

if [[ $dbstatus -ne 0 || $errcode -ne 0 ]]; then
    echo "SQL Server failed to start within $SQL_STARTUP_TIMEOUT seconds or one or more databases are not ONLINE"
    exit 1
fi

echo "SQL Server is online. Executing initialization scripts..."

# Execute .sql files in /docker-entrypoint-initdb.d
for f in /docker-entrypoint-initdb.d/*.sql; do
    [ -e "$f" ] || continue  # skip if no files
    echo "Processing $f..."
    # --- FIX: Using just 'sqlcmd' and $SA_PASSWORD ---
    sqlcmd -S localhost -U sa -P "$SA_PASSWORD" -C -d master -i "$f"
    if [[ $? -ne 0 ]]; then
        echo "Error executing $f"
        exit 1
    fi
done

echo "All initialization scripts executed successfully."